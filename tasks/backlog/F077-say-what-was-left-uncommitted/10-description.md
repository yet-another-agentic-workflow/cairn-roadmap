# Say what each store write committed, and what it left

# Abstract

Each command commits a different subset of what it wrote, and none of
them says which.

# Context

`WORKFLOW.md` carries the contract in its "What it leaves" column, and
one of its states is deliberate: preparation is left **uncommitted**
because the maintainer's read is what commits it, through
`roady task ready`. That gate is not the problem and must survive.

The problem is that the contract lives only in that table. The commands
themselves say nothing, so the subset each one commits has to be
remembered:

```yaml
task new:    commits the skeleton it wrote
task place:  writes two files, commits neither
task ready:  commits the plan and the description
task review: "records committed", per the table
task accept: commits the store — and stages only 00-meta.yml
```

Standing in the middle of that, an agent cannot tell a deliberate
uncommitted state from a forgotten one, and neither can a maintainer
reading a `git status` in the store.

Both origins are the same shape from opposite ends. `B018` is the
expensive one: `accept` would have archived the *pre-correction* plan
and left `40-log.md` and `50-result.md` out of history entirely, because
they were untracked; the executor avoided it only by making a trip to
the store first, which no instruction mentions. `F073` is the mild one,
four times over: every task that session created ended in three states
at once — skeleton committed, filled fields modified, milestone order
modified — while the table's create row said "committed".

The table's create row has since been corrected in the same pass that
judged this. The commands still say nothing.

# Goal

A command that writes the store says what it committed and what it left
uncommitted, so a deliberate gate reads as a gate and a forgotten write
reads as a forgotten write.

# Acceptance Criteria

- Every command that writes the store reports, in its existing output
  block, which of its writes were committed and which were left.
- Where a write is left deliberately, the report says what will commit
  it — the review gate names `task ready`.
- `roady task accept` carries every record the activity produced, or
  says which it is leaving and why. A superseded plan is never archived
  in place of the corrected one.
- `WORKFLOW.md`'s "What it leaves" column and the commands agree. It
  stays the contract; the commands stop being the only place it is not
  written.

# Evidence

Two friction reports, two distinct origins, one of them the pass that
judged it:

```yaml
B018 (task-execute):  "roady task accept writes the store's commit but
                       stages only 00-meta.yml, so the records execution
                       produced do not ride it ... accepting without a
                       trip to the store first would have archived the
                       pre-correction plan and left the log and the
                       result out of history entirely"
F073 (task-create):   "roady task new commits the skeleton it writes;
                       roady task place writes two files and commits
                       neither ... the same happened for all four tasks
                       this session created"
```

`B018` was dismissed at one origin by the pass of 2026-08-21, with
`revisit_if: a second origin`. `F073` is that second origin.

Weighed and rejected: making every command commit what it wrote. It
would delete the review gate, which is the one uncommitted state the
workflow wants.

# Open Questions

- What do `review` and `accept` commit today, exactly? The table says
  review leaves "records committed", and B018 found the log and the
  result untracked at accept time. One of the two is wrong and the code
  is the only place the answer is.
- Is the line always printed, or only when something was left? Always is
  simpler to trust; only-when-left is quieter and makes the deliberate
  gate louder than the routine case.
- Does `cairn` write anything to the store? If it does, the same rule
  applies to it and the task is not roady's alone.
