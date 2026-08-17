# Result

## Commit

```text
feat(meta): give the decisions the queries that make them usable

Thirty-five records with typed frontmatter and nothing that reads them
is a schema, not an answer. `cairn adr` is the reading half: which
decisions bind a path, what an edge says in both directions, what rests
on one claim, whether the graph is still well-formed, and the index
table the ADR README kept by hand.

Reverse edges stay computed. `refined_by` beside `refines` would be
wrong the first time somebody edited one of the two, so every record's
frontmatter now says the reverse is derived and names the command --
otherwise a reader who opens the file concludes that nothing points at
it. The task end of `derives_from` is read the same way, so a principle
still answers "what came out of this" without carrying a list that rots.

`adr check` joins `task check` in the pre-commit hook.

Closes F066
```

## Summary

A new read-only `adr` group over `doc/adr/` and `doc/principles/`, five
commands and one loader, plus the two comment lines every record now
carries. Nothing in the group writes: `--table` prints the ADR index to
stdout, and the one edit to the records was made by hand in this task.

The shape follows the roadmap group — a frozen model, a loader, query
modules split by concern, and a `cli.py` that renders text or `--json`.
The vocabularies come from `doc/adr/schema.yml` and `doc/areas.yml`
rather than from constants, so adding a field to the schema does not
need a code change to stop `check` calling it unknown.

Where to look first: `bin/cairn_lib/adr/globs.py` (the matcher, and why
neither `fnmatch` nor `PurePath.match` does this), `checking.py` (the
seven rule groups), and `bin/doc/adr.md` (what each command answers).

## Changes

### New — the group

| File | What it does now |
| --- | --- |
| `bin/cairn_lib/adr/__init__.py` | the package, and what the group is for |
| `bin/cairn_lib/adr/errors.py` | `AdrError(CairnError)`, reported like any group's |
| `bin/cairn_lib/adr/model.py` | `Record`, `Claim`, `Alternative`, `Reference`, `Unreadable`, `Vocabulary`, `Corpus` — frozen, indexed by id. Edges are a mapping keyed by edge kind, so a fifth kind in the schema is traversed without a field here |
| `bin/cairn_lib/adr/loading.py` | frontmatter → `Corpus`, keeping the frontmatter *text* (the derived-edges line is a comment) and the body (the claim scan reads it); the two vocabularies; the two file-name globs |
| `bin/cairn_lib/adr/globs.py` | `matches` for "does this glob cover this file", `overlaps` for "could these share one", both segment by segment |
| `bin/cairn_lib/adr/graph.py` | forward and reverse edges over the corpus, and the tasks whose `derives_from` names a record |
| `bin/cairn_lib/adr/claims.py` | `rests-on`: typed claim edges, and the prose scan for the same token, kept apart |
| `bin/cairn_lib/adr/checking.py` | seven rule groups, each finding naming the file that carries it |
| `bin/cairn_lib/adr/listing.py` | one line per record, and the ADR index table |
| `bin/cairn_lib/adr/cli.py` | `add_group`, the five parsers, and both renderings of each answer |

### New — documentation and tests

| File | What it does now |
| --- | --- |
| `bin/doc/adr.md` | the group's reference page: a command table, each command with its invocations, its output, its refusals and the exit codes |
| `bin/tests/test_adr.py` | 108 tests — the matcher, the loader, every `check` rule against a fixture that breaks exactly it, `graph` both ways, `rests-on` over both kinds of reference, the table, the five commands through the parser, and four backstops over this repository |

### Changed

| File | What changed |
| --- | --- |
| `bin/cairn_lib/cli.py` | `adr` in `GROUPS`; one import |
| `bin/cairn` | the group list, the usage block and the exit codes name `adr` |
| `bin/cairn_lib/roadmap/model.py`, `loading.py` | `Task.derives_from`, so the task end of that edge has a reader |
| `.githooks/pre-commit` | `task check`, then `adr check` |
| `bin/tests/test_toolbox.py` | `bin/doc/adr.md` in `REFERENCE_PAGES` |
| `doc/toolbox.md` | a section for the new question, a row per command, `for` and `graph` marked **agent** |
| `bin/README.md` | the group table, the structure tree, the planned tree (`audit` still planned), the hook, the exit codes and the backstop |
| `doc/adr/schema.yml` | `claim_suffix:` says what `#rN` on an edge means; `no_reverse_edges:` and the header name the commands |
| `doc/adr/00-RULES.md` | the four-edges block gains the claim suffix; "Reverse edges are never written" names `adr graph` and shows the comment every record carries |
| `doc/adr/README.md` | the hand-kept sentence becomes `bin/cairn adr list --table`, plus a pointer to `adr for` |
| `doc/principles/README.md` | the same pointer, and `adr graph P001` for the tasks |
| `CLAUDE.md` | § Decisions gains one line: `bin/cairn adr for <path>` |
| 31 decisions and 4 principles | two comment lines above `binds:`, and nothing else |

## Tests

```sh
python3 -m unittest discover -s bin/tests   # 488 tests, OK, nothing skipped
bin/cairn adr check                         # "no findings", exit 0
bin/cairn task check                        # "no findings", exit 0
bin/cairn roadmap status                    # exit 0, board unchanged
sh .githooks/pre-commit                     # exit 0 on a clean tree
```

The suite was 380 tests before this and is 488 now. Run by hand, each
answering:

```sh
bin/cairn adr for frontend/lib/notes         # 12 records
bin/cairn adr for doc/security.md backend/.../SyncController.kt
bin/cairn adr for frontend/lib               # 26 records: over-returns
bin/cairn adr graph ADR-0012                 # refined by 0018 and 0028
bin/cairn adr graph P001                     # 5 tasks derive from it
bin/cairn adr rests-on ADR-0001#r1           # empty, and says so
bin/cairn adr rests-on ADR-0001              # refused, listing r1 r2 r3
bin/cairn adr list --table                   # 31 rows
bin/cairn adr for frontend/lib/notes --json  # parses
```

Mechanical checks from the done gate:

```sh
grep -l "bin/cairn adr graph" doc/adr/[0-9][0-9][0-9][0-9]-*.md \
        doc/principles/P[0-9][0-9][0-9]-*.md | wc -l     # 35
grep -rn "write_text\|open(.*w\|mkdir\|git mv" bin/cairn_lib/adr/  # nothing
```

No Flutter and no Gradle: no application code is touched.

**The table diff does not come back empty**, and that is the finding
below rather than a failure of the gate.

## Documentation

Updated: `bin/doc/adr.md` (new), `doc/toolbox.md`, `bin/README.md`,
`bin/cairn`'s docstring, `doc/adr/schema.yml`, `doc/adr/00-RULES.md`,
`doc/adr/README.md`, `doc/principles/README.md`, `CLAUDE.md`.

Deliberately left alone:

```yaml
doc/adr/README.md's table:
  "Stale in six rows, see below. Rewriting it by machine is the one
   thing the plan's boundaries forbid, and the paste is the
   maintainer's."
doc/principles/README.md's table:
  "Hand-kept, as it was. `--table` renders the decisions, which is the
   index that grows; four principles are not a generation problem."
doc/design-notes/2026-08-17-agent-workflow.md:
  "Dated thinking. It records what was thought then and is not edited."
the record prose, rationale, alternatives, binds and every edge:
  "Untouched. Changing a record is a decision; this task reads."
```

## Follow-up

**The ADR index table is stale in six rows.** `adr list --table` and the
hand-kept table disagree, and the frontmatter is right in every case.
Three separate drifts:

```yaml
an abbreviated built_note:   [ADR-0015, ADR-0020, ADR-0021, ADR-0022]
partial rendered as "built": [ADR-0016, ADR-0020, ADR-0021]
a different title:           [ADR-0031]
```

The trailing clauses in the table are abbreviations of `built_note` —
*"sharing and rotation deferred"* for *"sharing and key rotation are
designed and deliberately not built"*. No renderer reproduces those.
Three rows say "built" where `built:` says `partial`, which is the older
two-state vocabulary surviving the migration that gave `built` three
values; the page's own prose still uses it. And ADR-0031's Decision cell
is a different sentence from the record's `title:`, which agrees with
its own `# ADR-0031:` heading.

The fix is one paste:

```sh
bin/cairn adr list --table
```

Two decisions come with it, and both are the maintainer's: whether the
page's prose should stop saying *built* / *not built* now that there are
three values, and whether ADR-0031's title or the index's sentence is
the one worth keeping.

**`rests-on` has no data in this corpus.** No claim reference has been
written yet, which is the honest state — `00-RULES.md` refuses an edge
no sentence in the record supports. The three `derives_from` edges F065
left to the maintainer (ADR-0002, ADR-0011, ADR-0024) are still open,
and any claim edge is the same kind of judgement.

**A large `--json` payload into `head` prints `error: Broken pipe`.**
`adr list --json` is the first command in this tool whose stdout exceeds
a pipe buffer, so `bin/cairn adr list --json | head` reaches the entry
point's `except OSError` and exits 1. The behaviour is the entry point's
and predates this group; the fix belongs in `cairn_lib/cli.py`, which
this task's plan does not open.

**`adr audit`** stays planned (`F067`), and `context` and `arch check`
stay planned (`F069`, `F070`). `bin/README.md`'s tree still names them.

## Friction

**The done gate contained a check that cannot pass.** The `diff` between
`list --table` and the hand-kept table was written as a mechanical
check, and the boundaries forbid making it pass. It is really an
*investigation* whose output is a finding — which the Risks section did
say, and the gate did not. A gate line that is expected to be non-empty
reads as a failing task until the two sections are read together.

**Two field shapes the plan filed as code turned out to be data.**
`min_items` (an empty `rationale` or `binds`) and `type: date` are both
declared in `schema.yml`, so the rules read them rather than restating
them. The plan's guess about which corners of the schema were prose was
pessimistic in a useful direction — nothing had to be hardcoded that the
plan had not already allowed for.

**The loader's error shape was decided by the checker's needs, not the
plan's.** `check` has to report a record whose frontmatter will not
parse, so the loader cannot raise on one. This is the kind of coupling
that a file-by-file plan does not surface: `loading.py` and
`checking.py` were listed as separate steps, and step 1 was written
before step 6 showed what it needed.
