# Result

## Commit

```text
refactor(meta): give the project's tools one entry point, cairn

roadmap.py was named and placed as though the roadmap were the only
thing worth querying. The eight tasks after this one add commands about
decisions, architecture and paths, three of which read roadmap data
alongside their own — separate scripts would have duplicated the loader
and let two tools disagree about what a task is.

bin/cairn now holds the tree, one group per noun a command is about, and
roadmap is the first of them. The entry point knows the list of groups
and nothing about any command; a group loads what it reads, so a group
with no roadmap to load will not pay for one. The convention is written
down in bin/README.md so the commands that follow do not each invent a
shape, and the four stale spellings it invalidated are corrected in the
same pass.

Behaviour is unchanged: thirteen invocations produce byte-identical
stdout, warnings and exit codes, and both CSVs match. Only argparse's
own usage text says cairn roadmap where it used to say roadmap.

Closes F058
```

## Summary

`doc/roadmap/bin/roadmap.py` and its library became `bin/cairn` and
`bin/cairn_lib/`, with the roadmap code as the first subcommand group.
The old path is gone rather than shimmed, and every reference to it in
the repository now names the new command.

The seven modules that do the work — `model`, `loading`, `ranking`,
`reporting`, `ordering`, `listing`, `overview` — moved unchanged except
for `DEFAULT_ROADMAP_ROOT`, one docstring quoting a command, and
`RoadmapError` gaining a base class. The one file whose shape changed is
`cli.py`, which owned four concerns and now owns them in two places: the
tool's parser and error handling at the top, the roadmap group's parser
and handlers below it.

A reviewer should look at `bin/cairn_lib/cli.py` and
`bin/cairn_lib/roadmap/cli.py` — the split is the whole design — and at
`bin/README.md`, which records the command-tree convention the eight
following tasks build on.

## Changes

### The tool

| File | What it now does |
| --- | --- |
| `bin/cairn` | Entry point, mode 755. `sys.path`, then `cairn_lib.cli.main` |
| `bin/cairn_lib/cli.py` | `prog="cairn"`; registers each group in `GROUPS`; catches `CairnError`/`OSError` into `error: …` and exit 1 |
| `bin/cairn_lib/errors.py` | `CairnError`, the base every group raises under, so the top level catches without importing a group |
| `bin/cairn_lib/exits.py` | `EXIT_OK`, `EXIT_ERROR`, shared by every group |
| `bin/cairn_lib/__init__.py` | Re-exports `main`, `CairnError` and the exit codes |
| `bin/.gitignore` | `__pycache__/`, which used to be covered under `doc/roadmap/` |

### The roadmap group

| File | What changed |
| --- | --- |
| `bin/cairn_lib/roadmap/cli.py` | Was the whole CLI; now `add_group()` plus the three handlers. Each handler calls `_load` itself instead of being handed a `Roadmap` by `main()`. Keeps `EXIT_NO_RECOMMENDATION` |
| `bin/cairn_lib/roadmap/loading.py` | `DEFAULT_ROADMAP_ROOT` names `doc/roadmap` from the repository root rather than climbing two levels; `RoadmapError` derives from `CairnError` |
| `bin/cairn_lib/roadmap/listing.py` | Docstring quotes `cairn roadmap status \| grep ' ready '` |
| `bin/cairn_lib/roadmap/__init__.py` | Docstring says "group" rather than "package" |
| `model.py`, `ranking.py`, `reporting.py`, `ordering.py`, `overview.py` | Moved, byte-identical |

All moved with `git mv`; `git status` reports all fourteen as renames, so
history follows.

### Tests

| File | What changed |
| --- | --- |
| `bin/tests/test_cairn.py` | New. The tree itself: `--help` names the group, the group's `--help` names its commands and the `task-overview` alias, no group fails without a traceback, and the default roadmap resolves to a directory holding `schema.yml` and `tasks/` |
| `bin/tests/test_{cli,listing,ordering,overview}.py` | `main` now comes from `cairn_lib.cli`, and the argv gains `"roadmap"`. Ten call sites. No assertion touched |
| `bin/tests/test_ranking.py` | Import path only; it never called `main` |

### Documentation

| File | What changed |
| --- | --- |
| `bin/README.md` | New. The tool: install, invocation, the command-tree convention and the planned tree, structure, exit codes, tests |
| `bin/doc/roadmap.md` | The old `doc/roadmap/bin/README.md`, moved. Reference content verbatim; command spellings, the Structure block and the Tests section rewritten |
| `CLAUDE.md` | Both mentions now `bin/cairn roadmap` |
| `README.md` | `bin/cairn roadmap next` |
| `doc/roadmap/ROADMAP.md` | Tools section rewritten; `bin/` dropped from the structure block, since it no longer lives here; the two doc links repointed. Also corrected `-sort` to `--sort` and the epic range to E17 |
| `doc/roadmap/00-RULES.md` | The read-only sentence names `bin/cairn`, which is unambiguous now that `bin/` means the repository-root one |
| `doc/roadmap/instructions.md`, `doc/roadmap/schema.yml`, `doc/roadmap/skills/task-create.md` | One command spelling each |
| `doc/roadmap/00-RULES.md` | Also `cairn accept <ID>` → `cairn task accept <ID>`, alongside the read-only sentence |
| `F059`, `F060`, `D011` descriptions | Spelling only: `cairn task archive`, `cairn task accept`, `cairn roadmap status`, `bin/cairn` |
| `doc/principles/P002-four-kinds-of-content.md` | One label in its `derives:` list, `F060 cairn task accept` |
| `D011/10-description.md` | Also gains the question F058 created for it: `bin/README.md` and `bin/doc/roadmap.md` already describe these commands by structure, so a page organised by question is the third over the same material, and which one owns a command's flags has to be settled. One criterion makes it checkable |
| `doc/roadmap/.gitignore` | `__pycache__/` dropped; it followed the code to `bin/.gitignore`. `gen/` stays |

### Deleted

`doc/roadmap/bin/` in full — `roadmap.py`, `roadmap_lib/`, `tests/`,
`README.md` and the `__pycache__` directories.

## Tests

```text
python3 -m unittest discover -s bin/tests     Ran 80 tests, OK
```

74 before, 74 after with no assertion changed, plus 6 in
`test_cairn.py`.

Behaviour identity was checked by capture-and-diff rather than by
reading. Thirteen invocations — `next`, `next --json`, `status`,
`status --details`, `status --quiet`, `status --sort ice`, `status
--sort epic,status`, `status --details --sort dependencies`, `status
--sort priority` (rejected), a nonexistent `--roadmap`, no command at
all, `overview`, `task-overview` — were run through the pre-change tool
and through `bin/cairn roadmap`, each recording stdout, stderr and exit
code, plus both generated CSVs. `diff -r` over the two trees reports
**two differing files, both argparse `prog` text**:

```text
- usage: roadmap status [-h] [--sort KEYS] [-d] [--quiet] [--roadmap ROADMAP]
- roadmap: error: the following arguments are required: command
+ usage: cairn roadmap status [-h] [--sort KEYS] [-d] [--quiet]
+                             [--roadmap ROADMAP]
+ cairn roadmap: error: the following arguments are required: command
```

The error bodies are byte-identical. Every stdout, every warning on
stderr, every exit code and both CSVs match byte for byte.

The pre-change tool for that comparison came from `git archive main
doc/roadmap/bin` into a scratch directory. The plan's `/tmp/…` paths
were placed in the session scratchpad instead, per the harness rule; the
comparison is the same.

Checked by hand, not by the suite:

```text
bin/cairn --help                  lists the roadmap group
bin/cairn roadmap --help          lists next, status, overview, task-overview
bin/cairn roadmap status          runs with no --roadmap, from the repo root
bin/cairn roadmap next --json     parses as JSON
test ! -e doc/roadmap/bin         passes
test -x bin/cairn                 passes
```

The straggler sweep passes with one correction to the gate as written —
see the log. Nothing outside `doc/design-notes/` and
`doc/roadmap/tasks/` names `roadmap.py` or `roadmap_lib`.

Not run: `./gradlew test` and the Flutter suite. Nothing in this task
reaches either side of the wire.

## Documentation

Updated: the eight files the plan named, plus
`doc/roadmap/ROADMAP.md`'s structure block, which listed `bin/` as a
child of the roadmap directory and would otherwise have described a
directory that no longer exists.

Then four more, once the convention changed under them. The rule
`bin/README.md` was to record — *the noun that owns the data it reads* —
does not hold for `arch check`, `task archive` or `roadmap friction`,
none of which reads only its own noun. It is now *the noun it is about*,
with `context` as the single named exception, and `cairn arch context`
reverts to the `cairn context` the design note wrote. That invalidated
four spellings elsewhere, corrected here rather than left to five
preparations: `00-RULES.md`, `F059`, `F060` and `D011`.

The old `bin/README.md` was split rather than copied: everything about
the tool — install, structure, exit codes, tests — is in the new
`bin/README.md`, and everything about what the roadmap commands answer
stayed in `bin/doc/roadmap.md`. The ranking rules and the `--sort` table
moved across verbatim.

Deliberately left alone:

- `doc/design-notes/2026-08-17-agent-workflow.md`, which still says
  `roadmap.py`, `cairn accept` and `cairn archive`. It is the dated
  record of the session that produced this task. The correction lives in
  `bin/README.md` and in `10-description.md`. Its third shorthand,
  `cairn context`, turned out to need no correction at all.
- `F069` and `D012`, which say `cairn context`. That is the spelling the
  convention settled on, so there was nothing to correct. `F070` was
  already right too.
- `T021`'s `ai_confidence_reason`, which asks whether its checker becomes
  "a later `cairn check`". No such command exists and no noun would own
  it — a real open question for `T021`, not a stale name.
- `doc/roadmap/skills/task-prepare.md`. A step telling preparation to
  read `bin/README.md` was added and then removed: nearly every task adds
  no command, and one that does is reading `bin/` regardless.
- Historical `40-log.md` and `50-result.md` files naming the old path.
  They record what was run at the time.
- No ADR. The command-tree convention is recorded where the people and
  agents adding commands will be reading — `bin/README.md` — and it
  decides a shape, not a system property.

## Follow-up

- **`status` piped into `head` prints a `BrokenPipeError` on stderr.**
  Pre-existing and confirmed identical before the change, so it was left
  alone under this task's no-behaviour-change boundary. It is worth
  fixing: `bin/doc/roadmap.md` teaches piping `status` into `grep` and
  `head`, so the tool should survive a closed stdout.
- **`cairn --help` fails when PyYAML is absent**, because the group
  module imports `loading.py` eagerly at registration. Also
  pre-existing. A lazy import would fix it and is a separate concern.
- **`F060`'s directory is `F060-cairn-accept`**, and the command it names
  is now `cairn task accept`. A slug is not a reference — the roadmap
  addresses tasks by id — so nothing is broken, but `F059`'s archive
  command will move that directory and is the natural place to rename it.
- **`T021` has to settle what it called "a later `cairn check`"**, which
  does not exist and has no owning noun under the convention. Either it
  becomes `cairn arch check` (it is an import rule), or it is `T021`'s
  own command.

## Friction

- **The task was `ready` on `main` and `backlog` in the worktree this
  session started in.** `task-execute` says to branch from `main` but
  says nothing about reading the task from `main`, so the natural move —
  reading `00-meta.yml` in the tree that is checked out — showed a task
  with no plan and a status that fails the skill's own precondition.
  Time went into preparing to prepare a task that was already prepared.
  The skill's "What to read" section names paths, and paths resolve
  against the current worktree.
- **The plan's step 3 contradicted its step 5** — a blanket import
  rewrite that could not hold for the one symbol step 5 moves. Both are
  right about their own half; nothing in preparation cross-checks one
  numbered step against another.
- **The done gate's last check does not match what `grep` prints.** Its
  `grep -v "^\./…"` filters never fire, because `grep -r .` emits paths
  without the `./` prefix. The gate reports a long list of historical
  mentions and looks like a failure. A gate written as a command is only
  a gate if it was run once while it was being written.
- **The plan's verification steps write to `/tmp`**, and the harness
  requires a session scratchpad. Harmless here, but every plan that
  names an absolute temporary path will meet the same rule.
- **Capturing a baseline before the change is a step that can be
  skipped by accident.** It was recoverable — `git archive main` brings
  the old tool back — but only because the change had not been
  committed over. Worth knowing that the recovery exists.
