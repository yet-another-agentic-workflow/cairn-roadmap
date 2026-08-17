# Plan

# Analysis

## What exists today

`doc/roadmap/bin/` is a 2360-line Python tree with no third-party
dependency beyond PyYAML, and it is already layered the way this task
needs:

```text
doc/roadmap/bin/
├── roadmap.py                  34 lines: sys.path + `from roadmap_lib.cli import main`
├── roadmap_lib/
│   ├── __init__.py             re-exports the public names
│   ├── model.py       187      Task, Milestone, Roadmap, status vocabulary
│   ├── loading.py     191      directory -> model; RoadmapError; DEFAULT_ROADMAP_ROOT
│   ├── ranking.py     161      ranking + the dependency filter, for `next`
│   ├── reporting.py   111      text and JSON rendering, for `next`
│   ├── ordering.py    204      sort keys and the plan order, for `status`
│   ├── listing.py     129      one line per task, for `status`
│   ├── overview.py    100      CSV rendering, for `overview`
│   └── cli.py         170      argparse, handlers, exit codes
└── tests/             1050     74 tests, unittest, no test dependency
```

Baseline confirmed on 2026-08-17: `python3 -m unittest discover -s
doc/roadmap/bin/tests` → **Ran 74 tests, OK**, on Python 3.10.12 with
PyYAML present.

## What has to change, and what must not

Only two things in the library are position-dependent:

* `roadmap_lib/loading.py:22` — `DEFAULT_ROADMAP_ROOT =
  Path(__file__).resolve().parents[2]`, the comment reading *"roadmap_lib
  -> bin -> roadmap"*. After the move the package is three levels below
  the repository root and the roadmap is no longer above it, so the
  expression has to become an explicit `parents[3] / "doc" / "roadmap"`.
* `roadmap.py:26` — the `sys.path.insert` that makes `roadmap_lib`
  importable when the script is run by path.

Everything the commands *print* is position-independent: `task.path` is
computed as `directory.relative_to(root)` in `loading.py:104`, so the
`Path:` line of `next` and the `path` column of the CSV say the same
thing wherever the code lives.

`cli.py` is the only file whose shape changes. Today it owns four
concerns at once — the parser, the three handlers, roadmap loading in
`main()`, and the exit codes. Three of those belong to the roadmap group
and one belongs to the tool.

## What the following tasks need from this one

v0 lists F058 first because eight later tasks add commands to whatever
shape it establishes: `task new|path|place|accept|archive` (T021, F059,
F060, F063), `adr for|graph|check|audit` (F066, F067), `arch
check|context` (F069, F070), `roadmap friction` (F072). Three of them
read roadmap data alongside decision or architecture data, which is why
the loader must end up somewhere all of them can reach without
duplicating it.

# Implementation Strategy

## The shape

```text
bin/
├── cairn                       executable, no extension, mode 755
├── cairn_lib/
│   ├── __init__.py
│   ├── cli.py                  prog="cairn"; registers the groups; catches CairnError
│   ├── errors.py               CairnError, the base every group raises under
│   ├── exits.py                EXIT_OK, EXIT_ERROR
│   └── roadmap/
│       ├── __init__.py         the re-exports today's roadmap_lib/__init__.py has
│       ├── cli.py              add_group(), the three handlers, EXIT_NO_RECOMMENDATION
│       ├── model.py            ┐
│       ├── loading.py          │
│       ├── ranking.py          │ moved unchanged except imports
│       ├── reporting.py        │ and the command spellings in docstrings
│       ├── ordering.py         │
│       ├── listing.py          │
│       └── overview.py         ┘
├── tests/                      the five test modules, moved
├── doc/
│   └── roadmap.md              today's roadmap command reference
└── README.md                   the tool: install, invocation, structure, convention
```

`cairn_lib` rather than `cairn`, because the package cannot share a name
with the executable beside it. It is also the idiom already in the repo
(`roadmap.py` / `roadmap_lib`).

## How a group registers itself

The top level knows a list of group modules and nothing about any
command:

```python
# cairn_lib/cli.py
GROUPS = (roadmap_cli,)

def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="cairn", description=...)
    groups = parser.add_subparsers(dest="group", required=True)
    for module in GROUPS:
        module.add_group(groups)
    arguments = parser.parse_args(argv)
    try:
        return arguments.run(arguments)
    except (CairnError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return EXIT_ERROR
```

```python
# cairn_lib/roadmap/cli.py
def add_group(groups) -> None:
    parser = groups.add_parser("roadmap", help="questions about the backlog")
    commands = parser.add_subparsers(dest="command", required=True)
    _add_next_command(commands)
    _add_status_command(commands)
    _add_overview_command(commands)
```

Two consequences, both wanted:

* **Loading moves into the group.** Today `main()` calls
  `load_roadmap()` before dispatch; `cairn adr` will have no roadmap to
  load. Each roadmap handler starts with one `_load(arguments)` call, so
  the property that matters — every roadmap command sees the same loader
  — is preserved, one level down.
* **`RoadmapError` becomes a `CairnError`.** The top level catches the
  base class, so a future group gets the same `error: …` line and exit
  code 1 for free. The class keeps its name, its module and its message
  wording, so nothing in the tests moves.

## Rejected on the way

| Rejected | Because |
| --- | --- |
| `bin/cairn.py` delegating into `doc/roadmap/bin/` | The next three tasks would import across doc trees or copy the loader — the failure this task exists to prevent |
| Keeping `roadmap.py` as a deprecating shim | A second documented name that never dies; every in-repo reference is updated in the same commit instead |
| A flat `cairn_lib/` with `roadmap_*.py` modules | Eight modules per group, four groups coming; the directory stops being readable at group two |
| One `bin/README.md` holding everything | It is 320 lines for one group today; the repo's rule is to funnel, so the reference splits to `bin/doc/roadmap.md` |
| Passing the loaded `Roadmap` into handlers from `main()` | Forces every future group to be roadmap-shaped |

# Files to Modify

## Created

| File | Why |
| --- | --- |
| `bin/cairn` | The entry point. Shebang, `sys.path.insert`, `sys.exit(main(sys.argv[1:]))`; mode 755 |
| `bin/cairn_lib/cli.py` | Top-level parser, group registration, error handling |
| `bin/cairn_lib/errors.py` | `CairnError`, so the top level catches without importing a group |
| `bin/cairn_lib/exits.py` | `EXIT_OK`, `EXIT_ERROR`, shared by every group |
| `bin/cairn_lib/roadmap/cli.py` | `add_group()` plus the three handlers lifted out of today's `cli.py` |
| `bin/README.md` | The tool: install, invocation, structure, the command-tree convention, tests |
| `bin/doc/roadmap.md` | Today's `bin/README.md` reference content, command spellings updated |
| `bin/.gitignore` | `__pycache__/`; the rule that covered it lives under `doc/roadmap/` and stays behind |

## Moved

`git mv`, so history follows. Content changes are confined to imports and
to command spellings inside docstrings.

| From | To |
| --- | --- |
| `doc/roadmap/bin/roadmap_lib/{model,loading,ranking,reporting,ordering,listing,overview}.py` | `bin/cairn_lib/roadmap/` |
| `doc/roadmap/bin/roadmap_lib/__init__.py` | `bin/cairn_lib/roadmap/__init__.py` |
| `doc/roadmap/bin/tests/*.py` | `bin/tests/` |

`loading.py` additionally gets the corrected `DEFAULT_ROADMAP_ROOT` and
its comment. `listing.py:4` quotes `roadmap.py status | grep ' ready '`
in its docstring and needs the new spelling.

## Deleted

| File | Why |
| --- | --- |
| `doc/roadmap/bin/roadmap.py` | Replaced by `bin/cairn` |
| `doc/roadmap/bin/roadmap_lib/cli.py` | Split into `cairn_lib/cli.py` and `cairn_lib/roadmap/cli.py` |
| `doc/roadmap/bin/README.md` | Split into `bin/README.md` and `bin/doc/roadmap.md` |
| `doc/roadmap/bin/` | The directory itself, `__pycache__` included |

## Documentation to update

| File | Line(s) | What |
| --- | --- | --- |
| `CLAUDE.md` | 40, 169 | `doc/roadmap/bin/roadmap.py status` → `bin/cairn roadmap status`; the read-only-by-design bullet |
| `README.md` | 34 | `bin/roadmap.py next` → `bin/cairn roadmap next` |
| `doc/roadmap/ROADMAP.md` | 26, 44-53 | The Tools section: six invocation lines and the sentence above them |
| `doc/roadmap/instructions.md` | 35 | `bin/roadmap.py status` |
| `doc/roadmap/schema.yml` | 66 | `roadmap.py status` |
| `doc/roadmap/00-RULES.md` | 111 | Verify the sentence *"`bin/` is read-only over the roadmap"* still reads true now that `bin/` is the repository root one; adjust the wording only if it does not |
| `doc/roadmap/skills/task-create.md` | 90 | Says `roadmap next`; make it the full command |
| `doc/roadmap/.gitignore` | 2 | Drop `__pycache__/`; keep `gen/` |

Added during execution, when the convention changed under them:

| File | What |
| --- | --- |
| `doc/roadmap/00-RULES.md` | `cairn accept <ID>` → `cairn task accept <ID>` |
| `F059/10-description.md` | `cairn archive`, `cairn accept`, `roadmap status` |
| `F060/10-description.md` | `cairn accept <ID>` |
| `D011/10-description.md` | `roadmap.py` → `bin/cairn` |

`F069` and `D012` say `cairn context` and are left alone: that is the
spelling the convention settled on. `T021` asks whether its checker
becomes "a later `cairn check`" — an open question for `T021`, not a
stale spelling.

# Task Checklist

1. **Capture the baseline before touching anything.** From a clean tree,
   record stdout, stderr and exit code for every invocation the identity
   criterion covers:

   ```sh
   mkdir -p /tmp/cairn-baseline
   R=doc/roadmap
   while IFS= read -r invocation; do
     name=$(echo "$invocation" | tr ' /-' '___')
     doc/roadmap/bin/roadmap.py $invocation --roadmap "$R" \
       > "/tmp/cairn-baseline/$name.out" \
       2> "/tmp/cairn-baseline/$name.err"
     echo $? > "/tmp/cairn-baseline/$name.code"
   done <<'EOF'
   next
   next --json
   status
   status --details
   status --quiet
   status --sort ice
   status --sort epic,status
   status --details --sort dependencies
   overview --output /tmp/cairn-baseline/tasks.csv
   task-overview --output /tmp/cairn-baseline/tasks-alias.csv
   EOF
   ```

   `overview` is given `--output` so the run never writes
   `doc/roadmap/gen/tasks.csv`.

2. `git mv doc/roadmap/bin/roadmap_lib` and `doc/roadmap/bin/tests` into
   place under `bin/`; create the package `__init__.py` files; delete the
   `__pycache__` directories that came along.

3. Rewrite imports: `from .model import …` stays as it is inside the
   group; the tests' `from roadmap_lib.X import Y` becomes `from
   cairn_lib.roadmap.X import Y`. Their `sys.path.insert(…parents[1])`
   already resolves to `bin/` and needs no change.

   **Except `main`.** After step 5 there is no `main` in the group, so
   the tests take it from `cairn_lib.cli` and prefix `"roadmap"` to the
   argv they pass — `main(["roadmap", "status", …])`. That is the real
   boundary now: top-level parser, group, handler. Ten call sites, all
   but two behind a helper. Assertions are untouched, which is what the
   boundary below actually forbids.

4. Fix `DEFAULT_ROADMAP_ROOT` and its comment in
   `cairn_lib/roadmap/loading.py`, and the command spellings in the
   docstrings of `listing.py` and any other module quoting one.

5. Split `cli.py` into `cairn_lib/cli.py` and
   `cairn_lib/roadmap/cli.py`; add `errors.py` and `exits.py`; make
   `RoadmapError` derive from `CairnError`. Handlers take `arguments`
   only and load the roadmap themselves.

6. Write `bin/cairn`, `chmod 755`, and confirm `bin/cairn roadmap
   status` runs with no `--roadmap`.

7. `python3 -m unittest discover -s bin/tests` — the 74 must pass with
   no assertion changed.

8. Add the tests this task's own criteria need:
   * `cairn --help` names the `roadmap` group;
   * `cairn roadmap --help` names `next`, `status`, `overview`;
   * `cairn` with no group exits non-zero without a traceback;
   * `DEFAULT_ROADMAP_ROOT` resolves to a directory containing
     `schema.yml` — the one failure the suite cannot otherwise see,
     because every existing test passes `--roadmap`.

9. Re-run the baseline invocations through `bin/cairn roadmap …` into
   `/tmp/cairn-after`, then `diff -r`. Compare the two CSVs as well.

10. Delete `doc/roadmap/bin/` and update the eight documentation files in
    the table above.

11. Split the old `bin/README.md` into `bin/README.md` and
    `bin/doc/roadmap.md`, and write the command-tree convention section.

12. Sweep for stragglers: no file outside `doc/design-notes/` and this
    task's own directory may still name `roadmap.py` or `roadmap_lib`.

# The command-tree convention to record

`bin/README.md` states the rule and the tree it produces, so that F059 to
F072 do not each invent a shape:

> Every command sits under the noun it is about.

```text
cairn roadmap  status | next | overview | friction
cairn task     new | path | place | accept | archive
cairn adr      for | graph | check | audit
cairn arch     check
cairn context  <path>
```

Only `roadmap` ships in this task. The rest is recorded as the planned
tree and nothing else — no stub parsers, no placeholder modules.

The rule was **"the noun that owns the data it reads"** until execution,
when it failed against three of its own commands: `arch check` reads
every import in the codebase, `task archive` rewrites task paths across
the repository, `roadmap friction` reads a range of tasks' result files.
What places a command is its subject, not its inputs.

`context` is the exception the rule earns, rather than the one it hides:
it is about a path, and each of the four groups is one of its inputs.
Under the old wording it had been filed as `cairn arch context`, which
would have hidden "which tasks touch this file" under `arch`. It reverts
to `cairn context`, exactly as
`doc/design-notes/2026-08-17-agent-workflow.md` first wrote it. That note
is a dated record and is not edited.

`cairn accept` and `cairn archive` do move under `task`, as the
2026-08-17 sharpening said. Those spellings are corrected wherever they
appear, listed under "Documentation to update" above, rather than left to
five separate preparations.

# Boundaries

* **No behaviour change in the seven moved modules.** `model.py`,
  `loading.py`, `ranking.py`, `reporting.py`, `ordering.py`,
  `listing.py` and `overview.py` change only in their relative imports,
  in `DEFAULT_ROADMAP_ROOT`, and in command spellings inside docstrings.
  No refactor rides along, however tempting a function looks.
* **No test assertion changes.** Import lines may change; what a test
  asserts may not. If an assertion has to change to pass, the move broke
  something — fix the move.
* **No new commands.** `cairn --help` lists `roadmap` and nothing else.
  `task`, `adr` and `arch` are F059-F070; a stub parser here would be a
  command that exists and does nothing.
* **Flags keep their names, defaults and help text**: `--roadmap`,
  `--json`, `--quiet`, `--output`, `-d/--details`, `--sort`. The
  `task-overview` alias for `overview` stays; it is the compatibility
  promise the previous move already made.
* **`bin/` stays read-only over `doc/roadmap/`** (`00-RULES.md`). No
  command in this task writes a roadmap file, and `overview` still writes
  only to `gen/`.
* **Do not touch `doc/design-notes/2026-08-17-agent-workflow.md`.** It is
  the dated record of the session that produced this task; the
  correction is recorded in `bin/README.md` and in this task instead.
* **Sibling tasks: spelling only.** This boundary originally forbade
  touching them at all. The maintainer lifted it during execution, once
  the convention changed underneath four of them: a description naming
  `cairn accept` would otherwise have been prepared into a command that
  contradicts `bin/README.md`. What is corrected is the spelling of a
  command and nothing else — no scope, no criteria, no status, and no
  task whose spelling was already right.
* **Do not touch `doc/roadmap/gen/tasks.csv`.** Every verification run
  passes `--output` to a temporary file.
* **Do not add a dependency.** PyYAML and the standard library, as
  today; `unittest`, not `pytest`.

# Definition of done

```sh
python3 -m unittest discover -s bin/tests        # >= 74 tests, OK

bin/cairn --help                                  # lists the roadmap group
bin/cairn roadmap --help                          # lists next, status, overview
bin/cairn roadmap status | head -3                # runs with no --roadmap
bin/cairn roadmap next --json | python3 -m json.tool > /dev/null

diff -r /tmp/cairn-baseline /tmp/cairn-after      # no differences

test ! -e doc/roadmap/bin                         # exit 0
test -x bin/cairn                                 # exit 0

grep -rn "roadmap\.py\|roadmap_lib" . --exclude-dir=.git \
  | grep -v "^\./doc/design-notes/" \
  | grep -v "^\./doc/roadmap/tasks/"              # no output
```

`diff -r` covers the byte-identity criterion in full: stdout, stderr and
exit code for all ten invocations, plus both CSVs.

# Risks

| Risk | What would show it | Mitigation |
| --- | --- | --- |
| `DEFAULT_ROADMAP_ROOT` gets the wrong depth. Every existing test passes `--roadmap`, so the suite stays green while the bare command is broken | `bin/cairn roadmap status` with no flags errors, or silently reads the wrong tree | Step 8 adds a test asserting the default resolves to a directory containing `schema.yml`; step 6 runs the bare command |
| argparse `prog` changes from `roadmap` to `cairn roadmap`, altering usage and error text | `test_ordering.py:149` asserts on a `--sort` error | That test asserts on the message body (`unknown sort key 'priority'`), not on usage, so it holds — but read the failure rather than the diff if it does not |
| Loading moving out of `main()` changes when a `RoadmapError` surfaces relative to argument parsing | Exit code or stderr differs for a bad roadmap path | Both still exit 1 with `error: …`; the `diff -r` gate covers it only if a bad-path invocation is included — add one to step 1 if convenient |
| A stale `doc/roadmap/bin/__pycache__` leaves the old path apparently working after the source is deleted | `doc/roadmap/bin/roadmap.py` still runs on the executor's machine | Step 2 deletes the caches; the `test ! -e doc/roadmap/bin` gate is the check |
| Splitting the README loses reference content | The ranking rules or the `--sort` table go missing | The split is a move: `bin/doc/roadmap.md` takes the reference sections verbatim, with only command spellings and the Structure block rewritten |
| `cairn --help` fails when PyYAML is absent, because the group module imports `loading.py` eagerly | `SystemExit` with the PyYAML message on `--help` | Pre-existing behaviour of `roadmap.py`, unchanged here. Recorded, not fixed; a lazy import is a separate concern |
