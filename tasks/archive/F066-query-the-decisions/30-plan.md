# Plan

## Analysis

### What exists

`F065` left 35 records with typed frontmatter and nothing that reads
them.

```yaml
doc/adr/[0-9][0-9][0-9][0-9]-<slug>.md:   31 decisions
doc/principles/P[0-9][0-9][0-9]-<slug>.md: 4 principles
doc/adr/schema.yml:    the record format, both kinds
doc/adr/00-RULES.md:   how a record is edited, and the four edges
doc/areas.yml:         the seven `area` values
```

Measured over the corpus as it stands:

```yaml
records:  35
edges:    refines 25, depends_on 12, derives_from 4, supersedes 1
dangling: none
claims:   129, none referenced by anything
binds:    82 distinct globs, 1 to 6 per record
```

Field order is the same in every record — `id, kind, title, area, status,
[built], decided, rationale, alternatives, [edges], binds, [detail]` — so
"directly above `binds:`" is a placement that exists in all 35 files.

### The tool it goes into

`bin/cairn` dispatches to groups; `bin/cairn_lib/cli.py` knows a list of
`GROUPS` and nothing about any command. A group is one module exposing
`add_group(groups)`, and it loads what it reads itself
(`bin/README.md`, "Structure"). `bin/README.md` already records the
planned tree, `cairn adr for | graph | check | audit`, so the shape is
not being invented here.

The roadmap group is the model to follow: `loading.py` reads YAML into a
frozen model, `model.py` holds it, the query modules are separate, and
`cli.py` renders human text or `--json` (`roadmap next`).

Two conventions carry over. Findings are an answer, not a failure —
`task check` returns `2` and says so. And a backstop test runs the real
check over this repository, because a hook misses `--no-verify` and every
clone where it was never installed (`bin/README.md`, "Tests").

### What nothing answers today

```yaml
"which decisions bind frontend/lib/notes/":  read 35 files, or guess
"what depends on ADR-0012":                  grep, and trust it
"what rests on the 590 ms measurement":      nothing; the reference has
                                             no place to be written
"is the graph still well-formed":            a scratch script that was
                                             deliberately not committed
                                             (F065, "the checker is
                                             F066's")
"the README index table":                    hand-kept, two edits per
                                             new record
```

### The roadmap end of `derives_from`

`doc/adr/00-RULES.md` says a principle names no tasks, because the task
carries `derives_from: [P00N]`. Eleven task metas do. The roadmap
`Task` model does not read the field — `doc/roadmap/schema.yml` declares
it and `bin/cairn_lib/roadmap/model.py` never picked it up — so the
reverse edge has no reader on either side.

---

## Implementation Strategy

A new `adr` group, five read-only commands, one loader.

```text
cairn adr for <path>...    which records bind these paths
cairn adr graph <id>       forward and reverse edges, records and tasks
cairn adr rests-on <ref>   what references this claim
cairn adr check            is the graph well-formed
cairn adr list [--table]   the records, and the index table
```

Every command takes `--json`. Every command reads; none writes.

### Decisions taken with the maintainer in preparation

```yaml
claim_references:
  "Both. schema.yml's edge values gain an optional `#rN` suffix -- a
   record may rest on one claim or on the whole record -- and `rests-on`
   also scans record prose for the same token. The output separates the
   typed half from the prose half."

tasks_in_graph:
  "Yes. `adr graph P001` also lists the task metas whose `derives_from`
   names it. The adr group loads the roadmap for that one command, and
   `derives_from` is added to the roadmap Task model."

the_index_table:
  "`adr list --table` prints it to stdout. Nothing writes doc/adr/
   README.md; the maintainer pastes. This is what F065 promised without
   breaking `Nothing writes.`"

the_derived_line:
  "A YAML comment in the frontmatter, directly above `binds:`, naming
   the record's own id. `check` reports a record missing it."

the_commit_hook:
  ".githooks/pre-commit runs `task check` and then `adr check`."
```

### Glob matching, and why there are two functions

`binds` globs are segment-aware: `frontend/lib/*/domain/*_record_handler.
dart` must not let `*` cross a `/`, while `backend/src/main/kotlin/com/
keepclone/backend/**` must. Neither `fnmatch` (where `*` crosses `/`) nor
`PurePath.match` (which anchors from the right) does this, so
`bin/cairn_lib/adr/globs.py` translates a glob segment by segment.

Two questions, two functions:

```yaml
matches(glob, path):
  "Does this glob cover this exact file? Used by `check`, where a glob
   matching no tracked path is an error."

overlaps(glob, query):
  "Could this glob and this query path share a file? Used by `for`,
   where the query is routinely a directory -- or a file that does not
   exist yet, because the agent is about to write it."
```

`overlaps` is the recursive walk over segments:

```text
no glob segments left    -> overlap only if the query is exhausted too
glob segment is **       -> overlap
no query segments left   -> overlap    (the query is a directory above
                                        what the glob binds)
segments disagree        -> no overlap
otherwise                -> recurse on the tails
```

It over-returns — `for frontend/lib` names every record binding anything
under `frontend/lib/`, and a mid-glob `**` short-circuits to true. That
is the safe direction under
[P001](../../principles/P001-tool-narrows-agent-argues.md): a filter that
returns too much costs a read, one that returns too little is a silent
wrong answer.

### `check` reads its vocabulary from `schema.yml`

The field names, the `allowed:` enums, the claim field list, the claim
kinds and the four edge kinds are already data in `doc/adr/schema.yml`,
and `doc/areas.yml` carries the `area` values. `check` reads both rather
than restating them, so adding a field to the schema does not need a code
change to stop `check` calling it unknown.

What stays in code is the part the schema cannot express: cycle
detection, id-against-filename, kind-against-directory, a glob that
matches no tracked path, a `detail` path that is not there, the
supersede pair, and the derived-edges comment. Where a corner of the
schema turns out to be prose rather than data, that one constant is
hardcoded and `40-log.md` says which.

The file-name globs are a constant with a comment pointing at
`repository.*.filename_pattern`: `<NNNN>-<slug>.md` is a description, not
a glob. `[0-9][0-9][0-9][0-9]-*.md` also keeps `00-RULES.md` out of the
corpus, which is the friction `F065` recorded.

### What is not built here

`rests-on` returns nothing over today's corpus, because no claim
reference has been written yet. That is expected and it is not a reason
to write some: `F065` left three `derives_from` edges to the maintainer
on purpose, and inventing claim edges to give a command data would be
exactly the unauditable backfill `00-RULES.md` refuses. The command is
covered by fixtures, and the corpus stays as it is.

### Shapes rejected

```yaml
one_module_per_command:
  "The queries share a loader, a model and the glob matcher. The roadmap
   group splits by concern rather than by command, and this follows it."

expanding_globs_against_tracked_files_in_for:
  "Exact, and wrong for the main case: an agent asks about a file it is
   about to create. Tracked files stay `check`'s input, where the
   question really is 'does this glob match anything that exists'."

a_records_cache_or_index_file:
  "35 files parse in milliseconds. A cache is a second thing to be
   stale, and P004 already rejected storage for this corpus."

generating_doc/adr/README.md:
  "Breaks `Nothing writes.` and makes a documentation file a build
   artefact. Printing the table costs the maintainer one paste and keeps
   the file hand-owned."

loading_the_roadmap_for_every_command:
  "Only `graph` needs it. 111 task metas are not free, and `for` and
   `check` are the two that will run often."
```

---

## Files to Modify

### New — the group

| File | Why |
| --- | --- |
| `bin/cairn_lib/adr/__init__.py` | the package, with the group's one-paragraph docstring |
| `bin/cairn_lib/adr/errors.py` | `AdrError(CairnError)`, so the top level reports it like any other group |
| `bin/cairn_lib/adr/model.py` | `Record`, `Claim`, `Alternative`, `Reference` (a record id and an optional claim id), `Corpus` — frozen, read-only, indexed by id |
| `bin/cairn_lib/adr/loading.py` | frontmatter → `Corpus`; the two file-name globs; the schema and area vocabularies |
| `bin/cairn_lib/adr/globs.py` | `matches` and `overlaps`, segment by segment |
| `bin/cairn_lib/adr/graph.py` | forward and reverse edges over the corpus, and the task edges from the roadmap |
| `bin/cairn_lib/adr/claims.py` | `rests-on`: typed edge references, and the prose scan for the same token |
| `bin/cairn_lib/adr/checking.py` | the rules, each returning findings that name the file and what to do |
| `bin/cairn_lib/adr/listing.py` | one line per record, and the `README.md` index table |
| `bin/cairn_lib/adr/cli.py` | `add_group`, the five parsers, and both renderings of each answer |

### New — documentation and tests

| File | Why |
| --- | --- |
| `bin/doc/adr.md` | the group's reference page, in the shape of `bin/doc/roadmap.md`: a command table, each command with its invocations, its output and its exit codes |
| `bin/tests/test_adr.py` | the group's tests, and the backstop that runs `check` over this repository |

### Changed

| File | Why |
| --- | --- |
| `bin/cairn_lib/cli.py` | `adr` in `GROUPS`; one import |
| `bin/cairn` | the module docstring's usage block and group list gain `adr` |
| `bin/cairn_lib/roadmap/model.py` | `Task.derives_from`, so the task end of the edge has a reader |
| `bin/cairn_lib/roadmap/loading.py` | `_build_task` reads that field |
| `.githooks/pre-commit` | runs `adr check` after `task check` |
| `bin/tests/test_toolbox.py` | `bin/doc/adr.md` in `REFERENCE_PAGES` |
| `doc/toolbox.md` | a section for the new question — "What governs this file, and what does this decision rest on?" — with a row per command, marked **agent** where it is one |
| `bin/README.md` | the group table, the structure tree, the planned command tree (`audit` still planned), and `adr check` under the exit codes |
| `doc/adr/schema.yml` | the edge values take an optional `#rN`; one sentence saying what the suffix means, and that `F066` reads it |
| `doc/adr/00-RULES.md` | the four-edges block gains the claim suffix; "Reverse edges are never written" names the command that computes them and the comment line every record now carries |
| `doc/adr/README.md` | the "hand-kept until `F066` generates it" sentence becomes `bin/cairn adr list --table` |
| `doc/principles/README.md` | the same pointer, if it carries the same promise |
| `CLAUDE.md` | § "Decisions (ADRs)" gains one line: `bin/cairn adr for <path>` says which decisions bind a path |
| `doc/adr/[0-9][0-9][0-9][0-9]-*.md`, `doc/principles/P[0-9][0-9][0-9]-*.md` | the two comment lines above `binds:`, 35 files |

---

## Task Checklist

1. **The model and the loader.** `model.py` and `loading.py`: read both
   directories with the two file-name globs, split the frontmatter, parse
   it, and build a frozen `Corpus` keyed by id. A `Reference` parses
   `ADR-0001` and `ADR-0001#r1` alike; the suffix is optional everywhere.
   Read `doc/adr/schema.yml` and `doc/areas.yml` for the vocabularies at
   the same time.
2. **`globs.py`.** `matches` and `overlaps`, with the segment translation
   (`*` → `[^/]*`, `?` → `[^/]`, `**` → any remainder).
3. **`adr for`.** One section per queried path, each naming the matching
   records with their area, status and title, and saying "no record
   binds" where nothing does. Exit `0` either way. `--json`.
4. **`adr graph`.** Forward edges from the record, reverse edges computed
   over the corpus, and the tasks whose `derives_from` names it — which
   needs `Task.derives_from` in the roadmap model first. The roadmap is
   loaded only by this command.
5. **`adr rests-on`.** Take `<id>#<claim>`; report the claim's kind, its
   text and its `evidence`, then the records referencing it by edge and
   the records referencing it in prose, kept apart. A reference without
   `#rN` is refused with the record's claim ids in the message; a claim
   id the record does not have is refused too. Update `doc/adr/schema.yml`
   in the same step, since the pattern it declares is what makes a typed
   claim edge legal.
6. **`adr check`.** The rules, in one pass:

   ```yaml
   file:      frontmatter missing or unparsable; id disagrees with the
              filename; kind disagrees with the directory
   fields:    a required field missing; an unknown field; an enum value
              outside schema.yml; an area outside doc/areas.yml; `built`
              missing on a decision or present on a principle; `partial`
              with no `built_note`; a rationale or binds list that is
              empty; a date that does not parse
   claims:    a duplicate or missing claim id; an id outside `r<N>`; a
              kind outside the three; a `preference` with no owner
   edges:     naming a record that does not exist; naming the record
              itself; naming a claim the target record has not got; a
              cycle, reported as the path around it
   supersede: `superseded` on a record nothing supersedes; `accepted` on
              one something does; a superseded record still referenced by
              an accepted one
   paths:     a `binds` glob matching no tracked file; a `detail` path
              that is not there
   derived:   a record whose frontmatter has lost the comment naming
              `bin/cairn adr graph <id>`
   ```

   Findings print one per line with the file that carries them and exit
   `2`; nothing found prints `no findings` and exits `0`. `--json`.
7. **`adr list`.** One line per record by default; `--table` renders the
   `doc/adr/README.md` table from the frontmatter — number, linked title,
   area capitalised as the page does, and the Status column that joins
   `status` and `built` with the `built_note` as a trailing clause.
   Decisions only in the table, since that is what the page indexes.
   `--json`.
8. **The comment line, 35 files.** Directly above `binds:`:

   ```yaml
   # Reverse edges are derived, never written:
   #   bin/cairn adr graph ADR-0018
   ```

   Then run `check` and see rule `derived` pass.
9. **The hook.** `.githooks/pre-commit` runs both checks, `task check`
   first. It is a `sh` script: `bin/cairn task check || exit 1` then
   `exec bin/cairn adr check`.
10. **Documentation.** `bin/doc/adr.md` written in the shape of
    `bin/doc/roadmap.md`; `doc/toolbox.md` gains its section and
    `test_toolbox.py` its reference page; `bin/README.md` gains the
    group, the tree, the structure and the exit code; the two record
    indexes and `doc/adr/00-RULES.md` point at the commands; `CLAUDE.md`
    gains its one line.
11. **Tests.** `bin/tests/test_adr.py`: the glob matcher against the real
    82 globs and against the cases that would break `fnmatch`; the loader
    against a temporary corpus; every `check` rule with a fixture that
    breaks exactly it; `graph` forward, reverse and with tasks;
    `rests-on` over both kinds of reference; `list --table` against a
    known record. Plus the backstop — `check` over this repository finds
    nothing — and the parser-tree rows in `test_toolbox.py`.

---

## Boundaries

**Do not write a record, ever.** No command in this group edits
`doc/adr/` or `doc/principles/`, and `--table` prints to stdout. The one
change to the record files is step 8's comment, made by hand in this
task, and it touches nothing else in any file.

**Do not write claim edges into the corpus.** `rests-on` returning
nothing today is the honest state. `F065` left `derives_from` on
ADR-0002, ADR-0011 and ADR-0024 to the maintainer, and
`doc/adr/00-RULES.md` refuses an edge no sentence in the record supports.
Fixtures give the command its test data.

**Do not touch the record prose, `rationale`, `alternatives`, `binds` or
any existing edge.** If `check` reports a real defect in the corpus, it
is a finding for `50-result.md` — not a fix inside this task, because
changing a record is a decision and this task is a reader.

**Do not rewrite `doc/adr/README.md`'s table by machine.** Its
explanatory sentence changes. If `list --table` disagrees with the
hand-kept table, find out which is wrong before touching either, and say
so in the log.

**Do not implement `adr audit`.** It is `F067`, it needs a model, and it
has open questions of its own. The planned tree in `bin/README.md` keeps
naming it as planned.

**Do not implement `cairn context` or `arch check`** — `F069` and `F070`.
`context` will call into this group; that is its task's problem, and no
shape here should be bent to guess at it.

**Do not change the roadmap group beyond `derives_from` on the `Task`
model and its loader.** Not ranking, not `status`, not `overview`'s CSV
columns, not the JSON payload of `roadmap next`.

**Do not add a dependency.** PyYAML and the standard library, as the
rest of `bin/` does. No `pathspec`, no `globmatch`.

**Do not add an `area` value or change `doc/areas.yml`.** Only the
maintainer does (`00-RULES.md`).

**Do not touch `frontend/` or `backend/`.** No application code is in
scope; `binds` globs are read as strings and matched against what git
tracks.

---

## Definition of done

From the repository root:

```sh
python3 -m unittest discover -s bin/tests    # all green, nothing skipped
bin/cairn adr check                          # "no findings", exit 0
bin/cairn task check                         # "no findings", exit 0
bin/cairn roadmap status                     # exit 0, board unchanged
```

The commands answer:

```sh
bin/cairn adr for frontend/lib/notes         # names the records binding it
bin/cairn adr for doc/security.md backend/src/main/kotlin/com/keepclone/backend/sync/SyncController.kt
bin/cairn adr for frontend/lib               # over-returns, does not miss
bin/cairn adr graph ADR-0012                 # refines/depends_on both ways
bin/cairn adr graph P001                     # names the tasks deriving from it
bin/cairn adr rests-on ADR-0001#r1           # empty, and says so
bin/cairn adr rests-on ADR-0001              # refused, listing r1 r2 r3
bin/cairn adr list --table                   # the index table
bin/cairn adr for frontend/lib/notes --json  # parses
```

Mechanical checks:

```sh
# the printed table agrees with the hand-kept one
diff <(bin/cairn adr list --table) \
     <(sed -n '/^| # | Decision/,/^$/p' doc/adr/README.md)

# every record carries the derived-edges comment: 35
grep -l "bin/cairn adr graph" doc/adr/[0-9][0-9][0-9][0-9]-*.md \
        doc/principles/P[0-9][0-9][0-9]-*.md | wc -l

# the hook runs both
sh .githooks/pre-commit; echo $?            # 0 on a clean tree

# nothing in the group writes
grep -rn "write_text\|open(.*[\"']w\|mkdir\|git mv" bin/cairn_lib/adr/   # nothing
```

No Flutter and no Gradle: this task changes no application code, and
`frontend/` and `backend/` are untouched.

---

## Risks

```yaml
the_matcher_under-returns:
  what: "A `binds` glob that `overlaps` misses is a decision an agent
         never sees -- the exact failure this task exists to prevent."
  shows: "The test that runs all 82 real globs against paths taken from
          the files git tracks, and asserts every glob overlaps the
          directory above what it binds."

the_table_disagrees:
  what: "`list --table` and the hand-kept table differ, and it is not
         obvious which is right."
  shows: "The diff in the done gate. Investigate before editing either;
          a frontmatter field that is wrong is a finding, not a
          formatting bug."

the_hook_blocks_unrelated_commits:
  what: "A record mid-edit now refuses every commit, not only one that
         touches doc/adr/."
  shows: "It is the same trade `task check` already makes, and the
          message names the file and the rule. `--no-verify` is the
          escape, as it is today."

graph_pays_for_the_roadmap:
  what: "111 task metas parsed to answer one question about one record."
  shows: "Only `graph` loads it. If it is slow enough to notice, the
          load moves behind the point where the record is known to have
          `derives_from` dependents -- which is a change inside one
          function."

check_reads_a_schema_that_is_half_prose:
  what: "`schema.yml` is written for a reader; a field's shape may not
         be recoverable as data."
  shows: "It surfaces while step 6 is written. The fallback is a
          hardcoded constant for that one corner, named in `40-log.md`,
          not a rewrite of `schema.yml` -- the schema's audience is the
          agent that writes a record."

the_corpus_fails_its_own_check:
  what: "`check` finds a real defect in one of the 35 records."
  shows: "The gate. It is reported in `50-result.md` and left unfixed:
          changing a record is a decision, and this task reads."
```
