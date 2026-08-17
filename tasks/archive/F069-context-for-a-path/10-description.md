# One query for everything that governs a path

# Abstract

Starting work on a file means reading the architecture index, then a
component document, then the ADR index, then the traps — and hoping the
right ones were among them.

# Context

This is the payoff of `F065`, `F066` and `F068`, and the reason those are
worth doing. Each of them types one kind of record; this asks all of them
the same question, keyed by the thing an agent actually has in hand: a
path.

It also fixes the trap problem structurally. Today a framework trap is
found only if someone reads the document holding it. With `binds:` on the
entry, the trap surfaces because the agent asked about the path — not
because it guessed which file to open. Traps are the one input that is
not data yet, so the format is defined here and `D012` fills it: until it
does, the section honestly answers that nothing binds.

# Goal

One command an executing agent runs first, replacing four reads and a
hope.

# Acceptance Criteria

- `cairn context <path>…` accepts files, directories, and several paths at
  once, on either side of the wire. A path that does not exist yet is a
  valid query — it is the main one.
- For each it reports: the slice, its `may_depend_on` with the port each
  edge goes through, and its approved exceptions; the records whose
  `binds` match; the traps whose `binds` match; and the non-final tasks
  touching the same paths.
- A trap has a recorded format — a binding beside the prose it belongs to
  — and a trap that binds nothing tracked is a finding of `arch check`.
- Which tasks touch a path is derived from what they say, not from a field
  they would have to be given.
- Output is compact enough to be the first thing an agent reads, and names
  what to open next rather than inlining everything.
- A machine-readable mode alongside the human one.
- A path in no slice is reported as such rather than silently returning
  nothing, and so is a path outside every registry.
- `task-execute` names this command as the first step of understanding
  context.

# Evidence

`doc/principles/P001-tool-narrows-agent-argues.md`, and the trap-routing
rule now in `doc/roadmap/instructions.md`, which needs this query to be
worth following.
