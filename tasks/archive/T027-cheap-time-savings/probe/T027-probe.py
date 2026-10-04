"""T027: find the causes behind four measured time losses of agents.

Usage:
    uv run --python 3.11 python T027-probe.py RUNS.jsonl F086_PROBE_DIR \
        PROJECTS_ROOT OUT_DIR

RUNS.jsonl is F086-runs.py's output; roles come from F086-analyse.py's
role_of, imported from F086_PROBE_DIR. Each run's transcript is streamed
again from PROJECTS_ROOT (~/.claude/projects). It writes, to OUT_DIR,
one JSONL file per question with short samples (commands cut to 300
characters, results to their size and last lines), and prints counts.
It never prints message text.
"""
import collections
import importlib.util
import json
import os
import re
import sys
sys.dont_write_bytecode = True
from datetime import datetime

REFUSED = 'too complex to verify'
ISOLATED = 'isolated in the worktree'
NOT_READ = 'has not been read yet'


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def transcript_path(root, row):
    base = os.path.join(root, row['project_dir'])
    if row['kind'] == 'lead':
        return os.path.join(base, row['session'] + '.jsonl')
    return os.path.join(base, row['session'], 'subagents',
                        'agent-%s.jsonl' % row['agent_id'])


def result_text(block):
    inner = block.get('content')
    if isinstance(inner, str):
        return inner
    if isinstance(inner, list):
        return ''.join(p.get('text', '') for p in inner
                       if isinstance(p, dict))
    return ''


def stream(path):
    """Yield ('call', id) / ('use', block) / ('result', block, text)."""
    with open(path) as handle:
        for line in handle:
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue
            message = record.get('message') or {}
            if record.get('type') == 'assistant':
                yield ('call', message.get('id') or record.get('requestId'))
                for block in message.get('content') or []:
                    if block.get('type') == 'tool_use':
                        yield ('use', block, record.get('timestamp'))
            elif record.get('type') == 'user':
                content = message.get('content')
                if isinstance(content, list):
                    for block in content:
                        if isinstance(block, dict) and \
                                block.get('type') == 'tool_result':
                            yield ('result', block, result_text(block), record.get('timestamp'))
                    if not any(isinstance(b, dict) and b.get('type') ==
                               'tool_result' for b in content) and \
                            not record.get('isMeta'):
                        yield ('incoming',)
                elif isinstance(content, str) and not record.get('isMeta'):
                    yield ('incoming',)


def command_of(block):
    return (block.get('input') or {}).get('command') or ''


def main(runs_path, f086_dir, root, out_dir):
    analyse = load_module(os.path.join(f086_dir, 'F086-analyse.py'), 'an')
    runs = load_module(os.path.join(f086_dir, 'F086-runs.py'), 'ru')
    rows = analyse.load(runs_path, '2000-01-01', '2999-12-31', set())
    out = {name: open(os.path.join(out_dir, 'T027-%s.jsonl' % name), 'w')
           for name in ('refused', 'unread', 'rerun', 'output', 'views')}
    for row in rows:
        path = transcript_path(root, row)
        if os.path.exists(path):
            scan(path, row, runs, out)
    for handle in out.values():
        handle.close()


def scan(path, row, runs, out):
    calls = []
    seen_calls = set()
    uses = {}          # id -> (index in order, block)
    order = []         # tool_use blocks in order
    results = {}       # id -> (text, is_error, calls so far)
    edits = 0
    tests = {}         # signature -> (edits at run, use id)
    shell_edits = 0
    outputs = []
    started = {}
    views = []
    row['_incoming'] = []
    for event in stream(path):
        if event[0] == 'incoming':
            row['_incoming'].append(len(order))
            continue
        if event[0] == 'call':
            if event[1] not in seen_calls:
                seen_calls.add(event[1])
                calls.append(event[1])
            continue
        if event[0] == 'use':
            block = event[1]
            started[block['id']] = event[2]
            uses[block['id']] = (len(order), block)
            order.append(block)
            if block.get('name') in ('Edit', 'Write', 'NotebookEdit'):
                edits += 1
            continue
        block, text = event[1], event[2]
        seconds = elapsed(started.get(block.get('tool_use_id')), event[3])
        entry = uses.get(block.get('tool_use_id'))
        if entry is None:
            continue
        index, use = entry
        results[use['id']] = (text, bool(block.get('is_error')), len(calls))
        base = {'role': row['role'], 'project': row['project'],
                'run': row['agent_id'] or row['session'], 'index': index}
        if block.get("is_error") and \
                ISOLATED in text[:300]:
            row.setdefault('_refused', []).append((index, base, use, text))
        if block.get('is_error') and NOT_READ in text[:300]:
            row.setdefault('_unread', []).append((index, base, use))
        view = viewed_file(use)
        if view and not block.get('is_error'):
            views.append((view, use.get('name'), len(text), len(calls)))
        if use.get('name') == 'Bash':
            outputs.append((len(text), len(calls), command_of(use), use))
            kind = runs.bash_kind(command_of(use))
            if kind == 'test':
                signature = runs.test_signature(command_of(use))
                previous = tests.get(signature)
                if previous is not None and previous[0] == edits:
                    write_rerun(out, dict(base, seconds=seconds),
                                previous[1], use, order, uses, results,
                                index)
                tests[signature] = (edits, use['id'])
    finish_refused(row, order, results, out)
    finish_unread(row, order, results, out)
    total = len(calls)
    for position, (view, tool, size, at) in enumerate(views):
        again = [t for v, t, _, _ in views[position + 1:] if v == view]
        out['views'].write(json.dumps({
            'role': row['role'], 'tool': tool, 'size': size,
            'carried': size * (total - at), 'file': view,
            'again': again[:1]}) + '\n')
    for size, at, command, use in outputs:
        out['output'].write(json.dumps({
            'role': row['role'], 'project': row['project'],
            'size': size, 'carried': size * (total - at),
            'command': command[:300],
            'background': bool((use.get('input') or {}).get(
                'run_in_background'))}) + '\n')


SHOW = re.compile(r'^(cat|head|tail|nl)\s+(-\S+\s+)*([^\s|;&<>$]+)\s*$|'
                  r'^sed -n\s+\S+\s+([^\s|;&<>$]+)\s*$')


def viewed_file(use):
    """The one file a Read or a plain cat/sed -n/head shows, as dir/name."""
    data = use.get('input') or {}
    if use.get('name') == 'Read':
        path = data.get('file_path') or ''
    elif use.get('name') == 'Bash':
        command = re.sub(r'^(cd \S+\s*&&\s*)+', '', data.get('command')
                         or '').strip()
        match = SHOW.match(command)
        if not match:
            return None
        path = (match.group(3) or match.group(4) or '').strip('\'"')
    else:
        return None
    return '/'.join(path.split('/')[-2:]) if path else None


def elapsed(start, end):
    if not start or not end:
        return 0
    def moment(text):
        return datetime.fromisoformat(text.replace('Z', '+00:00'))
    return round((moment(end) - moment(start)).total_seconds(), 1)


def reason_of(text):
    match = re.search(r'but this command (.{0,90})', text.replace('\n', ' '))
    reason = match.group(1) if match else '?'
    reason = re.sub(r'\(the variable \w+\)', '(the variable X)', reason)
    return reason[:70]


def describe(block):
    data = block.get('input') or {}
    return {'tool': block.get('name'),
            'command': (data.get('command') or data.get('file_path')
                        or data.get('pattern') or '')[:300]}


def finish_refused(row, order, results, out):
    """What the agent did next: the following tool calls, in order."""
    for index, base, use, text in row.pop('_refused', []):
        following = order[index + 1:index + 4]
        record = dict(base, command=command_of(use)[:600],
                      reason=reason_of(text),
                      next=[dict(describe(b), refused=ISOLATED in
                                 (results.get(b['id']) or ('',))[0][:600])
                            for b in following])
        out['refused'].write(json.dumps(dict(record, kind='detail')) + '\n')


def finish_unread(row, order, results, out):
    for index, base, use in row.pop('_unread', []):
        target = (use.get('input') or {}).get('file_path') or ''
        name = os.path.basename(target)
        tail = '/'.join(target.split('/')[-2:])
        last = None
        read_elsewhere = [
            (b.get('input') or {}).get('file_path')[-120:]
            for b in order[:index] if b.get('name') == 'Read'
            and ((b.get('input') or {}).get('file_path') or '')
            .endswith(tail) and (b.get('input') or {}).get(
                'file_path') != target]
        for back in range(index - 1, -1, -1):
            block = order[back]
            data = block.get('input') or {}
            blob = json.dumps(data)
            if block.get('name') in ('Edit', 'Write') and \
                    data.get('file_path') == target and \
                    (results.get(block['id']) or ('', True))[1]:
                continue
            if tail and tail in blob or (name and name in blob and
                                         block.get('name') == 'Bash'):
                last = (index - back, describe(block),
                        block.get('name') == 'Read' and
                        data.get('file_path') != target,
                        data.get('file_path'))
                break
        start = index - last[0] if last else 0
        resumed = sum(1 for at in row['_incoming'] if start < at <= index)
        out['unread'].write(json.dumps(dict(
            base, tool=use.get('name'), file=target[-120:],
            incoming_between=resumed,
            read_elsewhere=read_elsewhere[-1:],
            last=last)) + '\n')


def write_rerun(out, base, previous_id, use, order, uses, results, index):
    start = uses[previous_id][0]
    text, failed, _ = results.get(previous_id, ('', False, 0))
    between = [describe(b) for b in order[start + 1:index]]
    previous = uses[previous_id][1]
    out['rerun'].write(json.dumps(dict(
        base, previous=command_of(previous)[:400],
        previous_background=bool((previous.get('input') or {}).get(
            'run_in_background')),
        command=command_of(use)[:400],
        timeout=(use.get('input') or {}).get('timeout'),
        previous_size=len(text), previous_error=failed,
        previous_tail=[line[:160] for line in text.strip()
                       .splitlines()[-4:]],
        between=between[:12], between_count=len(between))) + '\n')


if __name__ == '__main__':
    main(*sys.argv[1:5])
