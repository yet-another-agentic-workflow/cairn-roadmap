# Result

## Commit

```text
feat(roadmap): say when a ready plan is older than the work it waits on

A task can be ready and unexecutable at once, and nothing reported the
difference. A prepared task waits — for a slot, for a dependency, for
a maintainer — while other work lands, and the plan may still name a
signature that has changed or a document that has been rewritten, so
it reads as current until an executor is halfway through it.

The store is a git repository, so the answer was already in it: a
ready task's 30-plan.md against the last commit date of each task it
depends on. No field is added and none is written. depends_on lives in
exactly one place, so one traversal finds both cases — a neighbour
whose result landed, and one whose definition or plan moved — and the
finding names which of its files it was.

Reported in the three places a task is picked up: under roadmap next's
recommendation, as a mark on the id in roadmap status, and on task
path's stderr, whose one-line stdout is untouched. It warns and never
blocks — every exit code is what it was, and task check, which the
pre-commit hook runs, gains no finding.

Closes F076
```

## Summary

`roady` now compares two dates it never compared before: when a
`ready` task's plan was last committed, and when each task it
`depends_on` last had a record committed. When the plan is the older
of the two, it says so — and says which of the neighbour's files
moved, because "its work landed" and "its definition changed" are read
differently.

Nothing is stored to make that possible. The store is a git
repository, so `git log -1 --format=%cI` already answers it; the
alternative, `updated:` in `00-meta.yml`, is a field somebody has to
remember, and the store's own history shows it being dropped.

For a reviewer: `aging.py` is the whole check and is where to start.
The three call sites are one function call each.

## Changes

| File | What it now does |
| ---- | ---------------- |
| `roady/bin/roady_lib/roadmap/aging.py` | **new**. `Aged`, `Aging`, the two pure functions and the one git reader. Only `read_aging` touches git; `records_to_read` and `aged_plans` are functions of a roadmap and a mapping, as `holders.py` splits |
| `roady/bin/roady_lib/repository.py` | `last_commit_date()`: an ISO committer date, `None` where git holds no commit for the path, `RoadyError` where the repository holds none at all. Never `--follow` |
| `roady/bin/roady_lib/roadmap/reporting.py` | the `Aged plan:` block under the recommendation, the `aged` key in the JSON, and aging warnings joining the block the roadmap's own already use |
| `roady/bin/roady_lib/roadmap/cli.py` | `next` reads it for the recommended task alone; `status` for every ready task |
| `roady/bin/roady_lib/roadmap/listing.py` | `status_lines` takes the aged ids; `_task_id` marks them, with `AGED_MARKER` beside the two markers the module already had. One mark, never two |
| `roady/bin/roady_lib/task/cli.py` | `_run_path` prints the finding lines on stderr after the path, and nothing at all when git cannot be asked |
| `roady/bin/tests/test_aging.py` | **new**, 32 tests: the rules with no repository, and a store with a git history of its own |
| `roady/bin/tests/test_listing.py` | the mark on a listed line, including a duplicate that also aged |
| `roady/bin/tests/test_cli.py` | `next` and `status` through the real entry point, over a committed store and over one git cannot be asked about |
| `roady/bin/tests/test_task.py` | `task path`'s two streams, and a project of its own proving `task check` still finds nothing |
| `roady/doc/reference/roadmap.md` | *An aged plan* under `next`, *An aged plan is a marked id* under `status`, the `aged` JSON key, `aging.py` in the Structure tree |
| `roady/doc/reference/task.md` | *An aged plan, on stderr* under `task path`, and why the roadmap is read twice |
| `roady/doc/toolbox.md` | the three rows, and the line saying which commands need git |
| `roady/README.md` | `repository.py`'s list of what it reads |

### What it looks like

```text
Aged plan:
  T001: plan older than T002's 50-result.md, 2026-08-12T09:14:03+02:00 < 2026-08-20T17:02:11+02:00

v1  ⚠T001  ready  -  Route label note writes
v1  T002   done   -  Land the shared scheduler
```

Both dates in full, as git recorded them. The two routinely fall on
one day, and a line saying a date predates itself would read as a bug
in the tool. They are compared as parsed moments rather than as text,
because `%cI` carries the committer's own offset and a store written
across a timezone or a daylight-saving change does not sort as strings.

### Rules the check encodes

```yaml
only a `ready` task reports
a task with no depends_on costs no git call at all
a plan git holds no commit for is silent — written this session
a neighbour's status is not filtered; a backlog neighbour counts
one finding per (task, neighbour), naming its newest watched file
ties go to 50-result.md — an archive rename dates all three alike
findings ordered by task id, then neighbour id
only the recorded edge is walked; nothing guesses at a coupling
```

## Tests

Both suites, run on the branch. Nothing skipped.

```text
roady:  Ran 515 tests — OK   (460 at baseline; 55 added)
cairn:  Ran 426 tests — OK   (unchanged)
```

Every mechanical gate line, judged against the baseline in `40-log.md`:

```text
roadmap next            exit 0, no aged block on the real store
roadmap status          exit 0, no mark on any id
task path F076          exit 0, stdout exactly one line
task check              "no findings", exit 0
sh .githooks/pre-commit exit 0

grep -rn "aged_plans"          declared once, called once
grep -n "aging.py" .../roadmap.md   in the Structure tree
grep -rn "last_commit_date"    repository.py and aging.py
awk 'length > 80' aging.py     nothing
grep -rn -- "--follow"         4 hits, up from 2 — see below
```

**The `--follow` line.** It was written as "returns nothing" and
already returned two hits on a clean `main`, both prose in unrelated
docstrings; that is recorded in the log as a preparation defect and the
line was left as the plan wrote it. It now returns four: the two new
ones are `last_commit_date`'s own docstring saying `--follow` is never
passed and why. The Boundary holds, and this proves it:

```sh
grep -rn '"--follow"' roady/bin/roady_lib/    # nothing
```

Checked by hand against a synthetic store built with two commits eight
days apart: all three commands report, `task path`'s stdout stays one
line, and every exit code is 0.

## Documentation

Updated: the two reference pages, the toolbox and `roady/README.md`, as
the plan's table names them. Three things the pages had to carry beyond
the mechanics, because each will read as a bug the first time it is met:

- **the date means "last committed", not "last meaningfully edited"** —
  a reformat or a `task organize` sweep ages every ready plan at once
- **the glyph now has three meanings on one board** — the module keeps
  one marker on purpose, and the reference page is where they are told
  apart rather than a second symbol
- **only `depends_on` is walked** — a coupling nobody recorded is not
  caught, and `task touching` is the question that asks the other way

Left alone deliberately: the store's `00-RULES.md`, `instructions.md`
and `schema.yml`. No field was added and none is written, so the
board's own format is unchanged; and `roady/CLAUDE.md`, whose pinned
JSON contracts are `task touching`'s and `task deriving`'s, neither of
which this touches.

## Follow-up

- **Subprocess count on a large board.** `roadmap status` costs
  `ready tasks × dependencies × 3` git calls. Fine on this store; a
  board with hundreds of ready tasks would feel it. The replacement is
  one `git log --name-only` pass over `tasks/`, and it is deliberately
  not built — there is no board to measure it on.
- **`task path` reads the roadmap twice.** One walk would need
  `task_directory` to take a loaded roadmap, which moves that
  function's error into `cli.py`; `paths.py` was outside this task's
  Files to Modify. Cheap, contained, and written down in the reference
  page rather than left to be rediscovered.
- **`cairn context` exits 1 in this repository** — pre-existing, and
  the first instruction of the `task-execute` skill. Recorded as
  friction; not this task's to fix.
