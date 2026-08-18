# Result

## Commit

```text
feat(meta): make architectural drift a failing check

`may_depend_on` was a rule only a reviewer enforced. `arch check` now
reads every import under frontend/lib and backend/src/main, resolves it
to the slice that owns it, and refuses a commit that crosses a boundary
no via covers and no approved_exception excuses.

The other direction rides along at a lower weight: a record naming
something that is not there is an error, a port nothing goes through is
a notice that prints and leaves the exit code alone. `arch usage` is the
same scan counted rather than judged — how many imports each edge and
each via carries, which is what says whether forbidding one would cost a
line or thirty.

It was turned on clean. 197 cross-slice imports on the client and 13 on
the server, no violation beyond the two recorded exceptions, so
approved_exceptions stays the only baseline there is.

Closes F070
```

## Summary

`bin/cairn arch check` gains two rule groups and a severity; the group
gains a scanner, a port module and a second command.

```yaml
imports:  an import crossing a boundary may_depend_on does not permit,
          reported on the line that writes it            error, exit 2
unused:   an approved_exceptions entry no import matches  error, exit 2
          a via or an edge no import goes through         notice, exit 0
usage:    per edge and per via, how many imports go through it and
          which files write them; --json carries the same
```

Over this repository the check reports nothing and raises no notice, and
`usage` reports 34 edges, 55 vias and 208 imports through them with none
at zero. No source file changed: turning the check on needed no repair
and no baseline.

A reviewer's shortest path through the diff is `ports.py` (what a port
names), then `imports.py` (what an import names), then the two new rule
groups in `checking.py`. The rest is the rendering and the pages that
stopped deferring.

## Changes

| File | What it now does |
|---|---|
| `bin/cairn_lib/arch/ports.py` *(new)* | resolves a `via`, an exception's `import` and an import statement — one resolver for all three. `Surface` is one slice's ports resolved once, and answers which of them cover a crossing |
| `bin/cairn_lib/arch/imports.py` *(new)* | the scan: every tracked `.dart` under `frontend/lib` and `.kt` under `backend/src/main`, read for the imports that leave their own slice. Language follows the extension; the `package:` prefix is derived from the `pubspec.yaml` beside a `lib` root |
| `bin/cairn_lib/arch/model.py` | `Crossing` — file, line, registry, source and target slice, what was written and what it resolved to |
| `bin/cairn_lib/arch/checking.py` | `Finding.severity` and `errors()`; the `imports` and `unused` groups over one join computed per slice; the port resolver now delegates to `ports.py` |
| `bin/cairn_lib/arch/cli.py` | exit code from the errors alone, `severity` in the JSON, and the `usage` subcommand with both renderings built from one document |
| `bin/tests/test_arch.py` | `CheckImportRulesTest`, `CheckUnusedRulesTest`, `CrossingTest`, `SeverityTest`; five existing fixtures now carry the import they claim; three backstops over this repository |
| `bin/doc/arch.md` | the two groups in the rule table, the severity split, what the scan reads and what it still cannot see, why it started clean, the `arch usage` section, and the structure list |
| `doc/toolbox.md` | the `arch check` row names the import comparison; a `bin/cairn arch usage` row |
| `doc/architecture/slices/schema.yml` | an `imports:` section stating the rule, what each weight reports, and that `approved_exceptions` is the only baseline. The `rejected: imports:` block is gone |
| `doc/architecture/slices/README.md`, `frontend/doc/slices/README.md`, `backend/doc/slices/README.md`, `backend/doc/slices/sync/sync.md`, `bin/doc/context.md` | state what the commands do instead of deferring to this task; the backend registry's "cannot see" list gains the KDoc-reference limit |
| `frontend/doc/slices/notes/meta.yml`, `frontend/doc/slices/sync/meta.yml` | each exception's `why` names the repair it is waiting on rather than the task that would decide |

## Tests

```sh
python3 -m unittest discover -s bin/tests      # 616 tests, OK
bin/cairn arch check                           # "no findings", exit 0
bin/cairn arch check --json                    # valid JSON, severity carried
bin/cairn arch usage                           # 34 edges, 55 vias, nothing unused
bin/cairn arch usage --json                    # valid JSON
time bin/cairn arch check                      # 0.27–0.29 s
```

34 new tests. The fixtures cover each new rule — permitted, forbidden
with no edge, forbidden past the `via`, excepted, excepted from the wrong
file, a stale exception, an unused `via`, an unused edge — and the scan
itself: a relative import, a `package:` import through a derived prefix,
a `lib` root with no pubspec, a Kotlin class, a Kotlin wildcard, an
import inside its own slice, the SDK, a dependency, and a line that does
not begin with `import`.

Three backstops run over this repository: the scan reads imports in both
registries, no finding is a notice, and every declared port names
something that exists.

Two checks by hand, because a passing check cannot prove a failing one:

```text
a via dropped from notes → sync   25 imports findings, each naming the
                                  file, the line, what was imported and
                                  the boundary; exit 2
a via added that nothing uses     one notice line; exit 0
```

`fvm flutter test` and `./gradlew test` were not run and are not in this
task's gate: nothing under `frontend/lib` or `backend/src` changed.

## Documentation

Updated in this pass: `bin/doc/arch.md` (the reference),
`doc/toolbox.md` (both rows), `doc/architecture/slices/schema.yml` (the
rule and the baseline decision), the three registry READMEs, the two
exception `why` fields, `backend/doc/slices/sync/sync.md` and
`bin/doc/context.md`.

Deliberately left alone:

- **No ADR.** The decision this task settled — the check starts clean and
  `approved_exceptions` is the only baseline — was settled during
  preparation and is a property of the slice format, so it is written in
  `schema.yml` beside the field it governs rather than as a record of its
  own. Nothing about it reaches outside the registries.
- **No entry in either "things that bit us".** Nothing here surprised the
  next reader; the two traps a scanner could fall into (a name in a KDoc
  comment, an untracked generated file) are stated on `bin/doc/arch.md`
  beside the scan, which is where somebody changing it looks.
- **`.githooks/pre-commit` is unchanged.** The exit code is still `2`,
  which is what the hook reads.

## Follow-up

- **`arch usage` counts edges and `via`s, not exceptions.** The two
  imports the approved exceptions cover go through no port and are in
  neither tally, so the summary says 208 imports through the ports
  against 210 crossings. Counting exceptions too would make the totals
  add up and would answer "how heavily used is this exception?", which is
  the same drift question — it was outside this task's scope.
- **The two exceptions are still there**, and each now names the repair
  it waits on: moving `Session` into `auth/domain/`, and publishing a
  device-preference read that does not mark the settings record dirty.
  Both touch `frontend/lib` and each is a design decision of its own.
- **`export` is not read.** Dart has none in this repository. A re-export
  would be a crossing the scan misses, and adding it is one pattern if it
  ever appears.

## Friction

- **The plan's file table named the rules, not the join.** Both new rule
  groups and `arch usage` need the same answer — which declared port
  covers this crossing — and the table put the rules in `checking.py`
  and the rendering in `cli.py`, which leaves that answer with no home.
  It took reading both callers to decide it belonged in `ports.py`
  beside the resolver. A plan that names the shared question rather than
  the two functions that ask it would have said it directly.
- **The done gate's grep cannot return nothing for this task.** `grep -v
  roadmap/tasks` still catches the milestone's task list, the design
  note's chronology and a fixture id in `test_adr.py`. Every actual
  deferral is gone, but a task whose id is in a milestone can never
  satisfy that check literally.
- **Two rules had to be narrowed by the existing fixtures.** Five
  fixtures declaring an edge with no source file behind it turned every
  `via` into a notice. Two of those were the rule double-reporting a line
  `ports` and `fields` already own; the fixtures found it, but only
  because they existed. A plan step of "run the new rule over the old
  fixtures before writing the new ones" would have found it earlier.
