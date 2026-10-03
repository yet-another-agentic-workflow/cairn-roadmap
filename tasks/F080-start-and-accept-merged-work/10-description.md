# Move a task into in-progress, and accept work already on main

# Abstract

Two status moves have no command. Setting `in-progress` is a hand edit
that the harness refuses and that the pre-commit hook then rejects, and
a task with review findings has no way back. `roady task accept` refuses
a task whose work reached main first.

# Context

`task-execute` says to set `status: in-progress` in `00-meta.yml` by
hand. In practice:

- Claude Code's permission check refuses the hand edit as a change to a
  shared resource (B075, B076, B093, D017, F135, T024).
- When it goes through, the folder stays in `backlog/` or the working
  set, and the worked repository's pre-commit hook (`roady task check`)
  refuses every code commit until the tier moves, which the skill never
  mentions (D018, F117, T065).
- A task sent back from review has no transition: the store's rules name
  none out of `review` but `done`, and the rework session hand-edits the
  status (F103, F104; task-update F097).
- Nothing on the board marks a task being executed (session 2026-09-22).

`roady task accept <ID> --sha <commit>` refuses with "the tip commit is
already reachable from main" when the work was merged first. The task
then stays at `review` with its work on main, or the store is written by
hand in accept's shape (accept U007, which left U008 at review;
accept U024).

Decided under a lead, open to veto (`30-plan.md`, `## Open to veto`):

- `task start` commits the store, as `ready` and `review` do. F077 then
  makes every store write say what it committed and left; `start`
  leaves nothing.
- `task start` takes `ready`, `review` and `blocked`. From `backlog` it
  refuses and names `roady task ready`: a plan is committed by the
  maintainer's read, and starting a backlog task would commit it unread.
- A transition moves a directory that is out of its tier even when the
  status is already the target, so `start` repairs the hand edit's
  shape (`in-progress` left in `backlog/`).
- Accepting work main already holds needs `--sha` naming a commit of the
  repository it is run in, and applies only where `HEAD` has nothing
  ahead of `main`. It writes the store and nothing else.

# Goal

Every status move `task-execute` and a review make — into
`in-progress`, back out of `review`, and to `done` — is one roady
command.

# Acceptance Criteria

- `roady task start <ID>` sets `in-progress` from `ready`, `review` or
  `blocked`, moves the folder into the tier that status implies, and
  commits that task's directory alone in the store. It refuses
  `backlog`, naming `roady task ready`, and every final status.
- After it, `roady task check` run from the worked repository — what
  that repository's pre-commit hook runs — reports nothing about that
  task.
- `roady task accept <ID> --sha <repo>@<commit>`, where `HEAD` has
  nothing ahead of `main` and `main` already contains the commit,
  records the commit as the work in the store's commit, says it merged
  nothing, and merges, switches and deletes nothing in the worked
  repository. Without `--sha` it still refuses, and the refusal names
  `--sha`.
- `task-execute` names `roady task start` where it now says to edit the
  status by hand.

# Evidence

- keepclone friction ledger, pass 2026-10-03: about 16 origins, listed above.
