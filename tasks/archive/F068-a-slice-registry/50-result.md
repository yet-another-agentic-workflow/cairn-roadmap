# Result

## Commit

```text
feat(meta): give the slices a registry per component

The repository is built in vertical slices and says so, but the
boundaries existed only as sentences: nothing could answer which slice
a file belongs to, or what that slice is allowed to reach. Two
registries now hold it as data -- frontend/doc/slices/ and
backend/doc/slices/, one directory per slice, a meta.yml a program
reads beside a page a person reads -- against one schema at the root.

The port is the half that makes the rule bite. On the server it is one
class (`DeviceDirectory`), on the client a surface (`sync/domain/**`),
and both are visible in an import statement, so both are checkable
without an analyser. Every edge carries the port it goes through and
the reason it exists; the two reach-throughs that fit no port are
written as approved exceptions with what would end each of them.

`cairn arch check` is what keeps it true -- an unknown or missing
field, two slices owning one path, a path no slice owns, a port that
names nothing, an exception with no reason -- and joins the pre-commit
hook after `adr check`. It reads no imports: comparing the rule against
the imports that exist is F070, and its baseline-or-repair decision.

The prose moved down rather than sideways. The backend's port table and
the client's folder listing are now the registries' READMEs, and the
pages they came from keep what they were actually for: why the server
is cut this way, and how a slice is layered inside.

Closes F068
```

## Summary

Sixteen slices — eight per component — each a directory holding
`meta.yml` and a prose page, plus one schema, one command, and the
documents that stopped repeating what the registry now states.

The registry answers three questions a tool can ask: which slice owns
this path, what may that slice reach and through which port, and which
imports we tolerate anyway. It deliberately does not carry decisions
(`bin/cairn adr for <path>` is that query), patterns, or reverse edges.

**One decision was made during execution that the plan did not
anticipate**, and it is the thing to review first:
`may_depend_on` governs the **source** roots and not the test roots.
Re-measuring over everything the registries must own showed a slice's
tests reaching into other slices' `data/` in eight places on the client
and three on the server. As exceptions that is ten, twice the threshold
the plan set for "stop rather than legalise edges by writing them
down"; as `may_depend_on` entries it would grant every slice a
data-layer reach-through. So ownership covers the test tree — every
test file belongs to a slice, which is what `F069` needs — and the
dependency rule does not. `40-log.md` carries the reasoning and
`F070`'s own description already scopes its scan the same way.

Where to look first: `doc/architecture/slices/schema.yml` (the format,
and what was rejected), the two registry READMEs (the cut, per
component), and `bin/cairn_lib/arch/checking.py` (the rules).

## Changes

### The format

| Path | What it now does |
|---|---|
| `doc/architecture/slices/schema.yml` | declares the fields, the two registries and their roots, the recursion rule, and — as the ADR schema does — what was rejected and why: `patterns`, `kind`, reverse edges, a decisions list, an import scan |
| `doc/architecture/slices/README.md` | the two registries, the C4 mapping (their container is our component, their component our slice), and why nothing is persisted below a slice |

### The data

| Path | What it now does |
|---|---|
| `backend/doc/slices/README.md` | how the server is cut: the eight slices, the six edges with the class each goes through, and the two crossings no import scan can see |
| `backend/doc/slices/<id>/meta.yml` + `<id>.md` | eight slices: `app`, `config`, `server`, `account`, `auth`, `sync`, `schema`, `test-support` |
| `frontend/doc/slices/README.md` | how the client is cut: the eight slices, the five port shapes every cross-slice import collapses into, and the two exceptions |
| `frontend/doc/slices/<id>/meta.yml` + `<id>.md` | eight slices: `app`, `core`, `database`, `auth`, `notes`, `settings`, `sync`, `test-support` |

Every tracked path under `frontend/lib`, `frontend/test`,
`backend/src/main` and `backend/src/test` — 302 of them — falls into
exactly one slice's `owns`.

### The check

| Path | What it now does |
|---|---|
| `bin/cairn_lib/arch/` | `model.py`, `loading.py`, `checking.py`, `cli.py`, `errors.py` — the group, shaped like `adr/`, reusing its glob matcher rather than carrying a second one |
| `bin/cairn_lib/cli.py` | one import, one entry in `GROUPS` |
| `.githooks/pre-commit` | `arch check` after `adr check` |
| `bin/doc/arch.md` | the reference page: the seven rule groups, how a port is resolved, the hook, the structure |
| `bin/tests/test_arch.py` | 49 tests — a fixture per finding, and four backstops over this repository |
| `bin/tests/test_toolbox.py` | `bin/doc/arch.md` joins the reference pages the page has to link |

### The prose that moved

| Path | What changed |
|---|---|
| `backend/doc/architecture/slices.md` | loses the package list and the port table; keeps the three jobs, what the server does not do, why the cut falls between `account/` and `auth/`, and the two persistence styles. Retitled to what it is now about |
| `frontend/doc/architecture/layers.md` | loses the `lib/` folder listing; keeps layering, the service layer, the modules and the transaction boundary |
| `doc/architecture.md`, `backend/doc/architecture.md`, `frontend/doc/architecture.md` | an index row each for the registry |
| `doc/toolbox.md` | a new question — "Which slice is this, and what may it reach?" — with the `arch check` row under it |
| `bin/README.md` | the group table, the hook, the structure tree, the tests, and `arch check` moved from the planned tree into what ships |
| `CLAUDE.md` | the vertical-slices bullet names both registries and the command |

## Tests

```sh
bin/cairn arch check                         # no findings, exit 0
bin/cairn task check                         # no findings
bin/cairn adr check                          # no findings
python3 -m unittest discover -s bin/tests    # 537 tests, OK
```

The gate's four greps: 16 `meta.yml` files; `patterns:` on no slice (the
schema names it once, in the `rejected:` block checklist item 1 asks
for — the gate line said "nowhere", which contradicted item 1 and is
corrected in the plan); `RegistrationPolicy.isOpen` gone from
`backend/doc/architecture/slices.md`; every remaining inbound link to
that page intended.

No frontend or backend toolchain command was run and none belongs here:
the task changes no file either side compiles.

Two rules were driven against this repository's real data rather than
only against fixtures, because a check that passes on the first run is
worth distrusting: bending one `via` to a class that does not exist and
one to a glob that matches nothing produced exactly the two findings,
and adding an imaginary `frontend/lib/search/` and
`backend/…/media/` file produced exactly the two coverage findings.

## Documentation

Everything above under "the prose that moved" — each page keeps what it
was for and loses what the registry now states, so no fact is written
twice.

**No ADR was written.** The decision recorded here — where the registry
lives, what it holds, what it refuses — was settled with the maintainer
during preparation and is in the task description and the schema's
`rejected:` block. The one decision made during execution (the test
roots are owned but not governed) is a scoping rule of this format
rather than a decision that reaches beyond it; it is stated in the
schema, in both registry READMEs and in `40-log.md`. If `F070` decides
to enforce direction, that decision is an ADR and this is one of its
inputs.

`doc/adr/**` and `doc/principles/**` were not edited, per the plan's
boundaries.

## Follow-up

- **`F070` inherits four facts**, all of them measured here:
  - a naive grep counts a KDoc link as an import —
    `account/KeyMaterial.kt` names `com.keepclone.backend.sync.Snapshot`
    in a doc link and imports nothing;
  - Dart imports are relative, so an id-based grep finds nothing: every
    target has to be resolved against the importing file;
  - `sync/SnapshotsRepository.nextSeq` writes `accounts.last_seq` in
    plain SQL, so one real backend crossing is invisible to any import
    scan (it is on `backend/doc/slices/sync/sync.md`);
  - the source/test split above, which its own criteria already assume.
- **The two client exceptions are repairable**, and each says how:
  move `Session` into `auth/domain/`, and give the trash banner's
  dismissal a published call. Both are `F070`'s baseline-or-repair
  decision, not this task's.
- **No second slice level exists.** The schema defines nesting and
  `arch check` enforces both its rules; the fixtures are what exercise
  them. The first real child slice will be the test of whether the
  containment rule is the right one.
- **`F069` can read the registry as it stands** — `may_depend_on` with
  the port per edge, and the approved exceptions, are the two things its
  criteria name.

## Friction

- **The plan's done gate contradicted its own checklist.** Item 1 asks
  the schema to record that `patterns` was rejected; the gate then
  greps for `patterns:` across the schema's directory expecting nothing.
  Both were written in the same session, so a gate line that quotes a
  field name is worth re-reading against the checklist that creates it.
- **`arch check` cannot see a file until git can.** Every `doc:` path
  and every `owns` glob is joined against `git ls-files`, so the check
  reports the whole registry as broken until the new files are staged.
  That is the same behaviour `adr check` has and it is defensible, but
  it means "run the check" during execution really means "stage, then
  run the check", which no skill says.
- **The plan's edge measurement was `lib`-only while its ownership
  criterion covered the test trees**, and the two were not reconciled
  until execution re-measured. A plan that states a graph is stating it
  over a scope; naming that scope in the plan would have surfaced the
  source/test decision during preparation, where it belonged.
- **`bin/cairn_lib/arch/errors.py` is a sixth module** the plan's file
  list did not name. The adr and task groups both keep their error type
  in one, and a group raising another group's error would report a
  slice problem as a decision problem.
