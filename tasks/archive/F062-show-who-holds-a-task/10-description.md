# Show which worktree holds which task

# Abstract

`roadmap status` run in `main` shows a task as `ready` while an agent has
been building it for an hour.

# Context

Three worktrees work in parallel and the board only learns about it after a
merge. The maintainer dispatches by reading `roadmap status | grep v1`, so
the one thing the board cannot show is the one thing needed to dispatch
safely.

No new state is required. The worktrees share one `.git`, and the branch
convention `<type>/<TaskID>-<slug>` already carries the id. The local
branch list, plus the worktree each branch is checked out in, is the whole
input.

Locking was considered and rejected: with three worktrees driven by one
person, displaying is enough, and a lock is state that eventually goes
stale and blocks.

# Goal

The board says who holds what, derived, with nothing to maintain.

# Acceptance Criteria

- `roadmap status` shows a holder column between the status and the title,
  in the default output and under `--details`:

  ```text
  v0  F062  in-progress  keepclone-agent2:doc/F062-show-who-holds-a-task  Show which worktree holds which task
  v1  F052  ready        -                                               Split the notes list into a pinned section
  ```

- A cell is `<worktree directory name>:<branch>`, with no spaces, no
  truncation and the branch spelled as git spells it, so `grep` finds a
  task by its branch name.
- A task held by a branch that no worktree has checked out shows the
  branch alone.
- A task no branch names shows `-`, so every line keeps the same field
  count and `grep` and `awk` still work on the output.
- Several branches naming one task are all listed, comma-separated, in
  branch-name order — a leftover branch beside a live one is the case
  worth seeing.
- A branch is matched by the task id appearing in its name, bounded by
  non-alphanumeric characters, so `F062` does not match `F0620`.
- Every local branch counts, whatever the task's status: a `done` task
  whose branch was never deleted still shows it.
- The column is derived from the local branches and the worktree each is
  checked out in. Nothing is written, and no file records a claim.
- Outside a git repository, or with git unavailable, the command still
  prints the board with `-` in every holder cell, and says on stderr that
  the column is unavailable — one more consistency warning, so `--quiet`
  suppresses it like the rest.

# Evidence

Requested by the maintainer on 2026-08-17: *"ich sehe in main dann nicht im
roadmap.py status wer grad woran arbeitet, sondern erst wenn ich gemerged
habe."*
