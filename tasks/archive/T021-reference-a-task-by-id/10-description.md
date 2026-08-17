# Reference a task by its id, not by its path

# Abstract

Path references into the task directory break the moment a task moves
tiers, and `F059` is about to move 64 of them.

# Context

Measured on 2026-08-17:

| Reference kind | Count |
| --- | --- |
| Path references from outside `tasks/` | 3 — two in frontend code, one the rule's own counter-example |
| Path references between tasks | 34 |
| Files naming tasks by bare id | 40 — ADRs and architecture docs |

The bare-id references are already move-proof, and they are the majority.
The path references are repository-absolute (`doc/roadmap/tasks/F048-…/`),
so they are not clickable in an editor either — they are plain text that
happens to be brittle. Nothing is lost by dropping them.

The rule is recorded in `doc/roadmap/00-RULES.md`. This task makes it
enforceable and gives it the lookup that replaces the path. It was
violated exactly twice before it was written down, which is P003's
trigger for making an instruction into a guard.

# Goal

A resolver, the two code references converted, and a guard — a check and
the pre-commit hook that runs it — so a path reference cannot come back
unnoticed.

# Acceptance Criteria

- `cairn task path F054` prints the task's directory relative to the
  repository root, wherever it currently lives, and exits non-zero with a
  clear message for an unknown id.
- The two references in `frontend/lib/notes/presentation/note_editor/note_editor_screen.dart`
  and `frontend/test/notes/note_editor_screen_test.dart` name `F048`
  instead of its path, and still read as a pointer to a task.
- `cairn task check` reports every `doc/roadmap/tasks/<id>` path outside
  `tasks/` itself, with its file and line, and exits non-zero when it
  finds one. A placeholder such as `doc/roadmap/tasks/<id>-<slug>/` is not
  a finding.
- `cairn task check --install-hook` turns on a tracked
  `.githooks/pre-commit` that runs the check, and the root README says so
  where a new contributor will read it.
- `doc/roadmap/00-RULES.md` keeps its counter-example: the checker names
  that one file as its exemption, and says why in the same line.
- The 34 references inside finished tasks are left alone. They are history,
  and `F059` rewrites the ones that its move invalidates.

# Evidence

Counts from a repository-wide grep on 2026-08-17, recorded in
`doc/design-notes/2026-08-17-agent-workflow.md`.
