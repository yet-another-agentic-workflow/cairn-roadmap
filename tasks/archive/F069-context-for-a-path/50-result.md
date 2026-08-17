# Result — F069 · One query for everything that governs a path

## Commit

```text
feat(meta): answer what governs a path in one query

Starting work on a file meant reading the architecture index, then a
component page, then the ADR index, then the traps -- and hoping the
right ones were among them. One of the four questions could not be
answered by reading at all: nothing said which other unfinished task
was already in that code.

`bin/cairn context <path>...` answers all four. The slice the path is
in and what that slice may reach, the records whose binds cover it, the
traps aimed at it, and the tasks whose own text names it. The query
does not have to exist, because the file about to be written is the
case that matters, and the answer names what to open next rather than
inlining it.

It is the one bare verb in the tree, on the terms bin/README.md already
set: four nouns as inputs, none of them the subject. It owns no data --
no loader, no format, no cache, and nothing that writes. What it needed
that a group could answer was lifted into that group instead, so
`Corpus.binding` now serves `adr for` and this alike, and
`Architecture.owning` serves `arch check`.

The fourth input was not data yet, so the trap gets a format here: a
heading, a fenced yaml block carrying binds, and the prose below it, in
the document its subject already has. `arch check` reads it -- a block
that will not parse, binds nothing tracked, or sits where nothing looks
for it is a finding -- and the entries follow in D012. Until they do,
the section honestly answers that nothing binds.

Which tasks touch a path is a scan of what they say, not a field they
would have to be given: a field would be empty for every task written
before it, and only as true as the last edit.

Closes F069
```

## Summary

One command, `bin/cairn context <path>...`, joining four records that
already existed separately. The work splits into four parts a reviewer
can read independently:

```yaml
the trap format:   doc/architecture/traps/schema.yml, plus the scanner
                   and the arch check rules that keep it honest
two lifts:         Corpus.binding out of adr/cli.py, and the ownership
                   queries out of arch/checking.py, so the join calls
                   what the commands call
the task scan:     roadmap/touching.py — path-like tokens in the two
                   files a task writes, matched with the same matcher
the command:       bin/cairn_lib/context/, which owns no data at all
```

Nothing writes. `adr for`'s output is byte-identical to before the lift
(diffed against `main`), and the two schemas remain the only place a
field is declared.

## Changes

### New

| Path | What it now does |
|---|---|
| `doc/architecture/traps/schema.yml` | the trap format: the fenced block and its marker, `binds` as the only field, the four scanned roots and the two exclusions with the reason for each, the filter for what is a trap at all, and the four shapes that were rejected |
| `bin/cairn_lib/arch/traps.py` | walks tracked markdown for `trap:` blocks — fences nested by length, the heading above, the anchor, the prose below |
| `bin/cairn_lib/context/answer.py` | one path → slice, records, traps, tasks, read-next |
| `bin/cairn_lib/context/rendering.py` | the block a person reads, and the JSON payload |
| `bin/cairn_lib/context/cli.py` | `add_group()`, the four loads, the handler |
| `bin/cairn_lib/context/__init__.py` | what the group is, and why it is the exception |
| `bin/cairn_lib/roadmap/touching.py` | the unfinished tasks whose text names a path, and the token that matched |
| `bin/doc/context.md` | the reference page: every section's source, the two ownership questions, the trap format, the task scan, `--json` |
| `bin/tests/test_context.py` | 28 tests: the join over a built model, and the command over this repository |

### Changed

| Path | What changed |
|---|---|
| `bin/cairn_lib/adr/model.py` | `Corpus.binding(query)` — the loop `adr/cli.py` held |
| `bin/cairn_lib/adr/cli.py` | `_run_for` calls the model; `_binding` is gone |
| `bin/cairn_lib/arch/model.py` | `Trap` and `TrapFormat`; `Slice.claims`/`could_claim`; `Architecture.traps`, `.trap_format`, `.covering`, `.owning`, `.overlapping` |
| `bin/cairn_lib/arch/loading.py` | reads the trap schema and loads the traps; `load_architecture` takes the tracked list |
| `bin/cairn_lib/arch/checking.py` | the `traps` rule group; `_deepest` and `_owned_by` replaced by the model's queries |
| `bin/cairn_lib/arch/cli.py` | asks git what is tracked before loading, since the traps are looked for in it |
| `bin/cairn_lib/roadmap/model.py` | `FINAL_STATUSES` and `Task.is_final` |
| `bin/cairn_lib/roadmap/loading.py` | `TASK_PLAN_FILE`, the second file the scan reads |
| `bin/cairn_lib/cli.py` | `context` in `GROUPS`, and why it owns no data |
| `bin/cairn` | the usage block gains `context` — and `arch`, whose two lines had never been added |
| `bin/tests/test_arch.py` | both schemas in the fixture; ten trap tests; two backstops — every trap binds a tracked path, every scanned root holds one |
| `bin/tests/test_toolbox.py` | what a bare-verb group is, in both directions |
| `bin/doc/arch.md` | the `traps` row, why they are checked here, the loader and the model queries |
| `bin/README.md` | `context` from the planned tree into what ships, in all five places it appears |
| `doc/toolbox.md` | a new question at the top of the governance group, and the row |
| `doc/architecture.md` | a row pointing at the trap format |
| `CLAUDE.md` | the command as the first line of *Start here* |
| `doc/roadmap/skills/task-execute.md` | the same, as the first thing *What to read* names |
| `D012`'s `00-meta.yml` | `depends_on:` gains `F069` — the format it was waiting for |

## Tests

```sh
python3 -m unittest discover -s bin/tests      # 582 tests, OK
```

The done gate, run in full:

```yaml
context <one path>:        the block above, in 0.58s
context <four paths>:      a directory, the other registry, a path
                           outside every registry, and a path that
                           exists nowhere — each answering
context --json:            parses through json.tool
arch check:                no findings
adr check:                 no findings
task check:                no findings
adr for frontend/lib/notes: diffed against the same command built from
                           main — identical, human and --json
grep 'trap:' in the three
things-that-bit-us pages:  nothing, as the boundary requires
```

Nothing under `frontend/` or `backend/` was touched beyond their `doc/`
trees, so neither toolchain's suite is in this task's gate.

## Documentation

Written: the trap format, the reference page, the toolbox question and
row, the `arch` reference's new rule group and the reason traps ride
along with it, `bin/README.md` in every place `context` was still
planned, the architecture index row, the `CLAUDE.md` line and the
`task-execute` line.

Deliberately left alone:

* **The three "things that bit us" pages.** Not one entry was added,
  moved, re-worded or dropped. Applying the filter per entry is D012's
  judgement, and doing it here would take the decision from the task
  that owns it.
* **Every slice `meta.yml`.** `context` reads that registry; F068 wrote
  it.
* **`doc/roadmap/instructions.md`.** Its trap-routing rule still says a
  trap goes into the documentation of its subject, which stays true. It
  does not yet name the format — see Follow-up.

## Follow-up

```yaml
D012:  now unblocked, and the only thing that makes the traps section
       answer anything. Its first entry will also be the first real
       exercise of the anchor a heading produces
F070:  `may reach` is the registry's rule and nothing here has read an
       import. The page says so twice, because that is the sentence a
       reader is most likely to complete wrongly
instructions.md and task-execute §4:
       both route a trap to "the documentation of its subject" without
       naming the format. Worth one sentence each once D012 has written
       entries the sentence can point at — doing it now would document
       a format with no examples
doc/architecture/traps/:
       holds a schema and no README, unlike doc/architecture/slices/.
       The schema carries its own prose, so nothing is missing; if a
       second file lands there, the page is worth adding
```

## Friction

**The toolbox backstop could not see the command that most needed a
row.** `bin/tests/test_toolbox.py` reads the parser tree as groups
holding commands. A group with no subcommand contributes nothing
forward, so the page was never asked for a `context` row; and the
backward scan reads the two bare words after `bin/cairn`, so the row's
own example resolved to `("context", "frontend")` and failed. Both
halves broke on the first bare verb the tree has ever had. It was not
in the plan's file list, and nothing but running the suite would have
found it.

**`bin/cairn`'s own Groups docstring had gone stale unnoticed.** It
listed four groups where five shipped — `arch` was never added when
F068 landed. `test_cairn.py` asserts that `--help` names `roadmap` and
nothing more, and the toolbox backstop reads the parser rather than that
docstring, so nothing was watching. Fixed here because it sat two lines
above the edit.

**A new file is invisible to the checks until it is staged.** Both
`arch check` and `adr check` join against `git ls-files`, so a
just-written page is not scanned and both report clean. It reads as
confirmation and is not: the first run of `arch check` over the new
reference page proved nothing, and only `git add` made it true. Anything
that verifies a new file against those checks has to stage first.

**Adding the trap scan made `load_architecture` need the repository's
file list**, so a loader that was a function of one directory now takes
what git holds. Every fixture that loads an architecture had to gain the
second schema — one helper, so the cost was small, but the load is no
longer answerable from a directory alone.
