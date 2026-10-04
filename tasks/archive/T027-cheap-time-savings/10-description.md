# Stop agents losing time on refused calls, repeated tests and long output

# Abstract

A baseline of 853 agent runs shows hours lost to four habits that can
be changed without lowering the quality of the work. This task takes
the four with low risk. The savings that trade time against quality
are left out; they need the maintainer's decision first.

# Context

The baseline is `tasks/backlog/F086-agent-run-cost/probe/analysis-2026-10-05.md`
in this store, with its scripts and tables. The maintainer's main
concern is the time a task takes, then tokens. They pay a fixed
subscription, so dollar figures only measure usage.

In scope, with the measured size (30 days, mostly keepclone):

```yaml
refused_calls:     769 tool calls refused in agents' worktrees
                   ("command too complex to verify"); the step after
                   each is lost
edit_before_read:  492 Edit or Write calls on a file the agent had seen
                   with cat or sed but not with Read. With the refused
                   calls about 3 h of model time (estimate)
tests_rerun:       the same test command run again with no edit since:
                   about 5 h, an upper bound (shell edits are not seen,
                   some reruns check a flaky test)
long_output:       shell output is 23% of all tokens agents re-read
                   (estimate); every later step reads it again
```

Out of scope, because each trades time against quality or is the
maintainer's to decide: whether a reviewer re-runs the tests the
executor ran (7.4 h); how large a step an executor takes (about 20 h,
partly unavoidable); what is cut from the fixed start of a run; a limit
on a lead's context; fewer review rounds.

Where a rule lives matters: every line in a skill is loaded by every
run of that role, and the fixed start is itself one of the costs
measured.

# Goal

An agent following the skills meets fewer refused calls, does not
re-run a test with nothing changed, and keeps long output out of its
context, and the next baseline shows it.

# Acceptance Criteria

- For each of the four, the cause is found in the transcripts' data
  (which commands are refused and why; which output is long), not
  assumed.
- Each is answered where it works at the lowest cost in context: a
  tool or guard change where one is possible, a line in the skill of
  the role that needs it otherwise.
- The task's result names, for each of the four, the number the next
  baseline is expected to move, and how to read it from the analysis
  script.
- The skills do not grow by more than they must; the result gives the
  line counts before and after.

# Evidence

- `F086-agent-run-cost/probe/analysis-2026-10-05.md`, sections 1, 2
  and 8; one row per run in the data file beside it (kept out of git;
  a copy is in `{cairn}/metrics`).
- This task's `probe/` scripts: the causes behind the four, and the
  numbers the next baseline reads (`30-plan.md`, "How to measure").
