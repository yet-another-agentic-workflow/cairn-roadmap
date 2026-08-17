# Give the project's tools one entry point, cairn

# Abstract

`roadmap.py` answers only roadmap questions, and the commands coming next
are about decisions, architecture and path lookups.

# Context

`doc/roadmap/bin/roadmap.py` is well built — one loader, one model,
commands as handlers — but its name and its location say it owns the
roadmap and nothing else. The work planned in E17 adds `adr`, `arch`,
`context` and `task` commands that are not roadmap commands and have no
home.

Three of them read roadmap data as well as decision or architecture data,
so splitting them into separate scripts would duplicate loading and let
two tools disagree about what a task is — the exact failure the current
`bin/` layout was built to avoid.

The name `cairn` was chosen on 2026-08-17: a stack of stones earlier
travellers leave so later ones find the way, which is what these records
are for, and the later traveller is usually an agent.

# Goal

`bin/cairn` at the repository root, with one subcommand group per noun,
of which `roadmap` is the first and behaves exactly as `roadmap.py` does
today. `doc/roadmap/bin/` is gone, and every reference to it in the
repository points at the new command.

# Acceptance Criteria

- `bin/cairn roadmap status`, `next` and `overview` produce
  byte-identical stdout to today's `roadmap.py` for the same roadmap,
  with the same warnings on stderr and the same exit codes, for every
  flag those commands accept.
- `bin/cairn --help` lists the subcommand groups, and `bin/cairn roadmap
  --help` names `next`, `status` and `overview`.
- The existing 74 tests still pass, unchanged in what they assert, from
  `bin/tests/`.
- `doc/roadmap/bin/` no longer exists, and no file in the repository
  outside `doc/design-notes/` still names `roadmap.py` or `roadmap_lib`.
  Nothing invokes a path that is gone.
- `bin/README.md` records the command-tree convention — every command
  sits under the noun that owns its data — and shows the planned tree, so
  the tasks that follow do not each invent a shape.
- Adding a command to an existing group is one `add_parser` call plus a
  handler; adding a group is one module registering its own parser.

# Evidence

`doc/roadmap/bin/README.md` already anticipates this: *"Future commands
(`prepare`, `execute`, `review`, `validate`) are a new `add_parser` call in
`cli.py` plus a handler; the loading and model layers already carry what
they need."*

Settled in `doc/design-notes/2026-08-17-agent-workflow.md`. Two points
were sharpened afterwards, on 2026-08-17, and the note is left as the
dated record it is rather than amended:

- the entry point is `bin/cairn`, without the `.py`, so that every doc
  line and skill step reads as the name that was chosen;
- a command sits under the noun it is **about**, not the noun whose data
  it reads. So the note's `cairn accept` and `cairn archive` become
  `cairn task accept` and `cairn task archive`, while `cairn context`
  stays exactly as the note wrote it: it is about a path, and every
  group in the tree is one of its inputs. It is the one exception, and
  `bin/README.md` says what a second one would have to prove.

  The spellings this changed — in `F059`, `F060`, `00-RULES.md` and
  `D011` — were corrected in this task rather than left to five separate
  preparations, on the maintainer's call.
