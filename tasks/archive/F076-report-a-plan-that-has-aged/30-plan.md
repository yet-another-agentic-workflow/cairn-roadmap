# Plan

## Analysis

### What answers this today

Nothing. No module in roady compares two records' dates, and no command
reads when a file in the store was last committed.

The pieces are all there:

```yaml
roady/bin/roady_lib/repository.py:
  every git call goes through it; nothing yet asks "when was this path
  last committed"
roady/bin/roady_lib/roadmap/holders.py:
  the shape to copy — read_holders() is the only function touching git
  and turns a RoadyError into one warning; holders_by_task() is pure
  and is tested with no repository at all
roady/bin/roady_lib/roadmap/reporting.py:
  render_text() and build_payload() for `roadmap next`; already has a
  Warnings block fed from roadmap.warnings
roady/bin/roady_lib/roadmap/listing.py:
  OUT_OF_ORDER_MARKER / DUPLICATE_MARKER — the same glyph twice, and the
  module says why: "both say 'this line needs attention', and a second
  symbol would be one more thing to learn"
roady/bin/roady_lib/task/cli.py:_run_path (line 219):
  prints one line through paths.task_directory(), which loads the
  roadmap itself and returns a string
```

### The two dates, measured in the real store

```sh
git log -1 --format=%cI -- tasks/archive/F067-.../50-result.md
  -> 2026-08-19T10:44:57+02:00     # the `task accept` commit
git log --follow -- .../30-plan.md
  -> 2026-08-19T10:44:57, 2026-08-19T09:43:25
```

`task accept` moves the whole directory with `git mv`, so without
`--follow` every file under an archived task reads as the date the work
was accepted — which is the date this check wants, and `--follow`
refuses a directory anyway. **Do not pass `--follow`.**

Two git behaviours the reader depends on, both verified:

```yaml
a path with no commit:   exit 0, empty stdout   -> None, and silence
a repository with no commit at all: exit 128    -> RoadyError -> warning
```

### Where the reporting has to land, and why not `task check`

`task check` returns `EXIT_FINDINGS` and `.githooks/pre-commit` runs it
(`roady/doc/reference/task.md` § The hook). A finding there would block a
commit, which the acceptance criteria forbid. It is out.

`task path` is the command an executor actually runs — `task-execute`
resolves an id with it and never runs `roadmap next`. Its stdout
contract is one line so that `cat "$(roady task path F076)"/...` works;
stderr is free, and roady already uses it that way
(`roadmap/cli.py:148`: "Consistency warnings go to stderr, so stdout
stays parsable").

### One traversal, not two

`depends_on` is written only in the dependent's `00-meta.yml`. Walking
each `ready` task's own `depends_on` therefore finds both cases in the
description — a neighbour whose result landed, and a neighbour whose
definition or plan moved. There is no reverse walk to build.

## Implementation Strategy

A new `roadmap/aging.py`, built on `holders.py`'s split: **one** function
touches git, everything else is a function of data.

```yaml
aging.py:
  WATCHED_FILES:  ("50-result.md", "30-plan.md", "10-description.md")
                  in that order, which is also the tie-break order —
                  an archive rename dates all three alike, and "its
                  result landed" is the true thing to print
  PLAN_FILE:      "30-plan.md"
  Aged:           frozen; the ready task's id and its plan's date, the
                  neighbour's id, the file of its that moved, and that
                  file's date
  Aging:          frozen; findings + warnings, as Holders is
  records_to_read(roadmap, task_ids) -> ((task_id, filename), ...)
                  pure; what the reader has to ask git about
  aged_plans(roadmap, task_ids, recorded) -> (Aged, ...)
                  pure; `recorded` maps (task_id, filename) -> ISO date
  read_aging(root, roadmap, task_ids=()) -> Aging
                  the only git reader; RoadyError -> one warning, no
                  findings, exactly as read_holders does
```

`repository.py` gains one reader, `last_commit_date(root, path)`,
answering `None` when git holds no commit for that path — an answer, not
a failure, and the module's rule that an exit code is never an answer
still holds because git exits 0 there.

Rules the pure half encodes:

```yaml
only `ready` tasks report
a task with no depends_on costs no git call at all
a plan git has no commit for is silent — it was written this session
  and `task ready` has not committed it yet
a neighbour's status is not filtered: a backlog neighbour whose
  10-description.md moved is F010's case exactly
one finding per (task, neighbour) pair, naming the newest watched file
findings ordered by task id, then neighbour id
```

Three consumers, each in the channel it already has:

```yaml
roadmap next:    read_aging for the recommended candidate only; a block
                 under the recommendation in render_text(), an "aged"
                 key in build_payload(), and the unavailability warning
                 joining the existing Warnings block
roadmap status:  read_aging for every ready task; the id marked with the
                 marker listing.py already uses, and the unavailability
                 warning through _report_warnings, which --quiet covers
task path:       read_aging for that one task; the finding lines on
                 stderr, and *nothing* when git cannot be asked — this
                 command's job is to print a path
```

### Shapes rejected on the way

```yaml
the `updated:` field in 00-meta.yml:
  17 of the store's 25 tasks carry it, the eight without it including
  the four most recently accepted. A field somebody must remember is
  the failure mode this task was filed about
the whole neighbour directory as one date:
  one git call instead of three, but `task place` writes 00-meta.yml for
  pure re-planning and would then age every dependent's plan
50-result.md alone:
  what the description named literally; cannot see F010, where F008's
  preparation changed and no result existed
a new `roady task aged` command:
  cleanly separable, but nothing runs it unless a skill says to — prose,
  which P003 ranks last among guards
a content hash, as F067 uses:
  right there, where a verdict is compared against records nothing else
  dates. Here both sides are files in a git repository whose history
  already answers it, so nothing needs storing
```

## Files to Modify

| File | Why it changes |
| ---- | -------------- |
| `roady/bin/roady_lib/roadmap/aging.py` | **new** — the whole check: the model, the two pure functions, the one git reader |
| `roady/bin/roady_lib/repository.py` | `last_commit_date()`; and the docstring's list of what this module reads gains it |
| `roady/bin/roady_lib/roadmap/reporting.py` | the aged block in `render_text`, the `aged` key in `build_payload`, aging warnings joining the existing block |
| `roady/bin/roady_lib/roadmap/cli.py` | `_run_next` and `_run_status` call `read_aging` and pass what it returns on |
| `roady/bin/roady_lib/roadmap/listing.py` | `status_lines` takes the aged ids; `_task_id` marks them |
| `roady/bin/roady_lib/task/cli.py` | `_run_path` prints the finding lines on stderr after the path |
| `roady/bin/tests/test_aging.py` | **new** — the pure rules with no repository, and a store with a git history of its own |
| `roady/bin/tests/test_listing.py` | the marker on a listed line |
| `roady/bin/tests/test_cli.py` | `roadmap next` and `roadmap status` through the real entry point |
| `roady/bin/tests/test_task.py` | `task path`: stdout still one line, the warning on stderr, exit still 0 |
| `roady/doc/reference/roadmap.md` | a section under `roadmap next` and one under `roadmap status`; `aging.py` in the Structure tree |
| `roady/doc/reference/task.md` | a section under `task path`: what goes to stderr and why stdout is untouched |
| `roady/doc/toolbox.md` | the `roadmap next`, `roadmap status` and `task path` rows gain the clause; the line naming which commands need git |
| `roady/README.md` | the `repository.py` paragraph's list of what it reads |

## Task Checklist

1. `last_commit_date` in `repository.py`, with the two verified git
   behaviours in its docstring: no commit for the path is `None`, no
   commit in the repository at all is a `RoadyError`.
2. `aging.py`: the constants, `Aged`, `Aging`, `records_to_read`,
   `aged_plans`. Pure, and tested before anything calls git.
3. `read_aging`, degrading to one warning the way `read_holders` does.
4. `roadmap next`: the block under the recommendation and the `aged` key
   in the JSON.
5. `roadmap status`: the marker, through `status_lines`.
6. `task path`: the lines on stderr, silent when git cannot be asked.
7. The four test files.
8. The four documents.
9. Run the done gate.

## Boundaries

```yaml
bin/roady_lib/task/cli.py:_run_check and report_findings:
  not touched. `.githooks/pre-commit` runs `task check`, and a finding
  there is EXIT_FINDINGS — a block, which the acceptance criteria forbid

bin/roady_lib/task/cli.py:_run_path's stdout:
  exactly one line, exactly what it prints today. Every skill composes
  `cat "$(roady task path <ID>)"/...`, and a second stdout line breaks
  every one of them

bin/roady_lib/roadmap/ranking.py:
  not touched. An aged plan is a warning; it must not filter, must not
  re-rank, and must still be recommended by `roadmap next`

the JSON of `task touching` and `task deriving`:
  not touched. roady/CLAUDE.md pins both shapes as cairn's contract, and
  cairn degrades to a warning rather than failing on a renamed key

the store's schema.yml and every 00-meta.yml:
  no new field, and none written. The date is read from git. The roadmap
  group's parser says "No roadmap file is ever written" and that stays true

git's --follow:
  never. The `task accept` rename is what makes an archived neighbour
  read as "landed on this date", which is the date being asked for

the exit code of every command touched:
  unchanged. `roadmap next` keeps 2-when-nothing-to-recommend, `status`
  and `path` keep 0

bin/roady_lib/roadmap/listing.py's column contract:
  the marker goes in front of the id, where the module already puts one,
  so `grep F073` still matches and `grep ' ready '` still answers "what
  is ready?". Not in the status cell, not a sixth column

the dependencies:
  Python 3, PyYAML, git. No fourth
```

## Definition of done

```sh
# roady's suite, then cairn's; both green, nothing skipped
cd roady && python3 -m unittest discover -s bin/tests
python3 -m unittest discover -s bin/tests

roady/bin/roady roadmap next            # exit 0, no aged block
roady/bin/roady roadmap status          # exit 0, no marker on F076
roady/bin/roady task path F076 2>/dev/null   # still exactly one line
roady/bin/roady task check              # "no findings", exit 0
sh .githooks/pre-commit                 # exit 0

grep -rn "aged_plans" roady/bin/roady_lib/     # declared once, and called
grep -rn -- "--follow" roady/bin/roady_lib/    # returns nothing
grep -n "aging.py" roady/doc/reference/roadmap.md   # in the Structure tree
grep -rn "last_commit_date" roady/bin/roady_lib/    # repository.py, aging.py
awk 'length > 80' roady/bin/roady_lib/roadmap/aging.py   # returns nothing
```

The store F076 sits in has one task left on the board and nothing
`ready`, so the real store proves silence and nothing else. What has to
be proven beyond that is the test suite's:

```yaml
- a ready task whose plan predates its dependency's 50-result.md is
  reported, and the line names both ids, both dates and that file
- the same store with the two dates the other way round reports nothing
- a dependency whose 10-description.md moved after the plan reports too,
  which is F010; a dependency in `backlog` is not exempt from it
- a task that is not `ready` never reports, whatever its neighbours did
- a ready task with an empty depends_on asks git nothing
- a plan git has no commit for is silent
- one finding per neighbour, naming 50-result.md when an archive rename
  dated all three files alike
- a store that is not a git repository: `next` and `status` print their
  board plus one warning, `task path` prints its line and nothing else,
  and all three exit as they do today
- `task path`'s stdout is one line whether or not the plan aged
- `roadmap next --json` carries the finding, and its existing keys are
  unchanged
- `task check`'s findings and exit code are what they were
```

## Risks

```yaml
subprocess count:
  ready tasks x dependencies x 3 git calls on every `roadmap status`.
  Fine on a 25-task store; a 300-task board with many ready tasks would
  show it as `status` becoming visibly slow. The replacement is one
  `git log --name-only` pass over tasks/, and it is deliberately not
  built — there is no board to measure it on yet

a store-wide commit:
  a reformat or a mass `task organize` sweep touches every task and ages
  every ready plan at once. It is a warning and the reader judges it,
  which is the criterion; but the first time it happens it will look
  like a bug. The reference page has to say the date means "last
  committed", not "last meaningfully edited"

the marker's second meaning:
  the same glyph now says "duplicate id" and "aged plan" on a
  `roadmap status` line. That is the module's own stated reasoning — one
  symbol for "this line needs attention" — and the reference page is
  where the ambiguity gets resolved. If the maintainer reads the board
  and cannot tell which it was, the answer is a section, not a glyph

stderr on `task path`:
  a caller doing `2>&1` into a variable would capture the warning. No
  skill does; the test asserting stdout is one line is what would catch
  a regression, and the toolbox row says the warning is on stderr

the wrong git:
  the store is its own repository, usually a sibling of the checkout.
  The reader takes `roadmap.root`, as `read_holders` does — never
  `configuration.root`, which would ask the worked repository about
  paths it does not hold
```
