"""Read each store's git history and write every task status change.

Usage:
    uv run --python 3.11 python F086-task-status.py OUT.jsonl \
        PROJECT=STORE_DIR...

e.g. keepclone={keepclone}/roadmap. One JSON row per
change: project, task id, commit time, the status before and after, and
the commit subject. A change is a `+status:` line in a task's
00-meta.yml that differs from the last status seen for that id; a move
between tiers shows the same status again and is not a change.
It reads git only; it never checks out or writes.
"""
import json
import re
import subprocess
import sys

TASK_PATH = re.compile(r'^\+\+\+ b/tasks/(?:\w+/)?([A-Z]\d{3})-[^/]*/'
                       r'00-meta\.yml$')


def history(store):
    command = ['git', '-C', store, 'log', '--reverse', '--no-renames',
               '--format=C %H %aI %s', '-p', '--unified=0', '--',
               'tasks']
    return subprocess.run(command, capture_output=True, text=True,
                          check=True).stdout.splitlines()


def changes(project, lines):
    last = {}
    commit = None
    task = None
    for line in lines:
        if line.startswith('C '):
            _, sha, when, *subject = line.split(' ')
            commit = (sha[:8], when, ' '.join(subject)[:100])
            task = None
        elif line.startswith('+++ '):
            match = TASK_PATH.match(line)
            task = match.group(1) if match else None
        elif task and line.startswith('+status:'):
            status = line.split(':', 1)[1].strip().strip('"\'')
            if last.get(task) != status:
                yield {'project': project, 'task': task, 'sha': commit[0],
                       'time': commit[1], 'before': last.get(task),
                       'after': status, 'subject': commit[2]}
                last[task] = status


def main(out_path, stores):
    with open(out_path, 'w') as out:
        for pair in stores:
            project, store = pair.split('=', 1)
            count = 0
            for row in changes(project, history(store)):
                out.write(json.dumps(row) + '\n')
                count += 1
            print(project, count, 'status changes', file=sys.stderr)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
