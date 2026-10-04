"""Recover subagent runs from Claude Code transcripts, one row per run.

Usage: uv run --python 3.11 python F086-extract-runs.py OUT.jsonl DIR...

Each DIR is a ~/.claude/projects/<project>/ directory. The script reads
every lead transcript (<session>.jsonl) and every subagent transcript
(<session>/subagents/agent-<id>.jsonl), line by line, and writes one
JSON row per subagent with:

- launch: description, subagent_type, prompt head, launch time, from
  the Agent tool call (matched by the toolUseId in agent-<id>.meta.json)
- notifications: every <task-notification> for the agent id, with its
  <usage> block (subagent_tokens, tool_uses, duration_ms)
- resumes: SendMessage calls addressed to the agent id
- transcript: per-API-message usage (deduplicated by message id),
  first and last timestamp, tool calls, per-tool waiting time, the
  cache_creation growth that followed each tool result, and the
  number of non-tool-result user turns (resumed conversations)

It only reads. It never prints file contents beyond short heads.
"""
import collections
import glob
import json
import os
import re
import sys
from datetime import datetime

NOTIFY = re.compile(
    r'<task-id>([^<]+)</task-id>.*?<status>([^<]*)</status>.*?'
    r'<usage><subagent_tokens>(\d+)</subagent_tokens>'
    r'<tool_uses>(\d+)</tool_uses><duration_ms>(\d+)</duration_ms>',
    re.S)


BAD_LINES = collections.Counter()


def records(path):
    """Yield (line, record); skip and count lines that are not JSON."""
    with open(path) as handle:
        for line in handle:
            try:
                yield line, json.loads(line)
            except json.JSONDecodeError:
                BAD_LINES[path] += 1


def parse_time(text):
    return datetime.fromisoformat(text.replace('Z', '+00:00'))


def content_of(record):
    message = record.get('message')
    if isinstance(message, dict):
        return message.get('content')
    return None


def text_of(record):
    content = content_of(record)
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for block in content:
            if block.get('type') == 'text':
                parts.append(block.get('text', ''))
            elif block.get('type') == 'tool_result':
                inner = block.get('content')
                if isinstance(inner, str):
                    parts.append(inner)
        return '\n'.join(parts)
    return ''


def scan_launches(path, launches, messages_sent, notifications):
    """Collect Agent calls, SendMessage calls and notifications."""
    for line, record in records(path):
            if ('"Agent"' not in line and '"Task"' not in line
                    and 'SendMessage' not in line
                    and '<task-id>' not in line):
                continue
            stamp = record.get('timestamp')
            content = content_of(record)
            if isinstance(content, list):
                for block in content:
                    if block.get('type') != 'tool_use':
                        continue
                    name = block.get('name')
                    data = block.get('input') or {}
                    if name in ('Agent', 'Task'):
                        launches[block['id']] = {
                            'time': stamp,
                            'description': data.get('description'),
                            'subagent_type': data.get('subagent_type'),
                            'model': data.get('model'),
                            'prompt': (data.get('prompt') or '')[:4000],
                            'launched_from': os.path.basename(path)}
                    elif name == 'SendMessage':
                        messages_sent.append({
                            'to': data.get('to') or data.get('recipient'),
                            'time': stamp})
            if '<subagent_tokens>' in line:
                record_notifications(record, notifications)


def notification_text(record):
    """The notification text, wherever this record type carries it."""
    kind = record.get('type')
    if kind == 'queue-operation' and record.get('operation') == 'enqueue':
        return record.get('content') or ''
    attachment = record.get('attachment')
    if isinstance(attachment, dict) and \
            attachment.get('type') == 'queued_command':
        return str(attachment.get('prompt') or '')
    if kind == 'user':
        return text_of(record)
    return ''


def record_notifications(record, notifications):
    """Add each notification once; the same one is logged up to 4 times."""
    for match in NOTIFY.finditer(notification_text(record)):
        task_id, status, tokens, uses, millis = match.groups()
        entry = {'status': status, 'subagent_tokens': int(tokens),
                 'tool_uses': int(uses), 'duration_ms': int(millis)}
        known = [{k: v for k, v in e.items() if k != 'time'}
                 for e in notifications[task_id]]
        if entry not in known:
            entry['time'] = record.get('timestamp')
            notifications[task_id].append(entry)


def bash_kind(command):
    command = command or ''
    if re.search(r'flutter test|dart test|pytest|unittest|gradlew? .*test|'
                 r'npm (run )?test|cargo test|go test|mvn .*test', command):
        return 'Bash:test'
    if re.search(r'flutter (build|run)|gradlew? .*(assemble|build)|'
                 r'npm run build|mvn .*(package|install)', command):
        return 'Bash:build'
    if re.search(r'flutter analyze|dart analyze|dart format|lint', command):
        return 'Bash:analyze'
    if re.search(r'\bgit\b', command):
        return 'Bash:git'
    return 'Bash:other'


def summarize_subagent(path):
    """Read one subagent transcript: usage, times, tool waits, growth."""
    usage = {}
    pending = {}
    waits = collections.defaultdict(float)
    counts = collections.Counter()
    longest = []
    growth = []
    since_last = []
    first = last = None
    user_turns = 0
    models = collections.Counter()
    skills = []
    resumes = []
    idle_seconds = 0.0
    for line, record in records(path):
            stamp = record.get('timestamp')
            moment = parse_time(stamp) if stamp else last
            if is_resume(record) and last:
                resumes.append(stamp)
                idle_seconds += (moment - last).total_seconds()
            if stamp:
                first = first or moment
                last = moment
            kind = record.get('type')
            content = content_of(record)
            if kind == 'assistant':
                message = record['message']
                key = message.get('id') or record.get('requestId')
                numbers = message.get('usage') or {}
                if key not in usage:
                    models[message.get('model')] += 1
                    fresh = (numbers.get('input_tokens', 0)
                             + numbers.get('cache_creation_input_tokens', 0))
                    growth.append((fresh, list(since_last)))
                    since_last = []
                usage[key] = numbers
                for block in content or []:
                    if block.get('type') == 'tool_use':
                        name = block.get('name')
                        if name == 'Bash':
                            name = bash_kind(
                                (block.get('input') or {}).get('command'))
                        pending[block['id']] = (name, moment, block)
                        counts[name] += 1
                        if name == 'Skill':
                            skills.append(
                                (block.get('input') or {}).get('skill'))
            elif kind == 'user':
                results = [b for b in content or []
                           if isinstance(content, list)
                           and b.get('type') == 'tool_result']
                for block in results:
                    entry = pending.pop(block.get('tool_use_id'), None)
                    if entry:
                        name, start, call = entry
                        seconds = (moment - start).total_seconds()
                        waits[name] += seconds
                        longest.append((seconds, name, short_input(call)))
                        since_last.append((name, short_input(call)))
                if not results and not record.get('isMeta'):
                    user_turns += 1
    totals = collections.Counter()
    for numbers in usage.values():
        for field in ('input_tokens', 'output_tokens',
                      'cache_read_input_tokens',
                      'cache_creation_input_tokens'):
            totals[field] += numbers.get(field, 0) or 0
    longest.sort(reverse=True)
    growth.sort(key=lambda item: -item[0])
    return {
        'first': first.isoformat() if first else None,
        'last': last.isoformat() if last else None,
        'api_messages': len(usage),
        'tokens': dict(totals),
        'last_context': last_context(usage),
        'models': dict(models),
        'tool_counts': dict(counts),
        'tool_wait_seconds': {k: round(v, 1) for k, v in waits.items()},
        'longest_waits': [(round(s, 1), n, i) for s, n, i in longest[:5]],
        'largest_growth': growth[:5],
        'user_turns': user_turns,
        'skills': skills,
        'resumes_received': resumes,
        'active_seconds': round(
            (last - first).total_seconds() - idle_seconds, 1)
        if first else 0}


RESUME_OPENINGS = ('The coordinator sent a message while you were',
                   'Another Claude session sent a message while')


def is_resume(record):
    """A message sent to a running or stopped agent (SendMessage)."""
    if record.get('type') != 'user':
        return False
    content = content_of(record)
    return isinstance(content, str) and \
        content.startswith(RESUME_OPENINGS)


def last_context(usage):
    if not usage:
        return 0
    numbers = list(usage.values())[-1]
    return sum(numbers.get(field, 0) or 0 for field in (
        'input_tokens', 'output_tokens', 'cache_read_input_tokens',
        'cache_creation_input_tokens'))


def short_input(call):
    data = call.get('input') or {}
    for field in ('command', 'file_path', 'pattern', 'description', 'url'):
        if field in data:
            return str(data[field])[:120]
    return str(data)[:120]


def main(out_path, directories):
    launches, messages_sent = {}, []
    notifications = collections.defaultdict(list)
    sub_paths = []
    for directory in directories:
        leads = glob.glob(os.path.join(directory, '*.jsonl'))
        subs = glob.glob(os.path.join(directory, '*', 'subagents',
                                      'agent-*.jsonl'))
        for path in leads + subs:
            scan_launches(path, launches, messages_sent, notifications)
        sub_paths += subs
    resumes = collections.Counter(m['to'] for m in messages_sent)
    with open(out_path, 'w') as out:
        for path in sub_paths:
            agent_id = os.path.basename(path)[len('agent-'):-len('.jsonl')]
            meta_path = path[:-len('.jsonl')] + '.meta.json'
            meta = {}
            if os.path.exists(meta_path):
                meta = json.load(open(meta_path))
            row = {'agent_id': agent_id, 'path': path, 'meta': meta,
                   'launch': launches.get(meta.get('toolUseId')),
                   'notifications': notifications.get(agent_id, []),
                   'resumes_sent': resumes.get(agent_id, 0)}
            row.update(summarize_subagent(path))
            out.write(json.dumps(row) + '\n')
    print('subagent transcripts', len(sub_paths), 'launch calls',
          len(launches), 'notified ids', len(notifications))
    print('unparseable lines', sum(BAD_LINES.values()), 'in',
          len(BAD_LINES), 'files')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
