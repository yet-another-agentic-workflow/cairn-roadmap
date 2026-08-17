# Place a task in a milestone and in its order, in one step

# Abstract

The milestone is in `00-meta.yml` and the position is in the milestone's
`tasks:` list; a hand edit updates one of them.

# Context

The `tasks:` list exists precisely because order matters more than score —
it outranks `ICE` in the ranking. So assigning a milestone without deciding
the position skips the more important half of the decision, and it is the
half most easily skipped, because nothing prompts for it.

The two files can also simply disagree: a task naming `v2` that `v2` does
not list is invisible to the milestone's sequence but visible on the board.
Two such tasks stand in the roadmap today.

This is also what makes the milestone unsuitable as part of a directory
path — the assignment moves, and a path that moves with it multiplies the
places that can fall out of step.

# Goal

One command that writes both, refuses to write only one, and refuses to
write a milestone without a position. A check that reports the two files
disagreeing, in either direction, before a commit carries it.

# Acceptance Criteria

- `cairn task place F014 --milestone v2 --after F026` writes `milestone:
  v2` into F014's `00-meta.yml` and inserts `  - F014` directly below
  `  - F026` in `doc/roadmap/milestones/v2-checklists/meta.yml`.
- `--before <ID>`, `--first` and `--last` are accepted in place of
  `--after <ID>`.
- With no position flag, it refuses, names the four flags, writes
  nothing, and exits 2.
- `--milestone` is optional. A position flag alone reorders the task
  inside the milestone it already names; a task naming none is refused.
- Moving a task between milestones removes its id from the old list in
  the same operation.
- `--milestone none` clears the field and removes the id from the list.
  A position flag alongside it is refused.
- Every write is a line edit: field order, `>-` block scalars and the
  section comments in `v0`'s `tasks:` list survive untouched.
- `cairn task check` reports both directions — a task naming a milestone
  that does not list it, and a milestone listing a task that names
  another or none — one line each, exit 2, and the pre-commit hook
  carries it.
- T006 and T007 are cleared, so `cairn task check` finds nothing in this
  repository.

# Evidence

`schema.yml` on the `tasks:` field: *"the order they should run. That order
outranks ICE: it is where the plan overrides the score."*

T006 and T007 are `deprecated`, name `v1`, and `v1` does not list them —
the disagreement the check exists to catch, already present.

`bin/README.md` records `place` in the planned command tree, and
`bin/doc/task.md` already says `task new` writes no `milestone:` because
placing a task is `task place`. The shape was decided; only the command
is missing.
