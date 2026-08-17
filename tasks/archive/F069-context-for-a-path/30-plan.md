# Plan — F069 · One query for everything that governs a path

## Analysis

### What an agent reads today, and in what order

| Read | Answers | What it misses |
|---|---|---|
| `frontend/doc/architecture.md` → a scope file | how the component is built | says nothing about one path |
| `frontend/doc/slices/<id>/meta.yml` | the slice's ports and exceptions | only if the right slice was guessed |
| `bin/cairn adr for <path>` | the decisions and principles binding it | already a command, already exact |
| `*/things-that-bit-us.md` | the traps | found only by reading the file |
| nothing | which other task is in this code | not answerable at all today |

Three of the four are already data; two of them are already a command.
What is missing is the join, and the one input that is not data yet.

### What the four inputs look like

```yaml
slices:    frontend/doc/slices/<id>/meta.yml, backend/doc/slices/<id>/meta.yml
           loaded by bin/cairn_lib/arch/loading.py into Architecture
           owns:, may_depend_on: [slice, via, why], approved_exceptions:, doc:
records:   doc/adr/*.md, doc/principles/*.md
           loaded by bin/cairn_lib/adr/loading.py into Corpus
           Record.binding_globs(query) is the filter; adr/cli.py::_binding
           is the loop over it
traps:     prose in doc/architecture/things-that-bit-us.md and the two
           component files; four entries, no structure, no binding
tasks:     doc/roadmap/tasks/**/00-meta.yml, loaded by
           bin/cairn_lib/roadmap/loading.py; Task carries path, status,
           title — and nothing that says which code it touches
```

`adr/globs.py` already has both halves of the matching this needs:
`matches(glob, path)` for an exact file, `overlaps(glob, query)` for a
directory or a file that does not exist yet. `arch/checking.py` already
resolves "which slice owns this path" as `_deepest` and `_owned_by`, both
private and both exact-match only.

### The command tree already has a place for this

`bin/README.md` names `cairn context <path>` in the planned tree, argues
why it is the one bare verb — four nouns as inputs, none of them the
subject — and sets the boundary a second exception would have to pass. So
the shape is settled; this task fills it in.

### What is not decided anywhere yet

Two things, both settled with the maintainer during this preparation and
recorded here because nothing else in the repository holds them:

```yaml
trap format:  defined by this task, populated by D012
task match:   a text scan of the non-final task directories, not a field
```

## Implementation Strategy

Four inputs, three of them already loaded by an existing group. The work
splits into: give the fourth input a format, teach `arch` to read it, add
one query that joins all four, and point the reader at it.

**The trap format lands here; the entries land in D012.** A trap is a
heading in the document about its subject, followed by a fenced `yaml`
block carrying `binds:`:

````text
### AppBar applies surfaceTint at elevation 3

```yaml
trap:
  binds:
    - frontend/lib/core/theme/**
```

A shared colour role is not a shared colour: Material tints the bar and
not the body behind it.
````

The heading is the title, the prose after the block is the body, and the
heading's anchor is where `context` sends the reader. One home, so the
binding and the prose cannot drift apart — the argument
`doc/architecture/slices/schema.yml` already makes for keeping `meta.yml`
beside its page. The `trap:` key is what marks the block: a fenced `yaml`
block in a document is otherwise just an example.

Over today's corpus the section answers `none bind this path`, which is
the honest state and not a defect — the same shape `adr rests-on` is in
until a claim reference is written.

Rejected on the way:

```yaml
an HTML comment:        invisible in the rendered page, so a reader
                        editing the prose never sees the binding go stale
a traps.yml sidecar:    fields and prose in two files that point at each
                        other, which is what the slice schema rejects
one file per trap:      an ADR-shaped record for two sentences, and it is
                        no longer beside its subject
defer the format to D012: leaves this command shipping three quarters of
                        its own acceptance criteria, and leaves D012
                        blocked on exactly this question
```

**Traps are checked by `arch check`, not by a group of their own.** They
are architecture records with `binds:` globs, `arch check` already joins
globs against tracked files, and riding along puts them in the pre-commit
hook before D012 writes the first one. One rule is worth naming here: a
`trap:` block in a markdown file **outside** the scanned roots is a
finding, not a silent miss — a trap nothing surfaces is the failure this
whole task is about.

**Which tasks touch a path is a scan, not a field.** Every non-final task
directory's `10-description.md` and `30-plan.md` are read, path-like
tokens are pulled out, and each is matched against the query with the same
`overlaps`. It needs no backfill across 53 directories, it is honest
today, and it over-returns rather than misses (P001). A `touches:` field
was rejected: it would be empty for every task written before it, which is
all of them, and only as true as the last edit.

**`context` owns no data and no loader.** It calls `load_corpus`,
`load_architecture`, `load_roadmap` and the two new readers, and renders.
Anything it needs that a group could answer is lifted into that group
rather than written twice: the record filter becomes `Corpus.binding()`,
called by both `adr for` and `context`; slice ownership becomes
`Architecture.owning()` and `Architecture.overlapping()`, with
`arch/checking.py` refactored onto them; the task scan lives in
`roadmap/touching.py`, because which tasks exist is the roadmap's
question.

**The output names what to open.** Ports are printed as their globs
without their `why`, records as id/area/status/title, traps and tasks as a
line each, then the slice's and the traps' pages under `read next`. A
second rendering behind `--full` was rejected: it makes the agent choose a
density before it knows what is there.

```text
frontend/lib/notes/presentation/notes_list.dart

slice      frontend/notes  Notes, documents, labels, the
                           editor, the list and the trash
may reach  core      frontend/lib/core/**
           database  frontend/lib/database/app_database.dart
           auth      frontend/lib/auth/presentation/**
           settings  frontend/lib/settings/domain/**, +1
           sync      frontend/lib/sync/domain/**, +2
exceptions 1  settings/data/device_preferences.dart
              from notes/presentation/trash/trash_cubit.dart
binds      ADR-0009  client  accepted  No router until needed
           ADR-0031  client  accepted  The notes list computes
                                       its own layout
traps      none bind this path
tasks      F055  backlog  Persist the notes order
read next  frontend/doc/slices/notes/notes.md
           frontend/doc/architecture/notes-list.md
```

Three answers that are answers rather than emptiness, each printed as a
line rather than an omission:

```yaml
no slice owns it:        "slice  none — no slice of the frontend registry
                          owns this path"   (arch check calls this a
                          coverage finding; context only reports it)
outside every registry:  "slice  outside every registry — doc/ is not a
                          component root"   (records and traps still print)
nothing matches at all:  every section prints its own "none", so the
                         answer is readable rather than blank
```

`--json` mirrors the sections and adds `matched` — the globs and the text
tokens that brought each entry in — the way `adr for --json` does, so a
caller can see why something was returned.

## Files to Modify

### New

| Path | Why |
|---|---|
| `doc/architecture/traps/schema.yml` | the trap format: the fenced block, `binds:`, the scanned roots and their exclusions, the filter for what is a trap at all, and what was rejected |
| `bin/cairn_lib/arch/traps.py` | scan tracked markdown for `trap:` blocks; heading, anchor, body, `binds` |
| `bin/cairn_lib/context/__init__.py` | the group's exports |
| `bin/cairn_lib/context/answer.py` | one queried path → slice, records, traps, tasks, read-next |
| `bin/cairn_lib/context/rendering.py` | the compact block above, and the JSON payload |
| `bin/cairn_lib/context/cli.py` | `add_group()`, the positional paths, `--json` |
| `bin/cairn_lib/roadmap/touching.py` | non-final tasks whose text names a path |
| `bin/doc/context.md` | the reference page the toolbox row points at |
| `bin/tests/test_context.py` | the query's own tests |

### Changed

| Path | What changes |
|---|---|
| `bin/cairn` | the usage block gains `cairn context <path>... [--json]` |
| `bin/cairn_lib/cli.py` | one import, one entry in `GROUPS`, and a line in the docstring saying `context` owns no data |
| `bin/cairn_lib/adr/model.py` | `Corpus.binding(query)` — the loop `adr/cli.py::_binding` runs today |
| `bin/cairn_lib/adr/cli.py` | `_binding` calls the model instead of holding the loop |
| `bin/cairn_lib/arch/model.py` | `Trap`; `Architecture.traps`, `.owning(path)`, `.overlapping(path)` |
| `bin/cairn_lib/arch/loading.py` | load the traps into `Architecture` |
| `bin/cairn_lib/arch/checking.py` | a `traps` rule group; `_deepest`/`_owned_by` onto the model's queries |
| `bin/doc/arch.md` | the `traps` row in the rule table, and what the group now reads |
| `bin/README.md` | `context` moves from the planned tree to what exists; `context/` in the Structure tree |
| `doc/toolbox.md` | a new question at the top of the governance group, and the row for `bin/cairn context` |
| `doc/architecture.md` | one row pointing at the trap format |
| `doc/roadmap/skills/task-execute.md` | `bin/cairn context <path>...` as the first line of *What to read* |
| `CLAUDE.md` | one line under *Start here* |
| `bin/tests/test_arch.py` | fixtures for each trap rule, and the repo backstops |
| `bin/tests/test_toolbox.py` | what a bare-verb group is: it carries a `bin/cairn <group>` row, and the token after it is an argument rather than a command. Found during execution — both halves of that backstop read the tree as groups holding commands, so `context` would have failed the backward check while the forward one never asked for a row |
| `D012-refile-things-that-bit-us/00-meta.yml` | `depends_on:` gains `F069` — the format it was waiting for lands here |

## Task Checklist

1. Write `doc/architecture/traps/schema.yml`: the fenced-block format,
   `binds` as the only key, title-from-heading and body-until-the-next-
   heading, the scanned roots (`doc/`, `frontend/doc/`, `backend/doc/`,
   `bin/doc/`) and the two exclusions (`doc/roadmap/tasks/**`,
   `doc/design-notes/**`, each with its reason), the filter *would someone
   who does not know this write wrong code?*, and what was rejected — a
   trap id, a sidecar file, an HTML comment.
2. `arch`: `Trap` on the model, the scanner in `traps.py`, the traps on
   `Architecture`, and `owning`/`overlapping` as public queries with
   `checking.py` refactored onto them.
3. `arch check`: the `traps` group — a block that will not parse, a
   missing or empty `binds`, an unknown key, a glob matching no tracked
   file, a block with no heading above it, a block in a markdown file
   outside the scanned roots. Extend `bin/doc/arch.md` with the row and
   the reason traps live in this check.
4. `Corpus.binding()` on the adr model, with `adr for` calling it. Its
   output must not change: the existing tests are the guard.
5. `roadmap/touching.py`: the non-final statuses, the two files read per
   task, the token extraction, and the match. Report the token that
   matched, so `--json` can say why a task came back.
6. `bin/cairn_lib/context/`: assemble the answer per path, render the
   compact block, render the JSON. Register the group in `cli.py` and add
   the usage line to `bin/cairn`.
7. `bin/tests/test_context.py`: a path in a slice, a directory, several
   paths at once, both registries, a path no slice owns, a path outside
   every registry, a path that does not exist, `--json` against the human
   output, and one run over this repository that finds the notes slice.
8. Trap fixtures in `test_arch.py`, plus the backstops: `arch check` over
   this repository finds nothing, and every trap it holds binds a tracked
   path.
9. Documentation: `bin/doc/context.md`, the toolbox question and row,
   `bin/README.md` (both places), the `doc/architecture.md` row, and the
   `CLAUDE.md` line.
10. `task-execute.md`: `bin/cairn context <path>...` as the first thing
    read, replacing nothing — the task files stay where they are.
11. Add `F069` to D012's `depends_on:`, and nothing else in that file.
12. Run the done gate; write `50-result.md`.

## Boundaries

- **Write no trap.** No entry is added, moved, re-worded or dropped in
  `doc/architecture/things-that-bit-us.md` or either component's file.
  Applying the filter per entry is D012's judgement, and doing it here
  would take the decision away from the task that owns it.
- **Change no slice.** No `meta.yml` under `frontend/doc/slices/` or
  `backend/doc/slices/` is edited — not `owns`, not `may_depend_on`, not
  an exception. `context` reads that registry; F068 wrote it.
- **Read no imports.** `context` prints `may reach` from the registry and
  must never suggest the code was checked against it. The scan is F070.
- **Write nothing, anywhere.** No cache, no index file, no generated page,
  no `--output`. `adr` and `arch` write nothing and this is why they can
  be trusted; `context` joins them and inherits the property.
- **Do not change `adr for`'s output or its glob semantics.**
  `Corpus.binding()` is a lift, not a rewrite: the existing `test_adr.py`
  expectations stand unchanged. Two matchers, or two ideas of what
  over-returning means, is the drift `arch` avoided by reusing
  `adr/globs.py`.
- **`adr for` must not start loading the roadmap.** It and `adr check` are
  the two that run often; `context` pays for the roadmap because it asks a
  roadmap question, and `adr/cli.py::_load` stays as it is.
- **No `touches:` field.** Neither `00-meta.yml` nor
  `doc/roadmap/schema.yml` gains one. The scan was chosen over the field
  in preparation.
- **No ranking and no truncation.** Every match is printed. A `+1` in a
  port list counts the remaining globs and the `--json` payload carries
  them all; nothing else is elided (P001).
- **No second bare verb**, and no `context` subcommand. The tree's
  exception is `context` itself, on the terms `bin/README.md` sets.
- **One field in one other task.** D012's `depends_on:` is the only edit
  outside this task directory and `bin/`, `doc/`, `CLAUDE.md`.
- **No source file under `frontend/` or `backend/` is touched** beyond
  their `doc/` trees, and nothing under `frontend/doc/slices/` or
  `backend/doc/slices/` at all.

## Definition of done

```sh
python3 -m unittest discover -s bin/tests     # all green

bin/cairn context frontend/lib/notes/presentation/notes_list.dart
# slice, ports, exceptions, binds, traps, tasks, read next — the block above

bin/cairn context frontend/lib \
  backend/src/main/kotlin/com/keepclone/backend/sync \
  doc/security.md nowhere/at/all.txt
# four sections: a directory, the other registry, outside every registry,
# and a path that exists nowhere — each answering rather than blank

bin/cairn context frontend/lib/notes --json | python3 -m json.tool >/dev/null
bin/cairn arch check          # no findings
bin/cairn adr check           # no findings
bin/cairn task check          # no findings
bin/cairn adr for frontend/lib/notes   # unchanged from before the lift

time bin/cairn context frontend/lib/notes/presentation/notes_list.dart
# under 1s: roadmap 0.37s + adr 0.25s + arch 0.20s measured separately

grep -rn "trap:" doc/architecture/things-that-bit-us.md \
  frontend/doc/architecture/things-that-bit-us.md \
  backend/doc/architecture/things-that-bit-us.md    # returns nothing
```

## Risks

| Risk | What shows it |
|---|---|
| The reference page documenting the format registers itself as a trap — a fenced `yaml` example inside `bin/doc/context.md` or the schema's prose is indistinguishable from a real block | `bin/cairn context bin/` names a trap nobody wrote. Write every example in a ` ```text ` fence, and let the "outside the scanned roots" rule catch the rest |
| The task scan over-returns on a plan quoting a broad glob, so a busy path lists more tasks than everything else together | The `tasks` block is longer than the rest of the answer. Acceptable under P001 — it costs a read — but `--json` must name the matched token so a reader can dismiss it in one look |
| Four loads in one command make the first read slow enough that agents skip it | The timing line in the gate. The roadmap load is the expensive half and is not optional: "which tasks touch this" is a criterion |
| `may reach` is read as "these imports are correct" | Nothing in the output claims it. The word is `may`, and `bin/doc/context.md` says the scan is F070 |
| The trap section answers `none` for every path until D012 lands, and reads as a broken feature | The gate's `grep` and the reference page both state it: the format ships here, the entries in D012 |
| Lifting `_binding` quietly changes what `adr for` returns | `test_adr.py` runs unchanged, and the gate diffs the command by eye |
