# Plan — F068 · A slice registry

## Analysis

### What states the boundaries today

| Where | What it states | What the registry takes over |
|---|---|---|
| `backend/doc/architecture/slices.md` | the five packages, the port table (4 edges), the two persistence styles | the package list and the port table |
| `frontend/doc/architecture/layers.md` | the `lib/` folder listing, layering inside a slice, the service layer, the modules | the folder listing only |
| `doc/adr/0022`, `0023`, `0025` | modules, record handlers, a slice owns its tables | nothing — records keep `binds:`, the single direction |
| `CLAUDE.md` | *"vertical slices"* | nothing; it gains one clause pointing at the registries |

### The edges that actually exist

Measured while preparing this task, by resolving every import under
`frontend/lib` and `backend/src/main/kotlin`. Both numbers matter to the
work, so they are recorded here rather than rediscovered.

**Backend** — the four documented ports are real, `auth` imports nothing,
nothing points into `sync`. Two things the doc does not say:

```yaml
account -> auth:    AccountKeyService, AuthenticatedDevice
server  -> account: RegistrationPolicy
sync    -> auth:    DeviceDirectory, AuthenticatedDevice
config  -> account: KeyMaterialMissingException, RegistrationClosedException
config  -> auth:    DeviceTokenAuthFilter, InvalidApiKeyException
config  -> server:  ApiVersionFilter, ApiVersionTooOldException,
                    dto.ApiVersionErrorResponse
```

`config` is a composition root and its seven edges are simply missing from
the port table. `account/KeyMaterial.kt` names `sync.Snapshot` in a KDoc
link and imports nothing — a comment is not an edge.

**Frontend** — the slice graph is nearly complete:

```
app -> auth core database notes settings sync    database -> auth core notes settings sync
auth -> core database settings sync              notes    -> auth core database settings sync
core -> database                                 settings -> core database notes sync
sync -> auth core database
```

Sorted by import target, it collapses into five shapes and a residue of
two:

```yaml
"<slice>/domain/**":            services, models, record handlers; three
                                quarters of all cross-slice imports are
                                this, and most of them are sync's (ADR-0023)
"<slice>/<slice>_module.dart":  the module is the published API (ADR-0022)
"<slice>/presentation/**":      a widget composed into another slice's
                                screen — the account screen shows sync's,
                                the notes list shows sync's banners
                                (ADR-0009: there is no router)
"database/app_database.dart":   every repository's only door to the schema
"**/data/*_table.dart":         imported by database/app_database.dart and
                                by nothing else — the schema is one artifact
residue, reaching into another slice's data/:
  notes/presentation/trash/trash_cubit.dart -> settings/data/device_preferences.dart
  sync/sync_module.dart                     -> auth/data/session_store.dart
```

`core/transactor.dart -> database/app_database.dart` is the one inversion
and is deliberate: `DatabaseTransactor` is the single implementation, which
`layers.md` already argues.

### What is already built that this follows

`bin/cairn_lib/adr/` is the template: `loading.py` reads and validates
against `doc/adr/schema.yml`, `globs.py` matches a glob against a path
segment by segment, `checking.py` produces findings and an exit code,
`cli.py` adds the group. `bin/cairn_lib/cli.py` takes a new group as one
import plus one entry in `GROUPS`. The pre-commit hook is two lines.

## Implementation Strategy

Three artefacts, in this order: the schema, the data, the check. The
schema first because everything else is written against it; the check last
because it is what proves the data.

**One schema, two registries.** `doc/architecture/slices/schema.yml`
declares the fields, the recursion rule, and a `registries:` block naming
each registry's directory and its coverage roots. Nothing per-registry
declares itself, so adding a third component later is one block.

**`may_depend_on` records the rule, not the scan.** An entry is written
only where `via` can name what the call goes through, taken from the five
shapes above; the two residue imports become `approved_exceptions` with
the reason spelled out. `arch check` verifies that a `via` glob matches a
path that exists — it does not read imports, which is F070.

**The prose moves down, not sideways.** Each registry's `README.md`
becomes the page explaining the cut, taking the package list and port
table out of `backend/doc/architecture/slices.md` and the folder listing
out of `frontend/doc/architecture/layers.md`. Both keep everything that is
not a list the registry now holds, and gain a pointer.

Two shapes were rejected on the way:

```yaml
one registry at the repo root:  the slices of a container are local to it;
                                a root registry re-centralises what
                                CLAUDE.md deliberately splits
patterns as a field:            the named shapes repeat across nearly every
                                slice and come back from `adr for <path>`
                                already; what is left, the code says
```

## Files to Modify

### New

| Path | Why |
|---|---|
| `doc/architecture/slices/schema.yml` | the field declarations, the recursion rule, the `registries:` block |
| `doc/architecture/slices/README.md` | the two registries, the C4 mapping, what the registry deliberately does not hold |
| `frontend/doc/slices/README.md` | how the client is cut, and its edges |
| `frontend/doc/slices/{app,core,database,auth,notes,settings,sync,test-support}/meta.yml` | eight slices |
| `frontend/doc/slices/<id>/<id>.md` | one prose page each: what it owns, why it is cut there |
| `backend/doc/slices/README.md` | how the server is cut, and its edges |
| `backend/doc/slices/{app,config,server,account,auth,sync,schema,test-support}/meta.yml` | eight slices |
| `backend/doc/slices/<id>/<id>.md` | one prose page each |
| `bin/cairn_lib/arch/{__init__,model,loading,checking,cli}.py` | the group, shaped like `adr/` |
| `bin/doc/arch.md` | the reference page the toolbox row points at |
| `bin/tests/test_arch.py` | the check's own tests |

### Changed

| Path | What changes |
|---|---|
| `bin/cairn_lib/cli.py` | one import, one entry in `GROUPS` |
| `.githooks/pre-commit` | `arch check` after `adr check` |
| `bin/README.md` | the command tree gains `arch` |
| `doc/toolbox.md` | a row for `bin/cairn arch check`, under the governance question |
| `backend/doc/architecture/slices.md` | loses the package list and the port table; keeps the three jobs, what the server does not do, and the two persistence styles |
| `frontend/doc/architecture/layers.md` | loses the `lib/` folder listing; keeps layering, the service layer, the modules |
| `backend/doc/architecture.md`, `frontend/doc/architecture.md` | index row for the registry |
| `doc/architecture.md` | one row naming both registries |
| `CLAUDE.md` | one clause in the architecture bullet |
| ~~`F069`'s description~~ | not edited after all: its criteria were rewritten to `may_depend_on` and `approved_exceptions` before this task started, and name no `patterns` |

## Task Checklist

1. Write `doc/architecture/slices/schema.yml`: `id`, `owns`,
   `may_depend_on` (`slice`, `via`, `why`), `approved_exceptions`
   (`import`, `why`), `doc`; the recursion rule; the `registries:` block
   with `frontend/doc/slices` → `[frontend/lib, frontend/test]` and
   `backend/doc/slices` → `[backend/src/main, backend/src/test]`, each
   root declared as source or test because the dependency rule governs
   only the first (see `40-log.md`). Record in it, as the ADR schema
   does, what was rejected: `patterns`, `kind`, reverse edges, a decisions
   list.
2. Write `doc/architecture/slices/README.md` — the two registries, the C4
   mapping, and the rule that nothing is persisted between slice and code.
3. Register the backend's eight slices. `owns` covers the package, its
   test package, and for `schema` the Flyway sequence; `may_depend_on`
   carries the FQ class names measured above.
4. Register the client's eight slices, using the five port shapes. Write
   the two residue imports as `approved_exceptions`, each with the reason
   it is tolerated rather than a promise to fix it.
5. Write each slice's prose page: what it owns, why the boundary is there,
   and what a change in it obliges. One screen each, no more.
6. Write both `README.md`s, moving the port table and the folder listing
   out of the component architecture docs and leaving pointers.
7. Build `bin/cairn_lib/arch/`: load both registries against the schema,
   and check — unknown or missing field, two slices owning one path, a
   child breaking containment, a path under a root that no slice owns, a
   `via` matching no path, an exception without a `why`. Reuse
   `adr/globs.py` rather than writing a second matcher.
8. Add the group to `cli.py`, the hook line, `bin/doc/arch.md`, the
   toolbox row, and the `bin/README.md` tree.
9. Write `bin/tests/test_arch.py`: fixtures for each finding, plus one
   test that runs the check over this repository and expects it clean.
10. Fix the indexes and `CLAUDE.md`. (F069 needs no edit — see above.)
11. Run the done gate below; write `50-result.md`, naming the exception
    count and the two facts F070 inherits (see Risks).

## Boundaries

- **No source file changes.** Nothing under `frontend/lib`,
  `frontend/test`, `backend/src` is edited, moved or renamed. The two
  data-layer reach-throughs are recorded as exceptions, not repaired —
  repair is F070's baseline-or-repair decision.
- **`arch check` does not read imports.** Direction and port enforcement
  is F070; this command validates the registry against itself and against
  the paths that exist. Adding an import scan here removes F070's reason
  to exist and its decision with it.
- **No second slice level.** The schema defines nesting; no child folder
  is created.
- **No reverse edges**, exactly as `doc/adr/00-RULES.md` requires: an edge
  is written once, on the slice that argues it.
- **No decisions in `meta.yml`.** A slice learns its records from
  `bin/cairn adr for <path>`; adding a record must not oblige an edit
  here.
- **No `patterns`, no `kind`.** Both were considered and dropped, with
  reasons in the schema.
- `doc/adr/**` and `doc/principles/**` are not edited. `layers.md` keeps
  its service-layer and module sections in full; only the folder listing
  goes.
- No task file but F068's is edited, except the one line in F069's
  criteria that this task's decision invalidates.

## Definition of done

```sh
bin/cairn arch check                         # clean, exit 0
bin/cairn task check                         # clean
bin/cairn adr check                          # still clean
python3 -m unittest discover -s bin/tests    # all green
```

```sh
# every registered slice has both halves
find frontend/doc/slices backend/doc/slices -name meta.yml | wc -l   # 16
# the dropped field is on no slice — the schema names it once, in the
# `rejected:` block checklist item 1 asks for
grep -rn "patterns:" frontend/doc/slices backend/doc/slices              # nothing
# the port table left the architecture doc
grep -n "RegistrationPolicy.isOpen" backend/doc/architecture/slices.md               # nothing
# nothing references a page that moved
grep -rn "architecture/slices.md" --include=*.md . | grep -v backend/doc             # only intended links
```

No frontend or backend toolchain command belongs in this gate: the task
changes no code either side compiles.

## Risks

| Risk | What would show it |
|---|---|
| Writing `via` for a nearly complete client graph is judgement, not transcription, and could sprawl | The five port shapes above are the decision; anything outside them is an exception with a reason. If the exception list grows past ~5, stop and report rather than legalising edges by writing them down |
| The registry states more backend edges than `slices.md` did (`config`'s seven) | Intended: the doc's port table was incomplete. Say so in the README rather than silently matching the old table |
| A naive grep counts a KDoc link as an import (`account/KeyMaterial.kt` → `sync.Snapshot`) | Only matters when populating the data by hand; F070 inherits it and it belongs in `50-result.md` |
| Dart imports are relative, so an id-based grep finds nothing — every target must be resolved against the importing file | Same: a fact F070 needs, recorded in the result |
| `_gen/**` is generated; a regeneration could produce a path no slice owns | `_gen/<slice>/**` is owned by `<slice>`; `arch check` in the hook catches a new one on the commit that adds it |
| Moving prose breaks inbound links | The `grep` in the done gate |
