"""T027's four numbers, from the files T027-probe.py writes.

Usage:
    uv run --python 3.11 python T027-causes.py OUT_DIR [--samples]

Prints, per question: refused calls by shape and role, and what came
next; Edit/Write refused as unread, by what showed the file before;
test reruns with no Edit/Write since, by class, with test time; shell
output re-read by later calls (carried), by command. The classes are
regular expressions over the command text: a first match, not a
judgement. It only reads and prints.
"""
import collections
import json
import os
import random
import re
import sys


def rows_of(out_dir, name):
    with open(os.path.join(out_dir, 'T027-%s.jsonl' % name)) as handle:
        return [json.loads(line) for line in handle]


def refused_shape(command, reason):
    if '<<' in command and re.search(r'(cat|tee)\s*>>?\s*\S+\s*<<', command):
        return 'heredoc writes a file'
    if '<<' in command and re.search(r'python3?\s+-\s*<<|python3?\s*<<',
                                     command):
        return 'heredoc feeds a script'
    if '<<' in command:
        return 'heredoc, other'
    if reason.startswith('runs sed with a value') or \
            re.match(r'\s*\w+=\S+\s*[;&]', command):
        return 'variable holds a path'
    if re.search(r'(^|[;&|]\s*)(for|while)\s', command):
        return 'loop'
    if '$(' in command:
        return 'command substitution'
    if re.search(r'cd \.\.|cd [^/~\s]', command) and \
            re.search(r'\bgit\b', command):
        return 'relative cd, then git'
    if re.search(r'git\s+-C', command):
        return 'git -C'
    if re.search(r'\bgit\b', command):
        return 'git in a pipe or compound command'
    return 'other'


def reaction(row):
    following = row.get('next') or []
    if not following:
        return 'run ended'
    first = following[0]
    if first['tool'] != 'Bash':
        return first['tool']
    if first['refused']:
        return 'Bash, refused again'
    return 'Bash, rewritten'


def refused(out_dir):
    rows = rows_of(out_dir, 'refused')
    print('## 1. refused in a worktree: %d' % len(rows))
    print('by role:', dict(collections.Counter(r['role'] for r in rows)))
    shapes = collections.Counter()
    roles = collections.defaultdict(collections.Counter)
    for row in rows:
        shape = refused_shape(row['command'], row['reason'])
        shapes[shape] += 1
        roles[shape][row['role']] += 1
    for shape, count in shapes.most_common():
        print('  %4d %-36s %s' % (count, shape, dict(roles[shape])))
    print('next call:', dict(collections.Counter(map(reaction, rows))))


def unread_source(row):
    last = row['last']
    if not last:
        return 'never named before in the run'
    tool, command = last[1]['tool'], last[1]['command']
    if tool in ('Edit', 'Write', 'Read'):
        return 'the run had opened or written it itself'
    if tool != 'Bash':
        return tool
    if re.search(r'\bsed -n\b|\b(cat|head|tail|nl)\s', command):
        return 'shown by cat/sed -n/head/tail'
    if re.search(r'\b(grep|rg)\b', command):
        return 'shown by grep'
    return 'other shell command'


def unread(out_dir):
    rows = rows_of(out_dir, 'unread')
    print('\n## 2. Edit/Write before Read: %d' % len(rows))
    print('by role:', dict(collections.Counter(r['role'] for r in rows)))
    print('in a store (roadmap/):',
          sum('/roadmap/' in r['file'] for r in rows))
    sources = collections.Counter(map(unread_source, rows))
    for source, count in sources.most_common():
        print('  %4d %s' % (count, source))


EDIT = re.compile(
    r'sed -i|perl -pi|python3? (-\s*<<|-c|\S+\.py)|cat >|tee |'
    r'git (checkout|restore|stash|apply|reset|switch|rebase|merge|'
    r'cherry-pick)|\bpatch\b|\bcp\b|\bmv\b|\brm\b|dart format|cargo fmt|'
    r'build_runner|flutter_rust_bridge|\btouch\b|uv run[^|;&]*\.py|mutat')
RUNNER = re.compile(r'flutter test|dart test|cargo (test|nextest)|unittest|'
                    r'pytest')


def before_runner(command):
    match = RUNNER.search(command)
    return command[:match.start()] if match else command


def rerun_class(row):
    tail = ' '.join(row['previous_tail'])
    between = ' ;; '.join(b['command'] for b in row['between']
                          if b['tool'] == 'Bash')
    prefix = before_runner(row['command'])
    if 'isolated in the worktree' in tail:
        return 'first call was refused (never ran)'
    if row['previous_background'] or 'running in background' in tail:
        return 'first ran in the background'
    if EDIT.search(prefix) and \
            prefix.strip() != before_runner(row['previous']).strip():
        return 'edit inside the command'
    if EDIT.search(between):
        return 'edit through the shell between'
    if re.search(r'\|\s*(tail|head|grep|sed|awk)\b', row['previous']) and \
            row['previous'] != row['command']:
        return 'first output filtered, run again to see more'
    if row['previous'] != row['command']:
        return 'other option or directory changed'
    return 'same command'


def reruns(out_dir, samples):
    rows = rows_of(out_dir, 'rerun')
    print('\n## 3. test reruns with no Edit/Write since: %d, %.1f h'
          % (len(rows), sum(r['seconds'] for r in rows) / 3600))
    counts, seconds = collections.Counter(), collections.Counter()
    roles = collections.defaultdict(collections.Counter)
    for row in rows:
        kind = rerun_class(row)
        counts[kind] += 1
        seconds[kind] += row['seconds']
        roles[kind][row['role']] += 1
    for kind, count in counts.most_common():
        print('  %4d %5.2f h %-46s %s' % (count, seconds[kind] / 3600, kind,
                                          dict(roles[kind].most_common(4))))
    if samples:
        random.seed(7)
        for row in random.sample(rows, 30):
            print('  -', row['role'], rerun_class(row), '|',
                  row['previous'][:100].replace('\n', ' '), '=>',
                  row['command'][:100].replace('\n', ' '))


def strip(command):
    return re.sub(r'^((cd \S+|export \w+=\S+|\w+=\S+)\s*(&&|;)?\s*)+', '',
                  command.strip())


CATEGORIES = [
    ('test suite', r'flutter test|dart test|cargo (test|nextest)|unittest|'
                   r'pytest'),
    ('build, lint, format', r'cargo (build|clippy|check|fmt)|flutter '
                            r'(analyze|build)|dart (analyze|format)|gradlew'),
    ('git diff/show', r'^git (diff|show)|[;&|]\s*git (diff|show)'),
    ('git, other', r'^git\b'),
    ('roady/cairn', r'^(roady|cairn)\b|bin/(roady|cairn)\b'),
    ('cat/sed -n/head of files', r'^(cat|head|tail|nl|less)\b|^sed -n|^awk'),
    ('grep', r'^(grep|rg|ugrep)\b'),
    ('find/ls/wc', r'^(find|ls|tree|wc|du)\b'),
    ('python script', r'^(python3?|uv run)\b'),
]


def category(command):
    text = strip(command)
    for name, pattern in CATEGORIES:
        if re.search(pattern, text):
            return name
    return 'other'


def output(out_dir):
    rows = rows_of(out_dir, 'output')
    total = sum(r['carried'] for r in rows) or 1
    print('\n## 4. shell output re-read by later calls: %d results, %.0fM '
          'carried characters' % (len(rows), total / 1e6))
    carried = collections.Counter()
    by_role = collections.defaultdict(collections.Counter)
    for row in rows:
        kind = category(row['command'])
        carried[kind] += row['carried']
        by_role[row['role']][kind] += row['carried']
    for kind, value in carried.most_common():
        print('  %5.1f%% %s' % (100 * value / total, kind))
    for role in ('executor', 'reviewer', 'preparer', 'filer', 'lead'):
        own = sum(by_role[role].values()) or 1
        print('  %-9s %s' % (role, ', '.join(
            '%s %.0f%%' % (k, 100 * v / own)
            for k, v in by_role[role].most_common(4))))


def main(argv):
    out_dir = argv[1]
    refused(out_dir)
    unread(out_dir)
    reruns(out_dir, '--samples' in argv)
    output(out_dir)


if __name__ == '__main__':
    main(sys.argv)
