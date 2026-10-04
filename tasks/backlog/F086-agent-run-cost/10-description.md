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

Known facts:

```yaml
already_measured: the harness tells a lead, for every subagent run, its
                  tokens, its tool uses and its duration. A lead sees
                  them and writes them nowhere
examples:         F083 on 2026-10-04 — preparer 189k tokens, 9.5 min;
                  executor 399k tokens, about 40 min with two review
                  rounds; reviewer 178k tokens, about 10 min
not_measured:     where inside a run the time and the tokens went. An
                  agent cannot count its own tokens; it can note what
                  it waited for
```

# Goal

The cost of each agent run on a task is recorded with the task, so the
workflow retro can compare skills and see whether a change helped.

# Acceptance Criteria

- Each agent run on a task leaves its role, tokens, duration and tool
  uses in the task's records, written from the harness's numbers, not
  from the agent's estimate.
- An agent's result says in a line or two what took the most time and
  what it believes took the most tokens.
- One command sums the cost per task and per skill across the store.

# Evidence

- The maintainer, 2026-10-04: "Today I have gut feel on this, but no
  metric."
