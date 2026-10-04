# Let the executor show a task is done, and a reviewer judge it

# Abstract

A plan ends in a done gate: shell lines the preparer writes before the
change, each with the result it should give afterwards. The preparer
cannot run them on the finished tree, so the lines keep failing to
answer their question, and executors either stop or bend the code to
pass them. This task replaces the prediction with evidence the executor
gives after the change, judged by a reviewer.

# Context

This task first asked for a command, `roady task gate`, that runs the
gate lines when the plan is written. The design round of 2026-10-04
dropped that: work landing between preparation and execution still
moves the tree, and the executor would lose the baseline it takes just
before its own edits. The frame is in `cairn: doc/design-notes/2026-10-04-agency-and-evidence.md`, sections "Three scopes,
three owners" and "The evidence contract".

```yaml
preparer:  writes the plan, and its assumptions as assumptions ("I
           expect NoteService only in these three files")
executor:  checks the assumptions at its start, against its own tree; a
           broken one is a log line and the work goes on. After the
           change it gives evidence for the acceptance criteria: any
           commands, tests or readings, with what each showed
reviewer:  judges whether the evidence shows the intent, runs its own
           checks, or asks the executor for more. Three exits: accept,
           back to the executor, or a signal reported to the lead
           (F085, F083)
criteria:  the only contract of a task; they say what is different
           afterwards, never how it is proven
product:   its suites stay mechanical; which ones run follows from what
           the diff touched
lasting:   a line that states a rule for good belongs in an ADR and
           arch check or a guard, never in a task
```

The shapes that recurred under the old gate (about 45 origins in
keepclone's friction ledger, pass 2026-10-03): a grep that finds the
comment explaining the absence; a phrase split by line wrapping; a line
already true on the base tree; a diff against a base that moves; new
files hidden from `git status`.

cairn has no skill for reviewing a task; leads brief reviewers from a
memory file.

# Goal

Nobody writes a proof for a change they cannot see. The executor shows
the task is done with what it knows after the change, and a reviewer
who did not write the change judges that.

# Acceptance Criteria

- `task-prepare` and the plan template ask for assumptions and for the
  product checks the paths imply, and no longer for predicted gate
  lines with expected output.
- `task-execute` checks the assumptions before the first edit, logs a
  broken one without escalating, and ends in evidence per acceptance
  criterion in the result.
- A skill `task-review` ships with roady: fresh context, the evidence
  judged against the criteria, its own checks, and the three exits.
- The store's rule files say the same, mirrored into both stores.
- The five shapes above are named in the skill text as what the old
  gate produced, so a preparer does not write them back in.

# Evidence

- keepclone friction ledger, pass 2026-10-03: about 45 origins.
- `cairn: doc/design-notes/2026-10-04-agency-and-evidence/`: first
  reviews found defects in 10 of 13, 9 of 13, 14 of 14 and 9 of 9
  tasks; the serious ones came from the reviewers' own probes, not
  from gate lines.
