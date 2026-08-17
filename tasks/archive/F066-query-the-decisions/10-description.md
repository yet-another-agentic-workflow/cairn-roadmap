# Query the decisions: what binds this path, what refines this one

# Abstract

Typed decisions are only worth the typing if a command answers the
questions an agent would otherwise guess at.

# Context

The failure mode with prose decisions is not that search is slow. It is
that an agent does not search for something whose existence it does not
suspect, and then writes code that quietly contradicts a settled decision.

The fix is not better search but a **small enough candidate set to read
entirely** — which at 35 records is a filter over typed fields.
[P001](../../principles/P001-tool-narrows-agent-argues.md) records the
division: the tool narrows, the agent argues.

Reverse edges belong here rather than in the files. Writing them twice
lets them disagree; computing them costs milliseconds over 35 records, and
the agent pays only for the command and its short output. The same holds
for the task end of `derives_from:`, which `doc/adr/00-RULES.md` moved
onto the tasks precisely so the principle would not carry a list that
rots.

# Goal

The commands that answer the questions the schema now makes answerable,
and nothing that writes a record.

# Acceptance Criteria

- `cairn adr for <path>` lists the records whose `binds` globs match, for
  a file, a directory, or several paths at once. A glob and a query path
  that could share a file overlap: `for frontend/lib` names the records
  binding `frontend/lib/notes/**`, since over-returning is safe and
  under-returning is not.
- `cairn adr graph <id>` prints forward and reverse edges — what this
  record refines, depends on, supersedes and derives from, and what
  refines, depends on, supersedes and derives from it. The reverse of
  `derives_from` includes the roadmap tasks carrying it, which is the end
  `00-RULES.md` moved it to.
- `cairn adr rests-on <id>#<claim>` lists the records referencing that
  claim, so invalidating a measurement finds everything built on it. A
  reference is either a typed edge — `depends_on: [ADR-0001#r1]`, the
  suffix optional — or the same token in a record's prose, and the output
  keeps the two apart.
- `cairn adr check` reports, deterministically and in milliseconds:
  dangling references, cycles, records superseded but still referenced,
  missing required fields, and a `rationale` entry with an unknown kind.
  It runs in `.githooks/pre-commit` beside `task check`, so a broken graph
  cannot reach a commit unnoticed.
- `cairn adr list` prints the records as lines, and `--table` prints the
  index table `doc/adr/README.md` keeps by hand — to stdout, for the
  maintainer to paste. It generates the table without writing the file.
- Every command has a machine-readable output mode alongside the human
  one.
- Nothing writes. These are queries.
- Each record file carries a line saying reverse edges are derived and
  naming the command, so an agent reading a file directly does not
  conclude that nothing depends on it. `check` reports a record that
  lost it.

# Evidence

`doc/principles/P001-tool-narrows-agent-argues.md`, and the observation
that `Area` at seven values over 35 records cannot narrow anything on its
own.
