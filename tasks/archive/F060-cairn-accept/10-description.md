# Accept a task in one operation: done, archived, amended

# Abstract

Accepting a task is three edits in two places, and forgetting one of them
costs an interactive rebase plus a reset across the other worktrees.

# Context

Today accepting means: set `status: done` by hand, then rebase, then merge
`--ff-only`. The status edit is the one that gets forgotten, and by the
time it is noticed the commit has usually been amended into shape with
`rebase -i HEAD~2`, after which the other worktrees need `git reset --hard
main` — with the attendant care not to lose work.

Two constraints shaped the answer. Status stays in `00-meta.yml`: one
source of truth, and deriving it from commit footers was rejected because
git log is an event store while status is state, and rebases rewrite
events. And a status-only commit must not appear in the history, because it
makes the log unreadable.

Both hold at once because the commit being changed **has not reached
`main` yet**. Amending it is exactly what the maintainer does by hand
today, only deterministic.

# Goal

`cairn task accept <ID>` performs the whole transition and refuses to guess.

# Acceptance Criteria

- The command sets `status: done`, moves the task into `tasks/archive/`,
  stages both, and amends them onto the tip commit of the branch it runs
  on — however many commits that branch carries.
- It refuses, with a line naming each reason that applies, unless all
  three hold: the task's status is `review`; the tip commit is not
  reachable from `main`; the working tree holds nothing else
  uncommitted, an untracked file included. A refusal exits 2.
- It warns, and proceeds, when no commit ahead of `main` carries a
  `Closes <ID>` footer naming this task. The footer is a cross-check,
  never a source.
- It prints the merge command, addressed at the worktree that holds
  `main`, rather than merging. It never pushes.
- `--dry-run` prints the same plan and touches nothing.
- Refusing leaves the repository exactly as it found it: every
  precondition is answered before the first write.

# Evidence

The maintainer's current sequence, and the `rebase -i HEAD~2` recovery it
needs when the status edit is missed, are recorded in
`doc/design-notes/2026-08-17-agent-workflow.md`.
