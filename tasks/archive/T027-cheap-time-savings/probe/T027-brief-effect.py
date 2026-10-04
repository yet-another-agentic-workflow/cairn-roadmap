"""Refusals per run, for subagents whose brief carried the shell rules and those whose did not."""
import json, re, glob, os, collections, sys, importlib.util
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('an', os.path.join(sys.argv[2], 'F086-analyse.py')); an = importlib.util.module_from_spec(spec); spec.loader.exec_module(an)
rows = {r['agent_id']: r for r in an.load(sys.argv[1], '2000-01-01', '2999-12-31', set()) if r['agent_id']}
ref = collections.Counter(json.loads(l)['run'] for l in open(sys.argv[3]))
NOTE = re.compile(r'heredoc|too complex|shell-variable')
stat = collections.defaultdict(lambda: [0, 0, 0])
for f in glob.glob(os.path.expanduser(sys.argv[4])):
    agent = os.path.basename(f)[6:-6]
    row = rows.get(agent)
    if not row or row['role'] not in ('executor', 'reviewer', 'preparer'): continue
    brief = ''
    with open(f) as h:
        for line in h:
            rec = json.loads(line)
            if rec.get('type') == 'user':
                c = (rec.get('message') or {}).get('content')
                brief = c if isinstance(c, str) else ' '.join(b.get('text', '') for b in c if isinstance(b, dict))
                break
    key = (row['role'], 'brief has shell rules' if NOTE.search(brief) else 'no rules in brief')
    s = stat[key]; s[0] += 1; s[1] += ref.get(agent, 0); s[2] += 1 if ref.get(agent) else 0
for k in sorted(stat):
    n, refusals, with_any = stat[k]
    print('%-9s %-24s runs %4d  refusals %4d  per run %.2f  runs with any %3.0f%%' % (k[0], k[1], n, refusals, refusals / n, 100 * with_any / n))
