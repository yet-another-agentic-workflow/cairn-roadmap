# Audit the decisions for contradictions, and remember the verdicts

# Abstract

`adr check` proves the graph is well-formed. Nothing asks whether the
decisions actually agree with each other.

# Context

The maintainer's framing: `fvm flutter test` is to code what this would be
to decisions — a suite that says whether the body of settled decisions is
still coherent. The deterministic half is `F066`'s `check`. This is the
half that needs meaning, and therefore a model, and therefore money and
time.

The way to make it affordable is the same division as everywhere else. The
tool proposes **suspect pairs** — records sharing a `binds` glob or an
`area` with no edge between them — and the model judges only those. A
verdict is cached against a hash of both records, so an unchanged pair is
never re-judged. The first run is expensive; later runs cost only what
moved.

Nothing here has been tried. The suspect-pair heuristic may over- or
under-produce, and the cost of a first full pass is unmeasured.

# Goal

An occasional deep pass that finds real contradictions and does not
re-reason over what has not changed.

# Acceptance Criteria

- `cairn adr audit` produces candidate pairs deterministically and reports
  how many it found before any model is involved.
- Each judgement is cached against a hash of both records' content; an
  unchanged pair is not re-judged, and the cache states which version it
  judged.
- Output separates a contradiction from a tension worth a human look, and
  names the claims involved rather than the records as a whole.
- A first full pass over the 32 records is measured — wall clock and cost —
  and the number recorded, so "run it often" is a decision with a price on
  it.
- The audit never edits a record. It reports.

# Acceptance Criteria — open questions to settle first

- Does the suspect-pair heuristic actually find the pairs that matter?
  Validate against a contradiction introduced on purpose.
- Is this a command, or a skill? If judgement needs the full prose bodies
  and a conversation with the maintainer, a skill may be the honest shape.

# Evidence

Requested by the maintainer on 2026-08-17: *"'adr check' … soll eher die
semantische konsistenz prüfen"*, framed explicitly as the test suite for
decisions.
