# Make architectural drift a failing check

# Abstract

`may_depend_on` is only a rule if something compares it against the
imports that actually exist.

# Context

Architectural drift is currently found by a reviewer who knows where to
look. That works while one person holds the whole design in their head,
and it is exactly the knowledge that does not survive delegation to agents.

An import scan is cheap on both sides — Dart imports and Kotlin imports are
both statically listed — and needs no analyser: this is a fitness function,
not a type system.

**What to do with the existing violations was the open question, and it was
measured rather than argued.** Across 197 cross-slice imports under
`frontend/lib` and 13 under `backend/src/main` there are none, beyond the
two `approved_exceptions` F068 already recorded — each with the condition
that would end it. There is nothing to baseline: the check is turned on
clean, and the exception list stays the drift number it was declared to be,
per import, with a reason, already ratcheted at two by a test.

The same scan sees the other direction — a rule the code no longer uses —
and those are two failures of different weight:

```yaml
error:   an approved_exceptions entry no import matches. The record names
         something that is not there, which is what `ports` already reports
         about a `via`; deleting it is a pure win.
notice:  a `via` or an edge no import uses. Over-permission is a smell, not
         a defect, so it prints and does not change the exit code.
```

A `via` counts as used at one matching import, not at all of them: the port
is a surface, and a slice reaching part of it has not drifted. Every edge
and every `via` is used at least once today, so both rules ship silent.

Counting is worth having on its own. How many imports go through a port is
what says whether forbidding it costs one line or thirty, and nothing
reports it — `arch check` and `cairn context` both read no imports by
design. That is `arch usage`.

# Goal

`cairn arch check` fails on an import that crosses a boundary the registry
does not permit, and `cairn arch usage` says how heavily each permitted
port is actually used.

# Acceptance Criteria

- `cairn arch check` compares the imports written under each slice's `owns`
  against its `may_depend_on`, and reports each violation with the file,
  the line, what was imported and the boundary crossed.
- It covers `frontend/lib` and `backend/src/main` — the source roots and
  not the test roots — without an analyser, and the whole check still runs
  in under a second.
- Exit code stays non-zero (`2`) when there is a violation, so the
  pre-commit hook picks it up with no change to the hook.
- An `approved_exceptions` entry that matches no import is a finding.
- A `via` or a `may_depend_on` edge that no import uses prints as a notice
  and leaves the exit code alone.
- Over this repository today the check reports no violation, no stale
  exception and no notice — turning it on needs no source change and no
  baseline file.
- `cairn arch usage` reports, per edge and per `via`, how many imports use
  it and which files write them, and `--json` carries the same.
- The decision — the check starts clean, `approved_exceptions` is the only
  baseline and it only shrinks — is stated in
  `doc/architecture/slices/schema.yml` and in both registry READMEs, and
  every page that defers to `F070` stops deferring.
- A file in no slice is still reported by the `coverage` rule, and the
  import scan adds no silent skip of its own.

# Evidence

ADR-0025 (*a backend slice owns its tables and is reached by a named
call*) and ADR-0022 (*every feature is a module that wires itself*) are
both boundary decisions with no mechanical check.

Measured during preparation, over `git ls-files`:

```text
frontend/lib     197 cross-slice imports    28 edges, 43 vias
backend/main      13 cross-slice imports     6 edges, 12 vias
                     (of 46 com.keepclone imports; the rest stay in
                      their own slice, across its sub-packages)
violations         0 beyond the two recorded approved_exceptions
unused vias        0     unused edges 0     stale exceptions 0
unresolvable       0 — every Dart import resolves to a tracked path
```
