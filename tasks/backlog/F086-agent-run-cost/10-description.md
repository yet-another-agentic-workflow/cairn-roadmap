# Record what each agent run cost, in time and tokens

# Abstract

Nobody knows what a preparer, an executor or a reviewer run costs. The
maintainer has a gut feeling and no number. Without a number, a change
to a skill cannot be shown to have made the work cheaper or dearer.

# Context

The maintainer's idea, 2026-10-04: record how long an agent took and
how many tokens it used, and have it say at the end what took the most
time and what took the most tokens. The two differ: an agent waiting
for a test suite spends time and few tokens.

Known facts, from a probe of keepclone's transcripts on 2026-10-04
(scripts and a summary are in `probe/` beside this file):

```yaml
recoverable:  every subagent run of the last 30 days has its own
              transcript: per-message token usage and timestamps. 595
              runs between 2026-09-20 and 2026-10-04, none missing
retention:    Claude Code deletes transcripts after 30 days
              (cleanupPeriodDays is not set). Runs from 2026-09-20 go
              around 2026-10-20
role_and_task: 87% of runs get a role and 88% a task id from the
              launch's description and prompt, by pattern
harness_number: the `subagent_tokens` a lead sees is the run's final
              context size, not what the run used. What a run used is
              the sum over its messages, most of it cache reads
resumes:      a resumed agent keeps one transcript; in 142 of 152
              resumed runs the next call wrote the whole context back
              into the cache (over 100k tokens)
time_split:   works: the gap between a tool call and its result is
              waiting time per tool. One executor: 68 min active, 51
              of them waiting on tools, 13 on tests
first_numbers: median tokens processed and active time per run —
              preparer 5.4M, 9 min; executor 17.6M, 25 min; reviewer
              5.1M, 13 min; filer 4.6M, 6 min
```

# Goal

The cost of each agent run on a task is recorded with the task, so the
workflow retro can compare skills and see whether a change helped.

# Acceptance Criteria

- Each agent run on a task leaves its role, tokens, duration and tool
  uses in the task's records, computed from the run's transcript, not from
  the agent's estimate and not from the context size the harness
  reports.
- An agent's result says in a line or two what took the most time and
  what it believes took the most tokens.
- One command sums the cost per task and per skill across the store.

# Evidence

- The maintainer, 2026-10-04: "Today I have gut feel on this, but no
  metric."
