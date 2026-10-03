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

# Goal

Every status move the workflow names is one roady command.

# Acceptance Criteria

- `roady task start <ID>` sets `in-progress` from `ready` or from
  `review`, moves the folder to the tier that status implies, and
  touches only that task.
- After it, the pre-commit hook in the worked repository passes.
- `roady task accept <ID> --sha <repo>@<commit>` accepts a commit main
  already contains, records it as the work, and says it merged nothing.
- `task-execute` names `roady task start` where it now says to edit the
  status by hand.

# Evidence

- keepclone friction ledger, pass 2026-10-03: about 16 origins, listed above.
