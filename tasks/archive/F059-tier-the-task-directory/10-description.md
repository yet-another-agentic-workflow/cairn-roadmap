# Tier the task directory and archive what is finished

# Abstract

`tasks/` holds 129 directories; 67 are done or deprecated and will never
be worked again.

# Context

The count is noise in two directions. In an editor the working set —
three tasks — is buried among the finished ones. For an agent, listing
the directory is 129 entries of context bought for nothing.

`files.exclude` in VS Code was considered and rejected: it hides from the
Explorer, Quick Open *and* search, which is invisibility where tidiness
was asked for, and it helps only the human.

The loader already uses `rglob`, so nesting needs no code change. What
needs care is referential integrity. `T021` made the id the way to name a
task and built the guard for it, but stopped at the task directory: 28
paths into `tasks/` are still spelled out, and every one of them breaks
when its target moves.

Those 28 split by who wrote them. Ten sit in living text, mostly a
backlog task's Evidence section, and become ids. One is the rule's own
counter-example, which stays a path because that is what it demonstrates.
Seventeen sit inside finished tasks, seven of them recorded tool output
(`T021`'s plan prints what `task path` answered that day). Rewriting a
transcript would falsify it. So the archive becomes what it already is,
history: frozen as written, and outside the guard.

Four documents still say, in six places, that a task keeps one directory
whatever its status. They are named in the plan and change in the same
pass.

# Goal

Three tiers, one command that puts a task in the tier its status implies,
a guard that fails a commit where the two disagree, and no path left in
living text.

# Acceptance Criteria

- The layout is:

  ```text
  tasks/<id>-<slug>/     working set: ready, in-progress, review, blocked
  tasks/backlog/         not started
  tasks/archive/         done, deprecated, cancelled — flat, no milestone
  ```

- `cairn task organize` moves each task named on its command line, or
  every task in the roadmap when none is named, into the tier its status
  implies. It reports each move, and moving a task that is already in
  its tier does nothing.
- `cairn task check` reports a task whose location and status disagree,
  and the tracked pre-commit hook therefore refuses that commit. The
  move and the status change that caused it are **one commit**: a tree at
  any hash has its status and its location agreeing.
- The guard's boundary moves from `tasks/` to `tasks/archive/`. Living
  task files are scanned like any other file; the archive is not.
- The ten path references in living text name their task by id instead,
  and `cairn task check` reports nothing over this repository. The
  seventeen inside finished tasks are left exactly as written, and the
  counter-example in `00-RULES.md` stays a path — a real one, so it now
  carries the tier it moved into.
- `git status` shows the moves as renames, and `git log --follow` still
  works for a moved file.
- `cairn roadmap status`, `next` and `overview` produce the same board as
  before the move, and the duplicate-id and directory-name checks still
  fire.
- `.vscode/settings.json` maps `task-meta.schema.json` onto
  `doc/roadmap/tasks/**/00-meta.yml`, so validation survives nesting.
- `task-create` writes into `backlog/`, and `task-prepare` and
  `task-execute` run `cairn task organize` in the commit that changes the
  status. `F060`'s `accept` calls the same function rather than its own.

# Evidence

Measured on 2026-08-17, after `F058` and `T021` landed: 129 task
directories — 65 done, 2 deprecated, 59 backlog, 3 ready. `loading.py:77`
already globs recursively, and `loading.py:107` already stores a task's
path relative to the roadmap root, so it reports the tier without
changing. The 28 path references and their split are counted in the plan.
