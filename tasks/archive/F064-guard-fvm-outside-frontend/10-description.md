# Stop fvm from running outside frontend

# Abstract

`fvm` invoked from the repository root fails in a way that costs a retry
every time, and instructions have not stopped it.

# Context

`CLAUDE.md` says it, and has been sharpened twice — *"must cd into frontend
before using fvm; always use fvm and not a OS installation"* — and agents
still trip over it. Two failed sharpenings are evidence that clarity was
never the missing thing.

[P003](../../principles/P003-repeated-violation-becomes-a-guard.md) names
what follows: the rule stops being an instruction and becomes something
that fails the wrong call. An instruction competes for attention on every
turn; a guard lives in the harness and costs no context.

The condition is the **effective working directory of the command**, not
the presence of `cd frontend` in the string — an agent already inside
`frontend/` needs no `cd`, and one three levels down needs a different one.

The same `CLAUDE.md` line carries a second half — *always use `fvm` and not
an OS installation* — and it is the same violation class: a Flutter
toolchain invoked outside the pin. One guard covers both, so the prose can
go.

# Goal

The wrong invocation fails immediately with the right invocation in the
message.

# Acceptance Criteria

- A `PreToolUse` hook on `Bash` rejects a command that would run `fvm` with
  an effective working directory outside `frontend/`.
- It also rejects `flutter` or `dart` invoked in command position without
  `fvm`, wherever it runs.
- The rejection names what to run instead, as a command the agent can send
  back unchanged, so it corrects itself without a round trip to the
  maintainer.
- A correct invocation — from `frontend/`, or via `cd frontend && …` from
  anywhere — passes untouched, and so does any command that merely mentions
  those words without running them.
- Where the effective directory cannot be established, the guard rejects.
  A false rejection costs one retry; a guard that shell drift slips past
  does not stop the pattern.
- The guard answers an unrelated command in under 150 ms, and never fails
  one: unparsable input and a non-`Bash` tool both pass.
- It is configured in the repository, so all four worktrees inherit it.
- No line of `CLAUDE.md` argues the rule any more; the commands stay, the
  enforcement prose goes.

# Evidence

The maintainer on 2026-08-17: *"viele agents sind in die falle gelaufen fvm
aus dem root verzeichnis zu benutzen … das habe ich dann expliziter in
CLAUDE.md gemacht, aber sie laufen immer noch in die Falle."*
