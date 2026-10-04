"""Read Claude Code transcripts and write one row per run, as JSONL.

Usage:
    uv run --python 3.11 python F086-runs.py OUT.jsonl PROJECT_DIR...

A run is one transcript file: a lead session (<session>.jsonl) or one
subagent (<session>/subagents/agent-<id>.jsonl). Each PROJECT_DIR is a
~/.claude/projects/<project>/ directory. The script streams every file
line by line and keeps only counts, sums, and short samples (at most 120
characters of a command or path). It never writes message text.

Time. Every event (assistant record, tool result, incoming message) ends
a gap since the previous event. The gap is:
  - model time when it ends in an assistant record;
  - tool time, of the tool's kind, when it ends in a tool result;
  - idle time when the previous assistant record ended the turn
    (stop_reason end_turn) and the gap ends in an incoming message
    (a human prompt, a task notification, a message from the lead);
  - interrupted idle time when the turn had not ended but the incoming
    message came more than 5 minutes later (an interrupt, an API
    error): nothing was running.
Active time is model time plus tool time. A wait on AskUserQuestion is
a wait on the human and counts as idle.

Tokens. Usage is counted once per API message id. Context of a call is
input + cache write + cache read tokens. A call is a cache rewrite when
it writes more than half of a context over 10k tokens and is not the
run's first call.

Carried characters. A tool result, a message, or the run's own text
and tool inputs (own:*) stay in context for every later call; carried_chars is its size times the number of calls
that came after it, per source: what the source cost in re-reading.

It refuses to judge: role and task id come later, in F086-analyse.py,
from the launch description and prompt kept here.
"""
import collections
import glob
import json
import os
import re
import sys
from datetime import datetime

PRICES = {  # USD per million tokens: input, write 5m, write 1h, read, output
    # From the claude-api skill's model table (cached 2026-09-25):
    # cache write 1.25x (5 min) and 2x (1 h) of input; reads as listed.
    'claude-opus-5-5': (4.0, 5.0, 8.0, 0.20, 20.0),
    'claude-opus-5': (5.0, 6.25, 10.0, 0.50, 25.0),
    'claude-fable-5-1': (10.0, 12.5, 20.0, 0.25, 50.0),
    'claude-sonnet-5': (2.0, 2.5, 4.0, 0.20, 10.0),
    'claude-haiku-4-5': (1.0, 1.25, 2.0, 0.10, 5.0),
}
TEST = re.compile(r'flutter test|dart test|cargo (test|nextest)|unittest|'
                  r'pytest|integration_test|go test|npm (run )?test')
BUILD = re.compile(r'flutter build|cargo build|gradlew|assemble|'
                   r'flutter_rust_bridge_codegen|build_runner|apk\b')
LINT = re.compile(r'flutter analyze|dart analyze|dart format|cargo fmt|'
                  r'cargo clippy')
WAIT = re.compile(r'^\s*(sleep|until|while)\b')
BOARD = re.compile(r'(^|[\s/;&(])(roady|cairn)\s')
RULES = re.compile(r'skills?/|RULES|instructions\.md|CLAUDE\.md|'
                   r'schema\.yml|SKILL\.md')
NOTIFY = '<task-notification>'
RESUME_OPENINGS = ('The coordinator sent a message while you were',
                   'Another Claude session sent a message while')


def parse_time(text):
    return datetime.fromisoformat(text.replace('Z', '+00:00'))


def strip_prefix(command):
    """Drop leading `cd X &&`, env assignments and exports."""
    text = command.strip()
    pattern = (r'^((cd \S+|export \w+=\S+|\w+=\S+)\s*(&&|;)?\s*)+')
    return re.sub(pattern, '', text)


def bash_kind(command):
    text = strip_prefix(command or '')
    if TEST.search(text):
        return 'test'
    if re.search(r'\bgit\b[^|;&]*\bcommit\b', text):
        return 'commit'
    if BUILD.search(text):
        return 'build'
    if LINT.search(text):
        return 'lint'
    if WAIT.search(text):
        return 'wait_bg'
    if re.search(r'\badb\b|emulator', text):
        return 'device'
    if BOARD.search(' ' + text):
        return 'board'
    if re.match(r'git\b', text):
        return 'git'
    return 'shell'


TOOL_KINDS = {
    'Read': 'read', 'Grep': 'read', 'Glob': 'read',
    'Edit': 'edit', 'Write': 'edit', 'NotebookEdit': 'edit',
    'Agent': 'agent', 'Task': 'agent', 'SendMessage': 'agent_msg',
    'Monitor': 'wait_bg', 'TaskOutput': 'wait_bg', 'BashOutput': 'wait_bg',
    'Skill': 'skill', 'ToolSearch': 'toolsearch',
    'WebFetch': 'web', 'WebSearch': 'web',
    'AskUserQuestion': 'ask_user', 'SubagentHandback': 'handback',
}


def tool_kind(block):
    name = block.get('name') or ''
    if name == 'Bash':
        return bash_kind((block.get('input') or {}).get('command'))
    if name.startswith('mcp__'):
        return 'browser'
    return TOOL_KINDS.get(name, 'other_tool')


def test_signature(command):
    """The test-running part of a command, without output filters."""
    parts = []
    for segment in re.split(r'&&|;|\n', command or ''):
        segment = segment.split('|')[0]
        segment = re.sub(r'2>&1|>\s*\S+', '', segment)
        segment = strip_prefix(segment)
        if TEST.search(segment):
            parts.append(' '.join(segment.split()))
    return ' && '.join(parts)[:160]


def short_input(block):
    data = block.get('input') or {}
    for field in ('command', 'file_path', 'pattern', 'description',
                  'url', 'skill'):
        if field in data:
            return str(data[field])[:120]
    return str(data)[:120]


def result_text(block):
    inner = block.get('content')
    if isinstance(inner, str):
        return inner
    if isinstance(inner, list):
        return ''.join(part.get('text', '') for part in inner
                       if isinstance(part, dict))
    return ''


def error_class(text, denial):
    if denial:
        return 'denied:' + denial
    head = text[:200]
    table = [('isolated in the worktree', 'outside_worktree'),
             ('has not been read yet', 'edit_before_read'),
             ('modified since read', 'stale_read'),
             ('Blocked: sleep', 'sleep_blocked'),
             ('denied', 'denied'), ("doesn't want to proceed", 'denied'),
             ('hook error', 'hook_blocked'), ('runs only from', 'hook_blocked'),
             ('does not exist', 'missing_file'),
             ('to replace', 'edit_mismatch'), ('No changes to make',
                                               'edit_mismatch'),
             ('InputValidationError', 'bad_input'),
             ('Exit code', 'nonzero_exit')]
    for needle, name in table:
        if needle in head:
            return name
    return 'other'


class Run:
    """Accumulates one transcript's numbers while it is streamed."""

    def __init__(self):
        self.first = self.last = self.previous_event = None
        self.turn_ended = False
        self.pending = {}          # tool_use_id -> (kind, start, block)
        self.calls = collections.OrderedDict()   # message id -> usage
        self.call_model = {}
        self.call_time = {}
        self.call_gap = {}         # gap before the call's first record
        self.call_after_incoming = {}
        self.call_new_chars = {}
        self.chars_since_call = 0
        self.kinds_since_call = []
        self.call_kinds = {}
        self.carried = collections.Counter()   # kind -> chars x index
        self.incoming_since_call = None
        self.seconds = collections.Counter()   # model / idle / tool:<kind>
        self.tool_count = collections.Counter()
        self.tool_name_count = collections.Counter()
        self.result_chars = collections.Counter()
        self.waits = []
        self.reads = []
        self.errors = collections.Counter()
        self.error_samples = []
        self.incoming = []         # (kind, idle seconds, chars)
        self.prompt_chars = 0
        self.prompt_head = ''
        self.tests = []            # (signature, seconds, edits before)
        self.edits_so_far = 0
        self.commits = []          # (seconds, edits since last test)
        self.last_test_edits = None
        self.first_edit_call = None
        self.active_at_first_edit = None
        self.active_at_call_10 = None
        self.compactions = 0
        self.harness_cost = None
        self.turn_ms = 0
        self.inline_scripts = 0

    def gap(self, moment):
        if self.previous_event is None or moment is None:
            return 0.0
        return max(0.0, (moment - self.previous_event).total_seconds())


ORIGINS = {'coordinator': 'message', 'peer': 'peer',
           'task-notification': 'notification',
           'auto-continuation': 'prompt'}


def classify_incoming(record, text):
    origin = (record.get('origin') or {}).get('kind')
    if origin in ORIGINS:
        return ORIGINS[origin]
    if NOTIFY in text:
        return 'notification'
    if text.startswith('Another Claude session'):
        return 'peer'
    if text.startswith('<system-reminder> Your final report'):
        return 'reminder'
    if text.startswith(RESUME_OPENINGS) or record.get('attachment'):
        return 'message'
    return 'prompt'


def on_incoming(run, record, moment, text):
    seconds = run.gap(moment)
    kind = classify_incoming(record, text)
    if run.previous_event is None:
        run.prompt_chars += len(text)
        run.prompt_head = run.prompt_head or text[:300]
        run.previous_event = moment
        return
    if run.turn_ended and not run.pending:
        run.seconds['idle'] += seconds
    elif seconds > 300:
        # A turn that stopped without end_turn: interrupted by the
        # human, an API error, a local command. Nothing was running.
        run.seconds['idle_interrupted'] += seconds
    elif run.pending:
        run.seconds['tool:' + oldest_pending(run)] += seconds
    else:
        run.seconds['model'] += seconds
    run.incoming.append((kind, round(seconds), len(text)))
    run.chars_since_call += len(text)
    run.result_chars['in:' + kind] += len(text)
    run.carried['in:' + kind] += len(text) * len(run.calls)
    run.incoming_since_call = (kind, seconds)
    run.turn_ended = False
    run.previous_event = moment


def oldest_pending(run):
    kind, _, _ = min(run.pending.values(), key=lambda item: item[1])
    return kind


def on_assistant(run, record, moment):
    message = record['message']
    key = message.get('id') or record.get('requestId')
    seconds = run.gap(moment)
    run.seconds['model'] += seconds
    if key not in run.calls:
        run.call_time[key] = moment
        run.call_gap[key] = seconds
        run.call_after_incoming[key] = run.incoming_since_call
        run.call_new_chars[key] = run.chars_since_call
        run.call_kinds[key] = run.kinds_since_call
        run.chars_since_call = 0
        run.kinds_since_call = []
        run.incoming_since_call = None
        run.call_model[key] = message.get('model')
        if len(run.calls) == 9:
            run.active_at_call_10 = active_so_far(run)
    run.calls[key] = message.get('usage') or {}
    for block in message.get('content') or []:
        own_output(run, block)
        if block.get('type') == 'tool_use':
            on_tool_use(run, block, moment, len(run.calls))
    run.turn_ended = message.get('stop_reason') in (
        'end_turn', 'stop_sequence', 'max_tokens')
    run.previous_event = moment


def own_output(run, block):
    """The run's own words that stay in its context: text, briefs."""
    kind = block.get('type')
    if kind == 'text':
        size, source = len(block.get('text') or ''), 'own:text'
    elif kind == 'tool_use':
        data = block.get('input') or {}
        if block.get('name') in ('Agent', 'Task'):
            size, source = len(data.get('prompt') or ''), 'own:brief'
        elif block.get('name') == 'SendMessage':
            size = len(json.dumps(data))
            source = 'own:brief'
        else:
            size, source = len(json.dumps(data)), 'own:tool_input'
    else:
        return
    run.result_chars[source] += size
    run.carried[source] += size * len(run.calls)


def active_so_far(run):
    return round(sum(v for k, v in run.seconds.items()
                     if k == 'model' or k.startswith('tool:')))


def on_tool_use(run, block, moment, call_index):
    kind = tool_kind(block)
    run.pending[block['id']] = (kind, moment, block)
    run.tool_count[kind] += 1
    run.tool_name_count[block.get('name')] += 1
    if kind == 'edit':
        run.edits_so_far += 1
        if run.first_edit_call is None:
            run.first_edit_call = call_index
            run.active_at_first_edit = active_so_far(run)
    command = (block.get('input') or {}).get('command') or ''
    if re.search(r'python3? - <<|python3? -c', command):
        run.inline_scripts += 1


def on_tool_results(run, record, moment, blocks):
    seconds = run.gap(moment)
    for index, block in enumerate(blocks):
        entry = run.pending.pop(block.get('tool_use_id'), None)
        text = result_text(block)
        kind = entry[0] if entry else 'unknown'
        if index == 0:
            bucket = 'idle' if kind == 'ask_user' else 'tool:' + kind
            run.seconds[bucket] += seconds
        run.chars_since_call += len(text)
        run.kinds_since_call.append(kind)
        rules = entry and RULES.search(short_input(entry[2]))
        source = 'rules' if rules else kind
        run.result_chars[source] += len(text)
        run.carried[source] += len(text) * len(run.calls)
        if entry:
            record_tool_result(run, entry, moment, text, block, record)
    run.previous_event = moment


def record_tool_result(run, entry, moment, text, block, record):
    kind, start, call = entry
    elapsed = (moment - start).total_seconds() if start and moment else 0
    run.waits.append((round(elapsed, 1), kind, short_input(call)))
    if call.get('name') == 'Read' or kind == 'shell':
        run.reads.append((len(text), kind, short_input(call)))
    if block.get('is_error') or record.get('toolDenialKind'):
        name = error_class(text, record.get('toolDenialKind'))
        run.errors[name] += 1
        if len(run.error_samples) < 3 and name in ('other', 'nonzero_exit'):
            run.error_samples.append(text[:100])
    if kind == 'test':
        command = (call.get('input') or {}).get('command')
        run.tests.append((test_signature(command), round(elapsed, 1),
                          run.edits_so_far))
        run.last_test_edits = run.edits_so_far
    if kind == 'commit':
        since = None if run.last_test_edits is None else \
            run.edits_so_far - run.last_test_edits
        run.commits.append((round(elapsed, 1), since))


def message_text(content):
    if isinstance(content, str):
        return content
    parts = []
    for block in content or []:
        if isinstance(block, dict) and block.get('type') == 'text':
            parts.append(block.get('text', ''))
    return '\n'.join(parts)


def feed(run, record):
    kind = record.get('type')
    stamp = record.get('timestamp')
    if kind == 'cost-state':
        run.harness_cost = record.get('totalCostUSD')
        return
    if kind == 'system':
        if record.get('subtype') == 'compact_boundary':
            run.compactions += 1
        if record.get('subtype') == 'turn_duration':
            run.turn_ms += record.get('durationMs') or 0
        return
    if not stamp or kind not in ('user', 'assistant', 'attachment'):
        return
    moment = parse_time(stamp)
    run.first = run.first or moment
    run.last = moment
    if kind == 'assistant':
        on_assistant(run, record, moment)
    elif kind == 'attachment':
        attachment = record.get('attachment') or {}
        if attachment.get('type') == 'queued_command':
            on_incoming(run, record, moment,
                        str(attachment.get('prompt') or ''))
    else:
        feed_user(run, record, moment)


def feed_user(run, record, moment):
    content = (record.get('message') or {}).get('content')
    if isinstance(content, list):
        results = [b for b in content if isinstance(b, dict)
                   and b.get('type') == 'tool_result']
        if results:
            on_tool_results(run, record, moment, results)
            return
    text = message_text(content)
    if not text or record.get('isCompactSummary'):
        return
    origin = (record.get('origin') or {}).get('kind')
    if record.get('isMeta') and origin not in ORIGINS and \
            not text.startswith('<system-reminder> Your final report'):
        # Text the harness adds to the context: a skill's body, an
        # image note. It is read by the next call, not waited for.
        source = 'rules' if 'Skill Version' in text[:80] else 'meta'
        run.result_chars[source] += len(text)
        run.carried[source] += len(text) * len(run.calls)
        run.chars_since_call += len(text)
        return
    on_incoming(run, record, moment, text)


def cost_of(model, usage):
    prices = PRICES.get((model or '').split('[')[0])
    if not prices:
        return 0.0
    fresh, write5, write1, read, out = prices
    detail = usage.get('cache_creation') or {}
    one_hour = detail.get('ephemeral_1h_input_tokens', 0) or 0
    written = usage.get('cache_creation_input_tokens', 0) or 0
    five = written - one_hour
    return ((usage.get('input_tokens', 0) or 0) * fresh + five * write5
            + one_hour * write1
            + (usage.get('cache_read_input_tokens', 0) or 0) * read
            + (usage.get('output_tokens', 0) or 0) * out) / 1e6


def context_of(usage):
    return sum(usage.get(field, 0) or 0 for field in (
        'input_tokens', 'cache_creation_input_tokens',
        'cache_read_input_tokens'))


def token_totals(run):
    totals = collections.Counter()
    for usage in run.calls.values():
        detail = usage.get('cache_creation') or {}
        one_hour = detail.get('ephemeral_1h_input_tokens', 0) or 0
        written = usage.get('cache_creation_input_tokens', 0) or 0
        totals['input'] += usage.get('input_tokens', 0) or 0
        totals['write_5m'] += written - one_hour
        totals['write_1h'] += one_hour
        totals['read'] += usage.get('cache_read_input_tokens', 0) or 0
        totals['output'] += usage.get('output_tokens', 0) or 0
    return dict(totals)


def rewrites(run):
    """Calls that wrote most of a large context again."""
    found = []
    keys = list(run.calls)
    for index, (key, usage) in enumerate(run.calls.items()):
        context = context_of(usage)
        written = usage.get('cache_creation_input_tokens', 0) or 0
        if index == 0 or context < 10000 or written < context / 2:
            continue
        incoming = run.call_after_incoming.get(key)
        cause = incoming[0] if incoming else 'none'
        idle = incoming[1] if incoming else 0
        since = (run.call_time[key] - run.call_time[keys[index - 1]])
        found.append({'call': index, 'written': written,
                      'context': context, 'cause': cause,
                      'idle_s': round(idle),
                      'since_previous_call_s': round(since.total_seconds()),
                      'tools_before': sorted(set(run.call_kinds.get(key,
                                                                    [])))})
    return found


def small_rounds(run):
    """Calls that followed less than 300 characters of new input."""
    count = context = 0
    kinds = collections.Counter()
    for index, (key, usage) in enumerate(run.calls.items()):
        if index and run.call_new_chars.get(key, 0) < 300:
            count += 1
            context += context_of(usage)
            kinds['+'.join(sorted(set(run.call_kinds.get(key))))
                  or 'none'] += 1
    return count, context, dict(kinds)


def calibration(run):
    """(characters, tokens) of calls that followed one large result.

    The tokens a call writes are the new results plus the previous
    call's output; only calls with 20k characters or more of new input
    are kept, where the result dominates.
    """
    pairs = []
    previous_output = 0
    for key, usage in run.calls.items():
        chars = run.call_new_chars.get(key, 0)
        written = (usage.get('cache_creation_input_tokens', 0) or 0) + \
            (usage.get('input_tokens', 0) or 0)
        if chars >= 20000 and written < context_of(usage) / 2:
            pairs.append((chars, written - previous_output))
        previous_output = usage.get('output_tokens', 0) or 0
    return pairs[:20]


def summarize(run):
    contexts = [context_of(u) for u in run.calls.values()]
    models = collections.Counter(m for m in run.call_model.values())
    small_count, small_context, small_kinds = small_rounds(run)
    cost = sum(cost_of(run.call_model[k], u) for k, u in run.calls.items())
    tool_seconds = {k[5:]: round(v) for k, v in run.seconds.items()
                    if k.startswith('tool:')}
    timeline = [(run.call_time[k].isoformat()[:19], context_of(u))
                for k, u in run.calls.items()]
    return {
        'first': run.first.isoformat() if run.first else None,
        'last': run.last.isoformat() if run.last else None,
        'wall_s': round((run.last - run.first).total_seconds())
        if run.first else 0,
        'model_s': round(run.seconds['model']),
        'idle_s': round(run.seconds['idle']),
        'idle_interrupted_s': round(run.seconds['idle_interrupted']),
        'tool_s': tool_seconds,
        'active_s': round(run.seconds['model'] + sum(tool_seconds.values())),
        'api_calls': len(run.calls),
        'models': dict(models),
        'tokens': token_totals(run),
        'est_cost_usd': round(cost, 3),
        'harness_cost_usd': run.harness_cost,
        'harness_turn_s': round(run.turn_ms / 1000),
        'context_first': contexts[0] if contexts else 0,
        'context_at': {n: contexts[n - 1] for n in (3, 5, 10, 20)
                       if len(contexts) >= n},
        'context_peak': max(contexts) if contexts else 0,
        'context_final': contexts[-1] if contexts else 0,
        'context_sum': sum(contexts),
        'context_timeline': timeline[::max(1, len(timeline) // 40)],
        'first_edit_call': run.first_edit_call,
        'active_at_first_edit_s': run.active_at_first_edit,
        'active_at_call_10_s': run.active_at_call_10,
        'tool_count': dict(run.tool_count),
        'tool_name_count': dict(run.tool_name_count),
        'result_chars': dict(run.result_chars),
        'carried_chars': {k: len(run.calls) * run.result_chars[k] - v
                          for k, v in run.carried.items()},
        'longest_waits': sorted(run.waits, reverse=True)[:5],
        'largest_results': sorted(run.reads, reverse=True)[:5],
        'errors': dict(run.errors),
        'error_samples': run.error_samples,
        'incoming': run.incoming,
        'rewrites': rewrites(run),
        'small_rounds': small_count,
        'small_rounds_context': small_context,
        'small_rounds_after': small_kinds,
        'calibration': calibration(run),
        'tests': run.tests,
        'commits': run.commits,
        'compactions': run.compactions,
        'inline_scripts': run.inline_scripts,
        'prompt_chars': run.prompt_chars,
        'prompt_head': run.prompt_head[:300],
    }


def read_run(path):
    run = Run()
    with open(path) as handle:
        for line in handle:
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue
            feed(run, record)
    return summarize(run)


def launches_in(path, launches):
    """Agent tool calls in a transcript, by tool_use id."""
    with open(path) as handle:
        for line in handle:
            if '"name":"Agent"' not in line and '"name":"Task"' not in line:
                continue
            record = json.loads(line)
            content = (record.get('message') or {}).get('content') or []
            for block in content:
                if block.get('type') == 'tool_use' and \
                        block.get('name') in ('Agent', 'Task'):
                    data = block.get('input') or {}
                    launches[block['id']] = {
                        'description': data.get('description'),
                        'subagent_type': data.get('subagent_type'),
                        'model': data.get('model'),
                        'background': data.get('run_in_background'),
                        'prompt_chars': len(data.get('prompt') or ''),
                        'prompt': (data.get('prompt') or '')[:600]}


def project_of(directory):
    name = os.path.basename(directory.rstrip('/'))
    return 'cairn' if '-cairn-' in name else 'keepclone'


def main(out_path, directories):
    with open(out_path, 'w') as out:
        for directory in directories:
            leads = sorted(glob.glob(os.path.join(directory, '*.jsonl')))
            subs = sorted(glob.glob(os.path.join(
                directory, '*', 'subagents', 'agent-*.jsonl')))
            launches = {}
            for path in leads + subs:
                launches_in(path, launches)
            for path in leads + subs:
                out.write(json.dumps(row_for(directory, path, launches))
                          + '\n')
            print(os.path.basename(directory), len(leads), 'leads',
                  len(subs), 'subagents', file=sys.stderr)


def row_for(directory, path, launches):
    is_sub = '/subagents/' in path
    meta = {}
    if is_sub:
        meta_path = path[:-len('.jsonl')] + '.meta.json'
        if os.path.exists(meta_path):
            with open(meta_path) as handle:
                meta = json.load(handle)
    session = path.split(os.sep)[-3] if is_sub else \
        os.path.basename(path)[:-len('.jsonl')]
    row = {'project': project_of(directory),
           'project_dir': os.path.basename(directory.rstrip('/')),
           'session': session,
           'kind': 'subagent' if is_sub else 'lead',
           'agent_id': os.path.basename(path)[6:-6] if is_sub else None,
           'depth': meta.get('spawnDepth') or (1 if is_sub else 0),
           'parent_agent': meta.get('parentAgentId'),
           'meta_description': meta.get('description'),
           'launch': launches.get(meta.get('toolUseId')) if is_sub else None}
    row.update(read_run(path))
    return row


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
