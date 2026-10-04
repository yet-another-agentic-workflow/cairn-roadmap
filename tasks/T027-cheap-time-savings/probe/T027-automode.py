"""Which auto-mode text each subagent run was given, and its refusals and unread edits."""
import collections, glob, json, os, re, sys
ref = collections.Counter(json.loads(l)['run'] for l in open(sys.argv[1]))
unread = collections.Counter(json.loads(l)['run'] for l in open(sys.argv[2]))
STRONG = 'Do your work through the Bash tool wherever'
SOFT = 'You can do much of your work through the Bash tool'
stat = collections.defaultdict(lambda: [0, 0, 0, '9999', '0000'])
for f in glob.glob(os.path.expanduser('~/.claude/projects/{workspace}-*-*/*/subagents/agent-*.jsonl')):
    text = open(f).read()
    mode = 'strong' if STRONG in text else 'soft' if SOFT in text else 'none'
    day = (re.search(r'"timestamp":"(\d{4}-\d\d-\d\d)', text) or [None, '?'])[1]
    agent = os.path.basename(f)[6:-6]
    s = stat[mode]; s[0] += 1; s[1] += ref.get(agent, 0); s[2] += unread.get(agent, 0)
    s[3] = min(s[3], day); s[4] = max(s[4], day)
for mode, (n, r, u, a, b) in stat.items():
    print('%-6s runs %4d  refusals %4d  unread edits %4d  first %s last %s' % (mode, n, r, u, a, b))
