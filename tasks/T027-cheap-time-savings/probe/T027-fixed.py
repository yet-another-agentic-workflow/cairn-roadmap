"""Calls whose cause a cairn task landed on 2026-10-03/04 already removed.

Usage: T027-fixed.py RUNS.jsonl F086_PROBE_DIR PROJECTS_ROOT PROBE_SCRIPT
Signatures (one per landed fix), counted per role, each with an
estimated time: the run's mean model seconds per call for the round
after it, plus the call's own tool time where the call itself was the
waste (a gate baseline's tests, a grep of tasks.csv).
"""
import collections, json, re, sys, importlib.util, os
sys.dont_write_bytecode = True
def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
probe = load(sys.argv[4], 'probe')
analyse = load(os.path.join(sys.argv[2], 'F086-analyse.py'), 'an')
runs = load(os.path.join(sys.argv[2], 'F086-runs.py'), 'ru')
rows = analyse.load(sys.argv[1], '2000-01-01', '2999-12-31', set())
count = collections.Counter(); seconds = collections.Counter(); roles = collections.defaultdict(collections.Counter)
samples = collections.defaultdict(list)
def hit(key, row, extra=0.0, sample=''):
    count[key] += 1; roles[key][row['role']] += 1
    seconds[key] += row['model_s'] / max(1, row['api_calls']) + extra
    if len(samples[key]) < 3: samples[key].append(sample[:140])
for row in rows:
    path = probe.transcript_path(sys.argv[3], row)
    if not os.path.exists(path): continue
    uses = {}; started = {}; edits = 0
    for event in probe.stream(path):
        if event[0] == 'use':
            uses[event[1]['id']] = (event[1], edits); started[event[1]['id']] = event[2]
            if event[1].get('name') in ('Edit', 'Write'): edits += 1
            continue
        if event[0] != 'result': continue
        block, text, stamp = event[1], event[2], event[3]
        use, edits_before = uses.get(block.get('tool_use_id'), (None, 0))
        if use is None: continue
        command = (use.get('input') or {}).get('command') or ''
        took = probe.elapsed(started.get(use['id']), stamp)
        head = text[:400]
        if re.search(r'hook error: (fvm|flutter|dart)|fvm runs only from', head):
            hit('guard refused fvm/flutter/dart outside its own checkout (T025)', row, sample=head)
        if re.search(r'pkill -f|pgrep -f', command) and re.search(r'Exit code 14[34]|Terminated|Killed', head):
            hit('pkill -f killed its own shell (T025)', row, sample=command)
        if 'tasks.csv' in command and use.get('name') == 'Bash':
            hit('grep/cat of gen/tasks.csv (T025 roadmap search)', row, took, command)
        if re.search(r'\b(roady|cairn)\b', command) and block.get('is_error'):
            if re.search(r'outside every registry', head):
                hit('cairn context: path outside every registry (T025)', row, sample=head)
            elif re.search(r'roady', command) and ('no .cairn' in head or
                    'is a store rather than' in head or
                    ('usage: roady' in head and '--roadmap' in command)):
                hit('roady: store not found or --roadmap misplaced (F078)', row, sample=head)
            elif re.search(r'(cairn|roady)_lib', text) and re.search(
                    r'SyntaxError|requires Python|ModuleNotFoundError', text):
                hit('python too old or yaml missing (T026)', row, sample=head)
        if re.search(r'sed -i[^|;&]*status:[^|;&]*00-meta\.yml|status: (ready|backlog)/status: in-progress', command):
            hit('status set by sed instead of roady task start (F080)', row, sample=command)
        if row['role'] == 'executor' and edits_before == 0 and runs.bash_kind(command) in ('test', 'build', 'lint'):
            hit('executor gate/baseline run before its first edit (F081)', row, took, command)
print('%-62s %6s %7s  %s' % ('cause (fixed by)', 'count', 'est h', 'roles'))
for k, v in count.most_common():
    print('%-62s %6d %7.2f  %s' % (k, v, seconds[k] / 3600, dict(roles[k].most_common(4))))
if '-v' in sys.argv:
    for k, v in samples.items(): print(k, v)
