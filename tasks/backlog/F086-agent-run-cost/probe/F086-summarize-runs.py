"""Classify the runs F086-extract-runs.py wrote and total them by role.

Usage: uv run --python 3.11 python F086-summarize-runs.py RUNS.jsonl \
           [FROM-DATE] [TO-DATE]

Role and task id come from the launch's description first, then the
first 400 characters of its prompt, then the skills the run loaded.
A nested run (spawnDepth > 1) takes its parent's task id when it names
none itself. Tokens are the sum over the run's API messages of input,
cache creation, cache read and output tokens. Duration is the active
time from the run's own transcript: first to last record, less the idle
gaps before each message sent to it after it stopped.
"""
import collections
import json
import re
import statistics
import sys
from datetime import datetime

# (role, pattern on the description, pattern on the prompt's opening,
#  skill the run loaded). The description is the lead's own label and is
# read first; the prompt only by its opening sentence, because later
# sentences name the other roles ("the reviewer will ...").
ROLES = [
    ('preparer', r'\bprepar', r'\bprepar', 'task-prepare'),
    ('executor', r'\bexecut', r'\bexecut', 'task-execute'),
    ('reviewer', r'\breview', r'\breview(er)?\b', None),
    ('filer', r'^file\b|\bfiler?\b|\bfiling\b',
     r'\bfiler\b|^file \w+ (small )?(roadmap )?tasks?\b', 'task-create'),
    ('updater', r'task-update|^update\b', r'task-update', 'task-update'),
]
TASK_ID = re.compile(r'\b([A-Z]\d{3})\b')


def opening(prompt):
    """The prompt's first sentence, lowercased."""
    return re.split(r'(?<=[.:])\s', prompt.strip(), 1)[0][:200].lower()


def role_of(row):
    launch = row.get('launch') or {}
    description = (launch.get('description') or
                   row['meta'].get('description') or '').lower()
    first = opening(launch.get('prompt') or '')
    skills = ' '.join(s or '' for s in row.get('skills', []))
    for name, on_description, _, _ in ROLES:
        if re.search(on_description, description):
            return name, 'description'
    for name, _, on_prompt, _ in ROLES:
        if re.search(on_prompt, first):
            return name, 'prompt'
    for name, _, _, skill in ROLES:
        if skill and skill in skills:
            return name, 'skill'
    return 'other', 'none'


def task_of(row):
    launch = row.get('launch') or {}
    for text in (launch.get('description') or '',
                 (launch.get('prompt') or '')[:400]):
        match = TASK_ID.search(text)
        if match:
            return match.group(1)
    return None


def total_tokens(row):
    return sum(row['tokens'].values())


def load(path, start, end):
    rows = [json.loads(line) for line in open(path)]
    by_id = {row['agent_id']: row for row in rows}
    chosen = [r for r in rows
              if r['first'] and start <= r['first'][:10] <= end]
    for row in chosen:
        row['role'], row['role_source'] = role_of(row)
        row['task'] = task_of(row)
        parent = by_id.get(row['meta'].get('parentAgentId'))
        if row['task'] is None and parent is not None:
            row['task'] = task_of(parent)
    return chosen


def segment_duration_ms(notifications):
    """Notifications are cumulative inside a segment and reset at a
    resume: sum the last value of each segment."""
    total, previous = 0, None
    for entry in notifications:
        if previous is not None and entry['tool_uses'] < previous['tool_uses']:
            total += previous['duration_ms']
        previous = entry
    return total + (previous['duration_ms'] if previous else 0)


def report(rows):
    print('runs', len(rows))
    print('role source', collections.Counter(r['role_source'] for r in rows))
    print('with task id', sum(1 for r in rows if r['task']))
    print('nested (depth>1)',
          sum(1 for r in rows if (r['meta'].get('spawnDepth') or 1) > 1))
    print('resumed', sum(1 for r in rows if r['resumes_received']))
    by_role = collections.defaultdict(list)
    for row in rows:
        by_role[row['role']].append(row)
    header = ('role', 'runs', 'task id', 'tok med M', 'tok total M',
              'ctx med k', 'min med', 'h total')
    print('%-9s %5s %7s %9s %11s %9s %7s %7s' % header)
    for role in ('preparer', 'executor', 'reviewer', 'filer', 'updater',
                 'other'):
        group = by_role.get(role, [])
        if not group:
            continue
        tokens = [total_tokens(r) for r in group]
        minutes = [r['active_seconds'] / 60 for r in group]
        context = [r['last_context'] for r in group]
        print('%-9s %5d %7d %9.1f %11.0f %9.0f %7.1f %7.1f' % (
            role, len(group), sum(1 for r in group if r['task']),
            statistics.median(tokens) / 1e6, sum(tokens) / 1e6,
            statistics.median(context) / 1e3, statistics.median(minutes),
            sum(minutes) / 60))
    fields = collections.Counter()
    for row in rows:
        fields.update(row['tokens'])
    print('token mix', {k: round(v / 1e6) for k, v in fields.items()})


def check_duration(rows):
    """How far the transcript's active time is from the notifications."""
    gaps = []
    for row in rows:
        if row['notifications']:
            ms = segment_duration_ms(row['notifications'])
            gaps.append(row['active_seconds'] - ms / 1000)
    within = sum(1 for g in gaps if abs(g) <= 60)
    print('duration check: %d of %d runs within 60 s of notifications'
          % (within, len(gaps)))


if __name__ == '__main__':
    start = sys.argv[2] if len(sys.argv) > 2 else '2026-09-20'
    end = sys.argv[3] if len(sys.argv) > 3 else '2026-10-04'
    chosen = load(sys.argv[1], start, end)
    report(chosen)
    check_duration(chosen)
    for row in chosen:
        if row['role'] == 'other':
            print('  other:', (row['launch'] or {}).get('description'))
