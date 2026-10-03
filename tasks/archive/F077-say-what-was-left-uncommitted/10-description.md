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
remembered. What they do, probed against 12a5c7b in a scratch worked
repository with a sibling store (`30-plan.md`, Analysis):

```yaml
task new:      commits the two files it wrote; leaves nothing
task place:    writes the task's 00-meta.yml and one or two milestone
               lists; stages nothing, commits nothing
task organize: stages a rename per task, commits nothing. A later
               transition of that task that does not move it commits
               the new side only: the deletion stays staged, and the
               store's HEAD holds the task in two tiers
task ready, review, accept:
               commit the task's whole directory, both sides of the
               move, untracked records included; leave nothing there
milestone lists: no command ever commits one
```

Standing in the middle of that, an agent cannot tell a deliberate
uncommitted state from a forgotten one, and neither can a maintainer
reading a `git status` in the store.

Both origins are the same shape from opposite ends. `B018` is the
expensive one: it found `accept` staging only `00-meta.yml`, so the
*pre-correction* plan would have been archived and `40-log.md` and
`50-result.md` left out of history; the executor avoided it only by
making a trip to the store first, which no instruction mentions. `F073`
is the mild one, four times over: every task that session created ended
in three states at once — skeleton committed, filled fields modified,
milestone order modified — while the table's create row said
"committed".

The table's create row has since been corrected in the same pass that
judged this. The commands still say nothing — and the corrected row is
itself half wrong: it leaves the milestone order uncommitted "until
`task ready`", and `ready` never commits it.

Decided by the maintainer, 2026-10-03: **`roady task place` commits
what it writes**, as `task new` commits its skeleton — one pathspec
commit of the milestone list or lists and the task's `00-meta.yml`,
`chore(roadmap): place <ID>`. Not open to veto.

Decided (defaults open to veto, at the top of `30-plan.md`):

- **What `review` and `accept` commit**: the whole task directory, both
  sides of the move, untracked files included. The table's "records
  committed" is right. `B018` described the code of the morning of
  2026-08-19: the staging it lacked landed that afternoon (3df04e7),
  after the report was written and before that task's accept ran.
- **The report is always printed**, "left nothing" included, so its
  absence never has to be interpreted.
- **cairn writes nothing to the store.** Its only calls into roady are
  the two read-only questions, and its friction inbox is a different
  store, written by hand. This task is roady's alone.

# Goal

A command that writes the store says what it committed and what it left
uncommitted, so a deliberate gate reads as a gate and a forgotten write
reads as a forgotten write. `roady task place` stops being a write that
nothing commits: it commits what it wrote.

# Acceptance Criteria

- Every command that writes the store reports, in its existing output
  block, which of its writes were committed and which were left.
- Where a write is left deliberately, the report says what will commit
  it — the review gate names `task ready`.
- `roady task accept` carries every record the activity produced, or
  says which it is leaving and why. A superseded plan is never archived
  in place of the corrected one.
- `roady task place` commits the files it wrote — the list it leaves,
  the list it joins, the task's `00-meta.yml` — in one commit limited
  to those paths, and nothing else. A placement that changes no file
  commits nothing and says so.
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

keepclone's pass of 2026-10-03 folded eleven more origins into this
task (`store-edits-after-task-new-left-uncommitted`: B024, B031, B068,
F077, U006, F084 and five dated sessions) with the verdict "F077 on
cairn's board already answers it". Each is a create, update or sparring
session ending with filled fields, milestone orders and moves
uncommitted in the shared store.

Weighed and rejected: making every command commit what it wrote. It
would delete the review gate, which is the one uncommitted state the
workflow wants, and `organize` stays a staging step whose move rides the
task's next transition. `place` is the exception the maintainer chose,
because it is not part of the gate: a create session that places last
ends with only the description left, which `task ready` commits with
the plan; the shared milestone list it commits carries no more of
another agent's edit than the hand commit it replaces did; and
preparation's files still ride `task ready` alone, since `place` commits
the task's `00-meta.yml` only when the milestone changes.
