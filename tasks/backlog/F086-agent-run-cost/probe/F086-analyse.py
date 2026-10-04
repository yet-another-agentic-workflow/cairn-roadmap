"""Turn the rows of F086-runs.py and F086-task-status.py into tables.

Usage:
    uv run --python 3.11 python F086-analyse.py RUNS.jsonl STATUS.jsonl \
        [FROM-DATE [TO-DATE]] [--exclude-agent ID]

Prints plain-text tables, one section per question of the F086 probe.
Role and task id are assigned here. A main session (<session>.jsonl)
is a 'lead' when it launched LEAD_AGENTS or more agents, else 'main'
(sparring, questions, working alone). A subagent's role comes from the
launch description, then the prompt's opening sentence (the heuristic
of the 2026-10-04 probe, plus a few labels for 'other').
Costs use the prices in F086-runs.py and are estimates.
It only reads and prints.
"""
import collections
import json
import re
import statistics
import sys
from datetime import datetime, timedelta

ROLES = [
    ('preparer', r'\bprepar', r'\bprepar'),
    ('executor', r'\bexecut', r'\bexecut'),
    ('reviewer', r'\breview', r'\breview(er)?\b'),
    ('filer', r'^file\b|\bfiler?\b|\bfiling\b',
     r'\bfiler\b|^file \w+ (small )?(roadmap )?tasks?\b'),
]
OTHER_DETAIL = [
    ('updater', r'task-update|^update\b'),
    ('device', r'apk|emulator|phone|device|s23|adb|reproduce'),
    ('survey', r'survey|inventory|map |read |ground|report|summar|'
               r'extract|investigat|answer|sweep|spec|check'),
    ('writer', r'write|rewrite|draft|fold|replace|split|create|record|'
               r'move|add |drop|pilot'),
]
TASK_ID = re.compile(r'\b([A-Z]\d{3})\b')
TOOL_ORDER = ['test', 'build', 'lint', 'commit', 'device', 'board', 'git',
              'shell', 'wait_bg', 'read', 'edit', 'agent', 'agent_msg',
              'skill', 'toolsearch', 'web', 'browser', 'handback',
              'other_tool', 'unknown']
ROLE_ORDER = ['lead', 'main', 'preparer', 'executor', 'reviewer', 'filer',
              'other']
LEAD_AGENTS = 5   # Agent launches that make a main session a lead


def median(values):
    values = [v for v in values if v is not None]
    return statistics.median(values) if values else 0


def p(values, fraction):
    values = sorted(v for v in values if v is not None)
    if not values:
        return 0
    return values[min(len(values) - 1, int(fraction * len(values)))]


def when(text):
    return datetime.fromisoformat(text.replace('Z', '+00:00'))


def opening(prompt):
    return re.split(r'(?<=[.:])\s', (prompt or '').strip(), 1)[0][:200]


def role_of(row):
    if row['kind'] == 'lead':
        agents = row['tool_name_count'].get('Agent', 0) + \
            row['tool_name_count'].get('Task', 0)
        if agents >= LEAD_AGENTS:
            return 'lead', 'agents'
        return 'main', 'few agents'
    launch = row.get('launch') or {}
    description = (launch.get('description') or row.get('meta_description')
                   or '').lower()
    first = opening(launch.get('prompt') or row['prompt_head']).lower()
    for name, on_description, _ in ROLES:
        if re.search(on_description, description):
            return name, 'description'
    for name, _, on_prompt in ROLES:
        if re.search(on_prompt, first):
            return name, 'prompt'
    for detail, pattern in OTHER_DETAIL:
        if re.search(pattern, description):
            return 'other', detail
    return 'other', 'none'


def task_of(row):
    launch = row.get('launch') or {}
    texts = [launch.get('description') or row.get('meta_description') or '',
             (launch.get('prompt') or row['prompt_head'] or '')[:400]]
    for text in texts:
        match = TASK_ID.search(text)
        if match:
            return match.group(1)
    return None


def tokens_total(row):
    return sum(row['tokens'].values())


def processed(row):
    """Tokens the model read or wrote: context of every call + output."""
    return row['context_sum'] + row['tokens'].get('output', 0)


def load(runs_path, start, end, exclude):
    rows = [json.loads(line) for line in open(runs_path)]
    rows = [r for r in rows if r['first'] and r['api_calls']
            and start <= r['first'][:10] <= end
            and r['agent_id'] not in exclude]
    by_agent = {r['agent_id']: r for r in rows if r['agent_id']}
    for row in rows:
        row['role'], row['role_source'] = role_of(row)
        row['task'] = task_of(row) if row['kind'] == 'subagent' else None
        parent = by_agent.get(row.get('parent_agent'))
        if row['task'] is None and parent is not None:
            row['task'] = task_of(parent)
        row['week'] = when(row['first']).strftime('%G-W%V')
        row['tool_total_s'] = sum(row['tool_s'].values())
    return rows


def section(title):
    print('\n## ' + title)


def table(header, lines):
    widths = [max(len(str(x)) for x in col)
              for col in zip(header, *lines)] if lines else []
    for line in [header] + lines:
        print('  '.join(str(x).rjust(w) for x, w in zip(line, widths)))


def by(rows, key):
    groups = collections.defaultdict(list)
    for row in rows:
        groups[key(row)].append(row)
    return groups


def coverage(rows):
    section('0. Coverage')
    print('runs', len(rows), 'from', min(r['first'] for r in rows)[:10],
          'to', max(r['last'] for r in rows)[:10])
    lines = []
    for (project, kind), group in sorted(
            by(rows, lambda r: (r['project'], r['kind'])).items()):
        lines.append((project, kind, len(group)))
    table(('project', 'kind', 'runs'), lines)
    subs = [r for r in rows if r['kind'] == 'subagent']
    print('subagent role sources', dict(collections.Counter(
        r['role_source'] for r in subs)))
    print('subagents with a task id', sum(1 for r in subs if r['task']),
          'of', len(subs))
    print('models (API calls)', dict(sum(
        (collections.Counter(r['models']) for r in rows),
        collections.Counter())))


def per_role(rows):
    section('A. Per role: size of a run (medians; totals where marked)')
    lines = []
    for role in ROLE_ORDER:
        group = [r for r in rows if r['role'] == role]
        if not group:
            continue
        lines.append((
            role, len(group),
            '%.1f' % (median(r['active_s'] for r in group) / 60),
            '%.1f' % (sum(r['active_s'] for r in group) / 3600),
            '%.1f' % (median(r['wall_s'] for r in group) / 60),
            median(r['api_calls'] for r in group),
            '%.0f' % (median(r['context_first'] for r in group) / 1e3),
            '%.0f' % (median(r['context_peak'] for r in group) / 1e3),
            '%.1f' % (median(processed(r) for r in group) / 1e6),
            '%.0f' % (sum(processed(r) for r in group) / 1e6),
            '%.2f' % median(r['est_cost_usd'] for r in group),
            '%.0f' % sum(r['est_cost_usd'] for r in group)))
    table(('role', 'runs', 'act min', 'act h tot', 'wall min', 'calls',
           'ctx1 k', 'peak k', 'proc M', 'proc M tot', 'est $',
           'est $ tot'), lines)
    mix = collections.Counter()
    for row in rows:
        mix.update(row['tokens'])
    total = sum(mix.values())
    print('token classes (all runs, exact):',
          {k: '%.0fM (%.1f%%)' % (v / 1e6, 100 * v / total)
           for k, v in mix.items()})
    cost = sum(r['est_cost_usd'] for r in rows)
    print('est cost all runs: $%.0f' % cost)
    shares = collections.Counter()
    for row in rows:
        shares.update(cost_split(row))
    print('est cost by token class:', {k: '%.0f%%' % (100 * v / cost)
                                       for k, v in shares.items()})


def cost_split(row):
    """Estimated dollars per token class, at the run's main model."""
    prices = PRICES.get(main_model(row))
    if not prices:
        return {}
    tokens = row['tokens']
    fresh, write5, write1, read, out = prices
    return {'input': tokens.get('input', 0) * fresh / 1e6,
            'write': (tokens.get('write_5m', 0) * write5
                      + tokens.get('write_1h', 0) * write1) / 1e6,
            'read': tokens.get('read', 0) * read / 1e6,
            'output': tokens.get('output', 0) * out / 1e6}


PRICES = {
    'claude-opus-5-5': (4.0, 5.0, 8.0, 0.20, 20.0),
    'claude-opus-5': (5.0, 6.25, 10.0, 0.50, 25.0),
    'claude-fable-5-1': (10.0, 12.5, 20.0, 0.25, 50.0),
    'claude-sonnet-5': (2.0, 2.5, 4.0, 0.20, 10.0),
}


def main_model(row):
    models = {k: v for k, v in row['models'].items() if k in PRICES}
    return max(models, key=models.get) if models else None


def time_split(rows):
    section('1. Where the time goes: share of active time (sum per role)')
    lines = []
    for role in ROLE_ORDER:
        group = [r for r in rows if r['role'] == role]
        if not group:
            continue
        active = sum(r['active_s'] for r in group) or 1
        tools = collections.Counter()
        for row in group:
            tools.update(row['tool_s'])
        line = [role, '%.0f' % (active / 3600),
                '%.0f' % (100 * sum(r['model_s'] for r in group) / active)]
        for kind in ('test', 'build', 'lint', 'commit', 'device', 'shell',
                     'git', 'board', 'wait_bg', 'read', 'edit', 'agent'):
            line.append('%.0f' % (100 * tools.get(kind, 0) / active))
        lines.append(line)
    table(('role', 'act h', 'model%', 'test', 'build', 'lint', 'commit',
           'device', 'shell', 'git', 'board', 'wait', 'read', 'edit',
           'agent'), lines)
    seconds_per_call(rows)
    longest(rows)


def seconds_per_call(rows):
    print('\nmodel seconds per API call (median of run medians):')
    lines = []
    for role in ROLE_ORDER:
        group = [r for r in rows if r['role'] == role]
        if group:
            lines.append((role, '%.1f' % median(
                r['model_s'] / r['api_calls'] for r in group),
                '%.0f' % median(r['context_sum'] / r['api_calls']
                                for r in group)))
    table(('role', 's/call', 'mean ctx'), lines)


def longest(rows):
    waits = collections.Counter()
    biggest = []
    for row in rows:
        for seconds, kind, text in row['longest_waits']:
            if kind == 'ask_user':
                continue
            biggest.append((seconds, kind, row['role'], text[:70]))
            if seconds > 300:
                waits[kind] += 1
    biggest.sort(reverse=True)
    print('\nsingle tool waits over 5 min, by kind:', dict(waits))
    for item in biggest[:10]:
        print('  %6.0f s  %-7s %-9s %s' % item)


def tests(rows):
    section('1b. Test runs and repeats')
    lines = []
    for (project, role), group in sorted(by(
            rows, lambda r: (r['project'], r['role'])).items()):
        calls = seconds = repeat = repeat_s = same = same_s = 0
        for row in group:
            seen = {}
            for signature, elapsed, edits in row['tests']:
                calls += 1
                seconds += elapsed
                if signature in seen:
                    repeat += 1
                    repeat_s += elapsed
                    if seen[signature] == edits:
                        same += 1
                        same_s += elapsed
                seen[signature] = edits
        if calls:
            lines.append((project, role, calls, '%.1f' % (seconds / 3600),
                          repeat, '%.1f' % (repeat_s / 3600), same,
                          '%.1f' % (same_s / 3600)))
    table(('project', 'role', 'test calls', 'h', 'repeats', 'rep h',
           'no-edit reruns', 'no-edit h'), lines)
    print('repeats = same command again in the run; no-edit = and no '
          'Edit/Write since (edits by shell are not seen)')
    reviewer_reruns(rows)
    commits(rows)


def normal_signature(signature):
    signature = re.sub(r'\S*worktrees/agent-\w+\S*', 'WT', signature)
    signature = re.sub(r'/tmp/claude-\S+', 'TMP', signature)
    signature = re.sub(r'CARGO_TARGET_DIR=\S+', '', signature)
    return ' '.join(signature.split())


def reviewer_reruns(rows):
    executed = collections.defaultdict(set)
    for row in rows:
        if row['role'] == 'executor' and row['task']:
            for signature, _, _ in row['tests']:
                executed[(row['project'], row['task'])].add(
                    normal_signature(signature))
    total = same = 0.0
    runs = with_tests = 0
    for row in rows:
        if row['role'] != 'reviewer' or not row['task']:
            continue
        runs += 1
        seconds = sum(t[1] for t in row['tests'])
        with_tests += 1 if row['tests'] else 0
        total += seconds
        known = executed.get((row['project'], row['task']), set())
        same += sum(t[1] for t in row['tests']
                    if normal_signature(t[0]) in known)
    print('\nreviewer runs with a task: %d, %d ran tests; test time %.1f h,'
          ' of which %.1f h on a command the task\'s executor also ran'
          % (runs, with_tests, total / 3600, same / 3600))
    per_run = [sum(t[1] for t in r['tests']) / 60 for r in rows
               if r['role'] == 'reviewer' and r['tests']]
    print('reviewer test minutes per run that tested: median %.1f, '
          'p90 %.1f' % (median(per_run), p(per_run, .9)))


def commits(rows):
    print('\ncommits (the hook runs inside the commit call):')
    lines = []
    for (project, role), group in sorted(by(
            rows, lambda r: (r['project'], r['role'])).items()):
        items = [c for r in group for c in r['commits']]
        if not items:
            continue
        after_test = [c for c in items if c[1] == 0]
        lines.append((project, role, len(items),
                      '%.0f' % median(c[0] for c in items),
                      '%.1f' % (sum(c[0] for c in items) / 3600),
                      len(after_test),
                      '%.1f' % (sum(c[0] for c in after_test) / 3600)))
    table(('project', 'role', 'commits', 'med s', 'h',
           'right after a test', 'h'), lines)


def tokens(rows):
    section('2. Where the tokens go')
    lines = []
    for role in ROLE_ORDER:
        group = [r for r in rows if r['role'] == role]
        if not group:
            continue
        fixed = sum(r['context_first'] * r['api_calls'] for r in group)
        total = sum(r['context_sum'] for r in group) or 1
        small = sum(r['small_rounds'] for r in group)
        calls = sum(r['api_calls'] for r in group)
        small_ctx = sum(r['small_rounds_context'] for r in group)
        tool_calls = sum(sum(r['tool_count'].values()) for r in group)
        lines.append((
            role, '%.0f' % median(r['prompt_chars'] for r in group),
            '%.0f' % (median(r['context_first'] for r in group) / 1e3),
            '%.0f' % (median(r['context_at'].get('10') for r in group)
                      / 1e3),
            '%.0f' % (100 * fixed / total),
            '%.2f' % (tool_calls / calls),
            '%.0f' % (100 * small / calls),
            '%.0f' % (100 * small_ctx / total),
            median(r['first_edit_call'] for r in group
                   if r['first_edit_call']),
            '%.1f' % (median(r['active_at_first_edit_s'] for r in group
                             if r['active_at_first_edit_s']) / 60)))
    table(('role', 'brief chr', 'ctx@1 k', 'ctx@10 k', 'start%',
           'tools/call', 'small%', 'small ctx%', '1st edit call',
           '1st edit min'), lines)
    after = collections.Counter()
    for row in rows:
        if row['kind'] == 'subagent':
            after.update(row.get('small_rounds_after', {}))
    total = sum(after.values())
    print('subagent small rounds by the tools whose results came before '
          'them:', ', '.join('%s %.0f%%' % (k, 100 * v / total)
                             for k, v in after.most_common(8)))
    print('start% = share of all context tokens that is the first call\'s'
          ' context carried by every later call')
    print('small = calls after less than 300 characters of new input')
    fill(rows)
    carried(rows)
    largest(rows)


def fill(rows):
    print('\ncontext fill: characters added to context, by source (share):')
    lines = []
    for role in ROLE_ORDER:
        group = [r for r in rows if r['role'] == role]
        chars = collections.Counter()
        for row in group:
            chars.update(row['result_chars'])
        total = sum(chars.values()) or 1
        top = chars.most_common(7)
        lines.append((role, '%.0fM' % (total / 1e6), ', '.join(
            '%s %.0f%%' % (k, 100 * v / total) for k, v in top)))
    table(('role', 'chars', 'largest sources'), lines)


def chars_per_token(rows):
    """Characters per token, from calls that followed a large result."""
    ratios = [chars / tokens for row in rows
              for chars, tokens in row.get('calibration', [])
              if tokens > 1000]
    return median(ratios) if ratios else 4.0


def carried(rows):
    ratio = chars_per_token(rows)
    print('\ncalibration: %.2f characters per token of new context '
          '(estimate)' % ratio)
    print('carried: a source\'s size x the calls after it, in tokens '
          '(estimate), and its est $ at the cache-read price:')
    lines = []
    for role in ROLE_ORDER:
        group = [r for r in rows if r['role'] == role]
        carry = collections.Counter()
        dollars = collections.Counter()
        for row in group:
            price = (PRICES.get(main_model(row)) or (0, 0, 0, 0, 0))[3]
            for source, value in row.get('carried_chars', {}).items():
                carry[source] += value / ratio
                dollars[source] += value / ratio * price / 1e6
        reads = sum(r['tokens'].get('read', 0) for r in group) or 1
        top = carry.most_common(5)
        lines.append((role, '%.0f' % (sum(carry.values()) / 1e6),
                      '%.0f' % (100 * sum(carry.values()) / reads),
                      ', '.join('%s %.0fM $%.0f' % (k, v / 1e6, dollars[k])
                                for k, v in top)))
    table(('role', 'carried M', '% of reads', 'top sources'), lines)


def largest(rows):
    items = []
    for row in rows:
        for size, kind, text in row['largest_results']:
            items.append((size, row['role'], kind, text[:80]))
    items.sort(reverse=True)
    print('\nlargest single tool results (characters):')
    for item in items[:8]:
        print('  %7d %-9s %-6s %s' % item)
    big = collections.Counter(r['role'] for r in rows
                              for s, _, _ in r['largest_results']
                              if s > 40000)
    print('results over 40k characters, by role:', dict(big))


def resumes(rows):
    section('3. Resumes and cache rewrites')
    lines = []
    for role in ROLE_ORDER:
        group = [r for r in rows if r['role'] == role]
        kinds = ('message',) if role != 'lead' else ('prompt', 'peer')
        messages = [m for r in group for m in r['incoming']
                    if m[0] in kinds]
        resumed = sum(1 for r in group if any(
            m[0] in kinds for m in r['incoming']))
        rewrites = [w for r in group for w in r['rewrites']]
        cost = sum(rewrite_cost(r, w) for r in group for w in r['rewrites'])
        lines.append((role, len(group), resumed, len(messages),
                      len(rewrites),
                      '%.0f' % (median(w['written'] for w in rewrites)
                                / 1e3),
                      '%.0f' % (sum(w['written'] for w in rewrites) / 1e6),
                      '%.0f' % cost))
    table(('role', 'runs', 'resumed', 'messages', 'rewrites',
           'med written k', 'written M', 'extra est $'), lines)
    causes = collections.Counter()
    written = collections.Counter()
    for row in rows:
        for w in row['rewrites']:
            key = (row['kind'], w['cause'],
                   idle_band(w['since_previous_call_s']))
            causes[key] += 1
            written[key] += w['written']
    print('rewrites by run kind, cause, time since the previous call:')
    for key, count in sorted(causes.items()):
        print('  %-8s %-12s %-6s %4d rewrites %5.1fM tokens' % (
            key + (count, written[key] / 1e6)))
    ttl = collections.Counter()
    for row in rows:
        ttl['5m'] += row['tokens'].get('write_5m', 0)
        ttl['1h'] += row['tokens'].get('write_1h', 0)
    print('cache writes by TTL (exact tokens):', {
        k: '%.0fM' % (v / 1e6) for k, v in ttl.items()})
    fresh_start(rows)


def idle_band(seconds):
    if seconds < 300:
        return '<5m'
    if seconds < 3600:
        return '5-60m'
    return '>1h'


def rewrite_cost(row, rewrite):
    """Extra dollars of a rewrite over reading the same tokens."""
    prices = PRICES.get(main_model(row))
    if not prices:
        return 0
    share_1h = row['tokens'].get('write_1h', 0) / max(1, (
        row['tokens'].get('write_1h', 0) + row['tokens'].get('write_5m', 0)))
    write = prices[2] * share_1h + prices[1] * (1 - share_1h)
    return rewrite['written'] * (write - prices[3]) / 1e6


def fresh_start(rows):
    print('\na fresh run, to compare with a resume (medians):')
    lines = []
    for role in ('preparer', 'executor', 'reviewer'):
        group = [r for r in rows if r['role'] == role]
        rewrites = [w for r in group for w in r['rewrites']
                    if w['cause'] == 'message'
                    and w['since_previous_call_s'] >= 300]
        lines.append((role,
                      '%.0f' % (median(r['context_at'].get('10')
                                       for r in group) / 1e3),
                      '%.1f' % (median(r['active_at_call_10_s']
                                       for r in group) / 60),
                      '%.1f' % (median(r['active_at_first_edit_s']
                                       for r in group) / 60),
                      '%.0f' % (median(w['written'] for w in rewrites)
                                / 1e3)))
    table(('role', 'fresh ctx@10 k', 'fresh min to call 10',
           'fresh min to 1st edit', 'resume rewrite k'), lines)
    late = [(r, w) for r in rows for w in r['rewrites']
            if r['kind'] == 'subagent' and w['cause'] == 'message'
            and w['since_previous_call_s'] >= 300]
    print('subagent resumes more than 5 min after the last call: %d, '
          '%.0fM tokens rewritten, extra est $%.0f over a cache read' % (
              len(late), sum(w['written'] for _, w in late) / 1e6,
              sum(rewrite_cost(r, w) for r, w in late)))
    waits = [(r, w) for r in rows for w in r['rewrites']
             if w['cause'] == 'none' and w['since_previous_call_s'] >= 300]
    print('rewrites after a tool wait over 5 min (no message): %d, '
          '%.0fM tokens, extra est $%.0f' % (
              len(waits), sum(w['written'] for _, w in waits) / 1e6,
              sum(rewrite_cost(r, w) for r, w in waits)))


def tasks(rows, status_path):
    section('4. Per task: runs, review rounds, cost, lead time')
    status = [json.loads(line) for line in open(status_path)]
    known = collections.defaultdict(set)
    for item in status:
        known[item['project']].add(item['task'])
    per_task = collections.defaultdict(list)
    for row in rows:
        if row['kind'] == 'subagent' and row['task']:
            project = row['project']
            if row['task'] not in known[project]:
                other = 'cairn' if project == 'keepclone' else 'keepclone'
                if row['task'] in known[other]:
                    project = other
            per_task[(project, row['task'])].append(row)
    history = by(status, lambda s: (s['project'], s['task']))
    summary = [task_line(key, group, history.get(key, []))
               for key, group in per_task.items()]
    worked = [s for s in summary if s['executor']]
    print('tasks with runs', len(summary), '| with an executor run',
          len(worked), '| of those accepted (done)',
          sum(1 for s in worked if s['accepted']))
    rounds = collections.Counter(min(s['reviewer'], 4) for s in worked)
    print('tasks by reviewer runs (4 = 4 or more):', dict(sorted(
        rounds.items())))
    lines = []
    for count in sorted(rounds):
        group = [s for s in worked if min(s['reviewer'], 4) == count]
        lines.append((count, len(group),
                      '%.1f' % median(s['runs'] for s in group),
                      '%.0f' % median(s['active_min'] for s in group),
                      '%.0f' % (median(s['processed'] for s in group)
                                / 1e6),
                      '%.1f' % median(s['cost'] for s in group),
                      '%.1f' % median(s['lead_h'] for s in group
                                      if s['lead_h'] is not None),
                      '%.0f' % median(s['review_cost'] for s in group)))
    table(('reviewer runs', 'tasks', 'runs', 'agent act min',
           'proc M', 'est $', 'start->accept h', 'review est $'), lines)
    roles = collections.Counter()
    for s in worked:
        for role in ('preparer', 'executor', 'reviewer', 'filer', 'other'):
            roles[role] += s[role]
    print('runs per worked task (mean):', {
        k: '%.2f' % (v / len(worked)) for k, v in roles.items()})
    lead_times(worked)
    top = sorted(worked, key=lambda s: -s['cost'])[:8]
    print('most expensive tasks (agent runs only):')
    for s in top:
        print('  %s %s runs %d (prep %d exec %d rev %d) act %.0f min '
              'est $%.0f lead %.1f h' % (
                  s['project'], s['task'], s['runs'], s['preparer'],
                  s['executor'], s['reviewer'], s['active_min'],
                  s['cost'], s['lead_h'] or -1))
    return worked


def task_line(key, group, history):
    roles = collections.Counter(r['role'] for r in group)
    starts = [when(r['first']) for r in group if r['role'] == 'executor']
    started = [when(s['time']) for s in history
               if s['after'] == 'in-progress']
    start = min(starts + started) if (starts or started) else None
    done = [when(s['time']) for s in history if s['after'] == 'done']
    accepted = min((d for d in done if start and d > start), default=None)
    reviewed = [when(r['last']) for r in group if r['role'] == 'reviewer']
    review = [when(s['time']) for s in history if s['after'] == 'review']
    first_review = min((r for r in review if start and r > start),
                       default=None)
    readied = [when(s['time']) for s in history if s['after'] == 'ready']
    ready = max((r for r in readied if start and r <= start), default=None)
    return {
        'project': key[0], 'task': key[1], 'runs': len(group),
        'preparer': roles['preparer'], 'executor': roles['executor'],
        'reviewer': roles['reviewer'], 'filer': roles['filer'],
        'other': roles['other'],
        'active_min': sum(r['active_s'] for r in group) / 60,
        'processed': sum(processed(r) for r in group),
        'cost': sum(r['est_cost_usd'] for r in group),
        'review_cost': sum(r['est_cost_usd'] for r in group
                           if r['role'] == 'reviewer'),
        'accepted': accepted is not None,
        'lead_h': (accepted - start).total_seconds() / 3600
        if accepted else None,
        'exec_h': (first_review - start).total_seconds() / 3600
        if first_review else None,
        'review_h': (accepted - first_review).total_seconds() / 3600
        if accepted and first_review else None,
        'wait_h': (start - ready).total_seconds() / 3600 if ready else None,
        'accept_wait_h': (accepted - max(reviewed)).total_seconds() / 3600
        if accepted and reviewed and accepted > max(reviewed) else None,
        'week': start.strftime('%G-W%V') if start else None}


def lead_times(worked):
    done = [s for s in worked if s['lead_h'] is not None]
    print('start -> accept, %d accepted tasks: median %.1f h, p75 %.1f h,'
          ' p90 %.1f h' % (len(done), median(s['lead_h'] for s in done),
                           p([s['lead_h'] for s in done], .75),
                           p([s['lead_h'] for s in done], .9)))
    print('  start -> first review status: median %.1f h; review status ->'
          ' accept: median %.1f h; ready -> start: median %.1f h' % (
              median(s['exec_h'] for s in done),
              median(s['review_h'] for s in done),
              median(s['wait_h'] for s in done)))
    print('  last reviewer run ends -> accept: median %.2f h, p75 %.2f h'
          % (median(s['accept_wait_h'] for s in done),
             p([s['accept_wait_h'] for s in done
                if s['accept_wait_h'] is not None], .75)))


def spread(rows):
    section('5. The spread: most expensive 10% of subagent runs')
    subs = sorted((r for r in rows if r['kind'] == 'subagent'),
                  key=lambda r: -processed(r))
    cut = max(1, len(subs) // 10)
    top, rest = subs[:cut], subs[cut:]
    share = sum(processed(r) for r in top) / sum(processed(r) for r in subs)
    cost = sum(r['est_cost_usd'] for r in top) / sum(
        r['est_cost_usd'] for r in subs)
    print('ranked by tokens processed (not $, which mixes model prices)')
    print('top %d runs: %.0f%% of subagent tokens, %.0f%% of est cost; '
          'threshold %.1fM tokens' % (cut, 100 * share, 100 * cost,
                                       processed(top[-1]) / 1e6))
    print('weeks of top runs:', dict(collections.Counter(
        r['week'] for r in top)), '| tasks:', dict(collections.Counter(
            r['task'] for r in top).most_common(6)))
    print('roles in top:', dict(collections.Counter(r['role'] for r in top)),
          '| in rest:', dict(collections.Counter(r['role'] for r in rest)))
    measures = [
        ('api calls', lambda r: r['api_calls']),
        ('active min', lambda r: r['active_s'] / 60),
        ('peak ctx k', lambda r: r['context_peak'] / 1e3),
        ('mean ctx k', lambda r: r['context_sum'] / r['api_calls'] / 1e3),
        ('ctx@1 k', lambda r: r['context_first'] / 1e3),
        ('brief chars', lambda r: r['prompt_chars']),
        ('messages in', lambda r: sum(1 for m in r['incoming']
                                      if m[0] == 'message')),
        ('rewrites', lambda r: len(r['rewrites'])),
        ('test calls', lambda r: len(r['tests'])),
        ('edits', lambda r: r['tool_count'].get('edit', 0)),
        ('errors', lambda r: sum(r['errors'].values())),
        ('opus 5 share', lambda r: r['models'].get('claude-opus-5', 0)
         / r['api_calls']),
        ('fable share', lambda r: r['models'].get('claude-fable-5-1', 0)
         / r['api_calls'])]
    lines = []
    for name, measure in measures:
        lines.append((name, '%.1f' % median(measure(r) for r in top),
                      '%.1f' % median(measure(r) for r in rest)))
    table(('measure (median)', 'top 10%', 'rest'), lines)
    for role in ('executor', 'reviewer', 'preparer'):
        group = sorted((r for r in subs if r['role'] == role),
                       key=lambda r: -r['est_cost_usd'])
        if group:
            cut = max(1, len(group) // 10)
            print('%s: top 10%% runs = %.0f%% of role est cost; median '
                  'top $%.1f vs rest $%.1f' % (
                      role, 100 * sum(r['est_cost_usd'] for r in group[:cut])
                      / sum(r['est_cost_usd'] for r in group),
                      median(r['est_cost_usd'] for r in group[:cut]),
                      median(r['est_cost_usd'] for r in group[cut:])))


FILL_GROUPS = [
    ('agent reports', ('in:peer', 'in:notification', 'agent', 'agent_msg')),
    ('own briefs', ('own:brief',)),
    ('own text', ('own:text',)),
    ('own tool input', ('own:tool_input',)),
    ('own checks', ('shell', 'read', 'git', 'board', 'test', 'build',
                    'lint', 'device', 'wait_bg', 'commit', 'edit')),
    ('maintainer', ('in:prompt', 'ask_user')),
    ('rules/skills', ('rules', 'meta', 'skill', 'toolsearch')),
]


def fill_groups(chars):
    total = sum(chars.values()) or 1
    shares = {}
    for name, sources in FILL_GROUPS:
        shares[name] = sum(chars.get(k, 0) for k in sources) / total
    shares['rest'] = 1 - sum(shares.values())
    return shares


def lead(rows):
    section('6. The lead (main session with %d+ Agent launches)'
            % LEAD_AGENTS)
    leads = sorted((r for r in rows if r['role'] == 'lead'),
                   key=lambda r: r['first'])
    sub_cost = collections.Counter()
    for row in rows:
        if row['kind'] == 'subagent':
            sub_cost[row['session']] += row['est_cost_usd']
    lines = []
    for row in leads:
        hours = max(row['active_s'] / 3600, .01)
        share = row['est_cost_usd'] / max(
            1e-9, row['est_cost_usd'] + sub_cost[row['session']])
        model = (main_model(row) or '?').replace('claude-', '')
        timeline = [c for _, c in row['context_timeline'] if c]
        quarter = [timeline[int(f * (len(timeline) - 1))] // 1000
                   for f in (.25, .5, .75)] if timeline else []
        lines.append((row['session'][:8], row['first'][:10], model,
                      '%.1f' % (row['wall_s'] / 3600), '%.1f' % hours,
                      row['api_calls'],
                      row['tool_name_count'].get('Agent', 0),
                      '%d/%s/%d' % (row['context_first'] // 1000,
                                    '/'.join(str(q) for q in quarter),
                                    row['context_peak'] // 1000),
                      '%.0f' % ((row['context_peak'] - row['context_first'])
                                / 1e3 / hours),
                      '%.0f' % row['est_cost_usd'],
                      '%.0f' % sub_cost[row['session']],
                      '%.0f%%' % (100 * share)))
    table(('session', 'date', 'model', 'wall h', 'act h', 'calls',
           'agents', 'ctx k 1st/25/50/75%/peak', 'k/act h', 'lead $',
           'subagents $', 'lead share'), lines)
    lead_totals(leads, sub_cost)
    lines = []
    for row in leads:
        shares = fill_groups(row['result_chars'])
        lines.append([row['session'][:8]] + ['%.0f' % (100 * shares[n])
                                             for n, _ in FILL_GROUPS]
                     + ['%.0f' % (100 * shares['rest'])])
    print('\nwhat fills a lead\'s context (%% of characters added):')
    table(['session'] + [n for n, _ in FILL_GROUPS] + ['rest'], lines)
    carried = collections.Counter()
    for row in leads:
        carried.update(row.get('carried_chars', {}))
    shares = fill_groups(carried)
    print('the same, weighted by the calls that re-read it (carried): '
          + ', '.join('%s %.0f%%' % (k, 100 * v)
                      for k, v in shares.items()))
    main_sessions(rows)


def lead_totals(leads, sub_cost):
    tokens = collections.Counter()
    for row in leads:
        tokens.update(row['tokens'])
    cost = sum(r['est_cost_usd'] for r in leads)
    subs = sum(sub_cost[r['session']] for r in leads)
    print('leads: %d, wall %.0f h, active %.0f h, %d calls; tokens (exact) '
          '%s; est $%.0f = %.0f%% of their sessions (lead + subagents '
          '$%.0f)' % (
              len(leads), sum(r['wall_s'] for r in leads) / 3600,
              sum(r['active_s'] for r in leads) / 3600,
              sum(r['api_calls'] for r in leads),
              {k: '%.0fM' % (v / 1e6) for k, v in tokens.items()}, cost,
              100 * cost / max(1, cost + subs), subs))
    print('lead model s/call: median %.1f; peak context median %.0fk, '
          'max %.0fk; compactions %d' % (
              median(r['model_s'] / r['api_calls'] for r in leads),
              median(r['context_peak'] for r in leads) / 1e3,
              max(r['context_peak'] for r in leads) / 1e3,
              sum(r['compactions'] for r in leads)))
    rewrites = [w for r in leads for w in r['rewrites']]
    print('lead cache rewrites: %d, %.0fM tokens; by time since the '
          'previous call %s (leads write with the 1-hour TTL)' % (
              len(rewrites), sum(w['written'] for w in rewrites) / 1e6,
              dict(collections.Counter(idle_band(w['since_previous_call_s'])
                                       for w in rewrites))))


def main_sessions(rows):
    group = [r for r in rows if r['role'] == 'main']
    tokens = collections.Counter()
    for row in group:
        tokens.update(row['tokens'])
    print('\nmain sessions with fewer than %d Agent launches (sparring, '
          'questions, working alone): %d sessions, active %.0f h, %d '
          'calls, est $%.0f; median %.0f min, %d calls, peak %.0fk' % (
              LEAD_AGENTS, len(group),
              sum(r['active_s'] for r in group) / 3600,
              sum(r['api_calls'] for r in group),
              sum(r['est_cost_usd'] for r in group),
              median(r['active_s'] for r in group) / 60,
              median(r['api_calls'] for r in group),
              median(r['context_peak'] for r in group) / 1e3))
    print('  by week:', dict(collections.Counter(r['week'] for r in group)))


def compare(rows, worked):
    section('7. keepclone and cairn; by week')
    lines = []
    for (project, role), group in sorted(by(
            rows, lambda r: (r['project'], r['role'])).items()):
        lines.append((project, role, len(group),
                      '%.1f' % (median(r['active_s'] for r in group) / 60),
                      '%.1f' % (median(processed(r) for r in group) / 1e6),
                      '%.2f' % median(r['est_cost_usd'] for r in group),
                      '%.0f' % (100 * sum(r['model_s'] for r in group)
                                / max(1, sum(r['active_s'] for r in group)))))
    table(('project', 'role', 'runs', 'act min', 'proc M', 'est $',
           'model%'), lines)
    lines = []
    for week, group in sorted(by(rows, lambda r: r['week']).items()):
        line = [week, len(group), '%.0f' % sum(r['est_cost_usd']
                                               for r in group)]
        for role in ('preparer', 'executor', 'reviewer'):
            members = [r for r in group if r['role'] == role]
            line.append('%d/%.0f/%.1f' % (
                len(members), median(r['active_s'] for r in members) / 60,
                median(processed(r) for r in members) / 1e6))
        weekly = [s for s in worked if s['week'] == week]
        line.append(len(weekly))
        line.append('%.1f' % median(s['cost'] for s in weekly))
        lines.append(line)
    table(('week', 'runs', 'est $', 'prep n/min/M', 'exec n/min/M',
           'rev n/min/M', 'tasks', '$/task'), lines)


def waste(rows):
    section('8. Measures of possible waste')
    errors = collections.Counter()
    error_ctx = 0.0
    for row in rows:
        errors.update(row['errors'])
        mean = row['context_sum'] / row['api_calls']
        error_ctx += sum(row['errors'].values()) * mean
    print('failed or denied tool calls by class (exact):', dict(
        errors.most_common()))
    error_s = sum(sum(r['errors'].values()) * r['model_s'] / r['api_calls']
                  for r in rows)
    print('rounds after them carry ~%.0fM context tokens and ~%.1f h of '
          'model time (estimate: one round each)' % (error_ctx / 1e6,
                                                      error_s / 3600))
    by_role = collections.Counter()
    for row in rows:
        by_role[row['role']] += row['errors'].get('outside_worktree', 0) \
            + row['errors'].get('edit_before_read', 0)
    print('outside_worktree + edit_before_read by role:', dict(by_role))
    seconds = collections.Counter()
    for row in rows:
        for name, count in row['errors'].items():
            seconds[name] += count * row['model_s'] / row['api_calls']
    print('model time of the round after each, by class (estimate, h):',
          {k: '%.1f' % (v / 3600) for k, v in seconds.most_common(5)})
    ceiling(rows)


def ceiling(rows):
    """Lead context above a ceiling, from the sampled timeline."""
    for cap in (150000, 250000):
        tokens = dollars = 0.0
        for row in rows:
            if row['role'] != 'lead':
                continue
            points = [c for _, c in row['context_timeline'] if c]
            if not points:
                continue
            excess = sum(max(0, c - cap) for c in points) / len(points)
            price = (PRICES.get(main_model(row)) or (0, 0, 0, 0, 0))[3]
            tokens += excess * row['api_calls']
            dollars += excess * row['api_calls'] * price / 1e6
        print('lead context above %dk, re-read by every call: ~%.0fM tokens,'
              ' est $%.0f (estimate from 40 sampled points per lead)'
              % (cap / 1000, tokens / 1e6, dollars))
    scripts = sum(r['inline_scripts'] for r in rows)
    print('inline python scripts (python3 - <<, python3 -c):', scripts)
    lines = []
    for role in ROLE_ORDER:
        group = [r for r in rows if r['role'] == role]
        counts = collections.Counter()
        for row in group:
            counts.update(row['tool_name_count'])
        calls = sum(r['api_calls'] for r in group)
        lines.append((role, calls, ', '.join(
            '%s %d' % kv for kv in counts.most_common(6))))
    table(('role', 'api calls', 'tool calls by tool'), lines)


def main(argv):
    exclude = set()
    if '--exclude-agent' in argv:
        index = argv.index('--exclude-agent')
        exclude.add(argv[index + 1])
        argv = argv[:index] + argv[index + 2:]
    start = argv[3] if len(argv) > 3 else '2000-01-01'
    end = argv[4] if len(argv) > 4 else '2999-12-31'
    rows = load(argv[1], start, end, exclude)
    coverage(rows)
    per_role(rows)
    time_split(rows)
    tests(rows)
    tokens(rows)
    resumes(rows)
    worked = tasks(rows, argv[2])
    spread(rows)
    lead(rows)
    compare(rows, worked)
    waste(rows)


if __name__ == '__main__':
    main(sys.argv)
