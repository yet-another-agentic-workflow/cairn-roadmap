# A slice registry: what each slice owns and may depend on

# Abstract

The architecture is described in prose across several documents, so
nothing can answer which slice a file belongs to or which dependencies it
is allowed to have.

# Context

The repository is built in vertical slices and says so, but the boundaries
exist only as sentences. An agent starting work reads an index, then a
component document, then hopes it found the relevant one — and an
architecture rule that is only prose is a rule that is enforced by whoever
happens to notice.

The registry is deliberately the **only** persisted level above the code.
Anything between slice and code drifts, because nothing enforces it; the
two enforceable things are slice boundaries and the compiler. The shape is
recursive all the same — a slice folder may hold child slice folders —
so that a slice which outgrows one level can be cut without a new format.
Nothing populates a second level in this task.

In C4 terms the registry is the **component** level, one per container.
This repository's own words differ and stay: what C4 calls a container is
a `component` here (the roadmap's `components:` field already means
`frontend | backend | meta`), and what C4 calls a component is a slice.

Settled on 2026-08-17, with the reasons that changed the shape:

```yaml
location:   per component — frontend/doc/slices/, backend/doc/slices/ —
            because the slices of a container are local to it; the shared
            schema and the cross-container picture sit in
            doc/architecture/slices/
big_picture: each registry's README.md becomes the page that explains the
            cut, taking over what backend/doc/architecture/slices.md and
            frontend/doc/architecture/layers.md now state as lists
edges:      an entry names the target slice, the import targets it may
            reach it through (`via`, a glob or an FQ class), and why —
            so the port table is data rather than a paragraph that drifts
exceptions: `approved_exceptions` records an import the rule refuses and
            we allow anyway, each with a mandatory reason; the count is a
            drift number that only shrinks
patterns:   dropped. The named shapes repeat across nearly every slice and
            are already reachable through `bin/cairn adr for <path>`
            (ADR-0022, ADR-0023, ADR-0025); what is left is what the code
            already says by how it is written. A stereotype on a class, in
            UML's sense, is the cheaper answer if this is ever missed.
kind:       dropped on the same day: its only consumer would have been the
            dependency check, which cares about `may_depend_on`.
```

Naming the ports is the half that makes the rule bite. On the backend a
port is one class — `DeviceDirectory.existing` — and on the client it is a
surface: every slice imports `sync/domain/**` and nobody outside imports
`sync/data/**`. Both are visible in an import statement, so both are
checkable without an analyser.

# Goal

One folder per slice, per component, holding what a program can check and
what a reader needs — and a command that says the registry is still true.

# Acceptance Criteria

- A slice is a folder — `<component>/doc/slices/<id>/` — holding `meta.yml`
  and its prose page, so the two cannot point at each other and drift.
  A folder may hold child slice folders in the same format.
- `meta.yml` carries at least: `id`, `owns` (path globs), `may_depend_on`,
  `approved_exceptions`, and `doc` (the pages describing the slice).
  A `may_depend_on` entry carries `slice`, `via` and `why`; an
  `approved_exceptions` entry carries the import, and a `why` without
  which the record is invalid.
- The schema is one file for both registries, in
  `doc/architecture/slices/`, beside a README naming the two registries
  and the C4 mapping. It states the recursion rule: a child's `owns` lies
  inside its parent's, and a child may not depend on what its parent may
  not.
- Decisions are **not** listed here. `binds:` on the record is the single
  direction; a slice learns its decisions from the query. Adding a record
  must not require editing every slice it touches.
- Every existing slice on both sides of the wire is registered — including
  the ones that own no feature: the composition roots, `core`, the schema
  sequence and the test scaffolding.
- Every path under the roots a registry declares (`frontend/lib`,
  `frontend/test`, `backend/src`) falls into exactly one slice's `owns`,
  or is reported as unowned.
- `bin/cairn arch check` reports: a field the schema does not allow or a
  required one missing, two slices owning one path, a child breaking
  containment, an unowned path, a `via` matching nothing, an exception
  without a reason. Non-zero exit on a finding, and the pre-commit hook
  runs it after `adr check`. It does not read imports — that is `F070`.
- The command has a row in `doc/toolbox.md`, a reference page under
  `bin/doc/`, and tests in `bin/tests/`.
- The existing architecture documents keep their prose and lose whatever
  the registry now states, so the same fact is not written twice.

# Evidence

`CLAUDE.md`: *"Vertical slices. Reduce complexity by proper scoping and
reduced cross-cutting dependencies."* The rule exists; nothing checks it.

Measured on 2026-08-17 while preparing this task: the client's slice graph
is nearly complete — every feature slice imports every other — and three
quarters of those edges are one contract, `sync/domain` (ADR-0023), plus
`database/app_database.dart`. The residue is small and specific
(`notes/presentation → settings/data`, `settings/presentation →
notes/domain`), which is what makes `via` worth writing down rather than
`may_depend_on` alone.
