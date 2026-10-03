# Run a plan's gate lines before anyone builds on them

# Abstract

A plan's done gate keeps carrying mechanical lines that cannot answer
their question, and each is found by an executor at its baseline, one
task at a time. Two prose sharpenings have not stopped it.

# Context

The keepclone ledger acted on this twice on 2026-08-22: task-execute's
baseline before the first edit, and task-prepare's "narrow enough that
only this task's change can move it". The baseline now catches most of
these lines, but late and by hand. The shapes that recur:

```yaml
grep_hits_the_explanation: "a 'returns nothing' grep finds the doc
  comment that says why the thing is absent, so the comment is reworded
  to pass the line"   # B029 F066 F069 F072 F106 F107 F111 F115 B037 F071
phrase_split_by_wrapping: "a grep for a sentence finds nothing because
  the sentence breaks across two lines, before the change and after"
                      # D011 T073 B100 B112 B130 T071 F117
pre_existing_hit:     "the line already contradicts its expectation on
  the base tree"      # F140 F128 F097 F077 F139
moving_base:          "a diff against main, or against the commit the
  plan was prepared at, lists other tasks' files once main moves"
                      # F120 B117 B115 B132 T048 B107 B101
new_files_invisible:  "git status --porcelain | grep -v '^??' counts
  nothing for files the task adds"   # F096 F122
```

P003 puts a tool above a third sharpening.

# Goal

A gate line that cannot answer its question is found when the plan is
written, by a command, not by the executor's reading.

# Acceptance Criteria

- `roady task gate <ID>` runs the Definition of done's lines that need
  no toolchain (grep, git diff, git status) and prints each output
  beside the expectation its comment states.
- It warns when a grep for a phrase finds nothing line by line but finds
  it with the file's line breaks joined.
- It warns when a diff names `main` or a fixed commit rather than the
  branch point.
- `task-prepare` runs it before hand-over, and `task-execute` uses its
  output as the baseline.

# Evidence

- keepclone friction ledger, pass 2026-10-03: about 45 origins in all, the main ones listed above.
