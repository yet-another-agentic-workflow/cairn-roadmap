"""Show where one run's time and tokens went.

Usage: uv run --python 3.11 python F086-one-run.py RUNS.jsonl AGENT_ID
Waiting time per tool is tool_use -> tool_result; parallel calls overlap,
so the sum can exceed wall time. Growth is input + cache creation tokens
of the API message that followed a batch of tool results.
"""
import json, sys
for line in open(sys.argv[1]):
    row = json.loads(line)
    if row['agent_id'] != sys.argv[2]:
        continue
    print(row['launch']['description'], '| depth', row['meta'].get('spawnDepth'))
    print('active min', round(row['active_seconds'] / 60, 1),
          '| resumes', len(row['resumes_received']),
          '| api messages', row['api_messages'])
    print('tokens', row['tokens'], '| final context', row['last_context'])
    print('notifications', [(n['subagent_tokens'], n['tool_uses'],
                             n['duration_ms']) for n in row['notifications']])
    waits = sorted(row['tool_wait_seconds'].items(), key=lambda x: -x[1])
    print('wait min by tool', [(k, round(v / 60, 1), row['tool_counts'].get(k))
                               for k, v in waits])
    print('tool wait total min', round(sum(row['tool_wait_seconds'].values()) / 60, 1))
    for item in row['longest_waits']:
        print('  long', item)
    for fresh, sources in row['largest_growth']:
        print('  growth', fresh, sources[:3])
