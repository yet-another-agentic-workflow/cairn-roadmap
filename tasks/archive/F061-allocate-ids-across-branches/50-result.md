# Result

## Commit

```text
feat(meta): allocate task ids across every branch and worktree

An id chosen by listing the directory you happen to stand in collides
with one chosen in a parallel worktree, and the collision stayed
invisible: the loader kept the first of a duplicate pair and warned on
stderr, where the board is not read, so the second task was on no
board, in no CSV and in no ranking.

`cairn task new` allocates against every working tree, every local
branch and every remote-tracking ref, and says how many of each it
looked at. A branch checked out somewhere is read from that working
tree rather than from its commit, so renaming a directory clears a
finding instead of waiting on the commit the finding blocks. The task
arrives in the shape schema.yml declares, with the four fields the
command knows filled and every field that needs judgement empty.

A duplicate that gets in anyway is now loud in both places it can be
seen: both tasks get a marked line on the board rather than the second
being dropped, and `task check` reports it, so the pre-commit hook
blocks a commit while it stands.

Closes F061
```

## Summary

Two halves, and they share one reader.

**Allocation.** `cairn task new --type F --slug <slug> --title "<title>"`
sweeps four kinds of source — every working tree's task directory on
disk, every local branch no worktree holds, every remote-tracking ref —
and takes the next id one past the highest of that kind. It writes the
directory in `backlog/` with `00-meta.yml` and `10-description.md` in the
shape `schema.yml` declares, and fills exactly four fields: `id`,
`title`, `status`, `created`. Thirteen arrive empty, because a default
score cannot be told apart from a judged one. `--dry-run` prints the id
and both paths and writes nothing.

**Detection.** A duplicate id used to be dropped from the model, so the
second task was on no board and the only sign of it went to stderr. The
loader now keeps it, `roadmap status` gives it its own line directly
after its twin with `⚠` on both ids, and `task check` reports the same
duplicate as a third finding kind over the same sweep. Exit 2, so the
pre-commit hook blocks a commit while it stands.

Two properties are worth knowing before reading the code, because both
are forced rather than chosen:

```yaml
a_checked_out_branch_is_read_from_its_working_tree: >-
  not from its commit. Otherwise an agent renaming a directory to clear
  a collision would still be reported against its last commit, and the
  finding would block the commit that clears it. It is the more
  truthful answer anyway — the working tree is what that branch commits
  next — and a test drives exactly that sequence.
the_loser_sits_beside_Roadmap.tasks_and_not_in_it: >-
  the dict stays keyed by id and `Roadmap.task(id)` still answers with
  the first, so dependency resolution, the milestone lists, the CSV and
  the ranking are untouched. Making the defect *visible* only needs the
  board and the guard.
```

## Changes

### The tool

| File | What it now does |
| --- | --- |
| `bin/cairn_lib/repository.py` | `branches()`, `tree_directories()`, `worktrees()`; `worktree_holding()` is three lines over the last of those, and one porcelain record parser serves both |
| `bin/cairn_lib/roadmap/schema.py` | new: reads what `schema.yml` declares — field order and types, description headings, id prefixes — and raises `RoadmapError` naming the key when it does not |
| `bin/cairn_lib/roadmap/loading.py` | keeps the loser of a duplicate pair, and `read_yaml_mapping` is now shared with `schema.py` |
| `bin/cairn_lib/roadmap/model.py` | `Roadmap.duplicates` and `duplicates_of(id)`, beside the dict |
| `bin/cairn_lib/roadmap/listing.py` | a duplicate is its own line after its twin, both ids marked |
| `bin/cairn_lib/task/ids.py` | new: what an id is, `sweep()` as the only reader, `next_free()` and `conflicts()` as pure functions over its claims |
| `bin/cairn_lib/task/new.py` | new: `allocate()`, `render_meta()`, `render_description()` pure; `create()` the only writer |
| `bin/cairn_lib/task/paths.py` | imports `TASK_ID` from `ids.py`, which is the module that owns it |
| `bin/cairn_lib/task/cli.py` | the `new` command and its output; `check`'s third finding and its line of advice |
| `bin/cairn_lib/task/__init__.py` | the group docstring no longer claims it never writes |

`schema.yml` is read and never edited: no field added, no order changed.

### The tests

| File | What it covers |
| --- | --- |
| `bin/tests/test_task.py` | +36 tests: what an id is, `next_free` and `conflicts` over lists of `Claim`, the sweep against a repository with worktrees of its own, the schema accessors and their refusals, both rendered files, `create` end to end, the printed block, and the CLI on the paths that refuse or rehearse |
| `bin/tests/test_listing.py` | a duplicate pair: kept by the loader, two marked lines, four fields each, and the warning naming the other directory |
| `bin/tests/test_cli.py` | `write_task` takes a `name`, so a fixture can put two directories on one id |

### The documents

| File | What changed |
| --- | --- |
| `bin/doc/task.md` | a `task new` section — where the id comes from, why not a gap, why the fields are empty, what it does not do — the third finding and why it leads with the id, the structure tree, the tests note |
| `bin/doc/roadmap.md` | what a marked line means and why a line rather than a summary, `schema.py` in the structure, where the loser is carried |
| `bin/README.md` | `new` exists today; what `repository.py` reads, and why in the plural |
| `doc/roadmap/00-RULES.md` | the allocation section says what is true now, and the never-list gains "invent a value that needs judgement" and "stage what it wrote" |
| `doc/roadmap/skills/task-create.md` | step 3 and Output name the command; the id is explicitly not the agent's to choose, and the empty fields are explicitly the agent's to fill |

No ADR: nothing here decides anything that outlives the tool. The two
rules that could have been ADR-shaped — one past the highest, and read
the working tree not the commit — are properties of a command, and both
are recorded in `00-RULES.md` where the workflow's rules live.

## Tests

```text
python3 -m unittest discover -s bin/tests     234 tests, OK  (was 162)
```

The done gate, run in this worktree:

```text
bin/cairn task new --help                     names --type/--slug/--title/--dry-run
bin/cairn task new ... --dry-run              F073, nothing written
git status --porcelain                        unchanged by the line above
bin/cairn task new --type X ...               exit 1, "not a task type"
bin/cairn task new --slug "Not A Slug" ...    exit 1, "not a slug"
bin/cairn task check                          "no findings", 0
bin/cairn task organize                       "nothing to move", 0
bin/cairn roadmap status | wc -l              129, unchanged
bin/cairn roadmap status 2>&1 >/dev/null      no warning of any kind
bin/cairn roadmap next                        still recommends
```

`F073` is the id the plan predicted from the id space it measured, which
is the end-to-end read: the dry run exercised the whole sweep over four
working trees and every ref of this repository.

Checked by hand, and then removed: a second directory claiming `F061` in
this working tree. `task check` reported it as one finding naming both
directories and exited 2; `task new` still allocated an unrelated `T022`
while it stood, which is the boundary that creating a task must not be
blocked by a defect it has nothing to do with.

Nothing under `frontend/` or `backend/` is touched, so neither
toolchain's gate applies.

## Documentation

Updated, all in the same pass: `bin/doc/task.md`, `bin/doc/roadmap.md`,
`bin/README.md`, `doc/roadmap/00-RULES.md`,
`doc/roadmap/skills/task-create.md`.

Left alone deliberately:

```yaml
doc/roadmap/instructions.md: >-
  says nothing about how an id is chosen, so there was nothing to
  correct. It names the tier rule and `task accept`, both unchanged.
doc/architecture/things-that-bit-us.md: >-
  the `git ls-tree -d` surprise is a fact about one function's return
  value, and it is recorded in that function's docstring — beside its
  subject. The cross-cutting file is for traps that span the wire or
  the data model.
doc/roadmap/schema.yml: >-
  read, never written, as the boundary requires.
```

## Follow-up

```yaml
task_place_writes_the_milestone: >-
  F063 already owns it. `task new` leaves `milestone:` empty and does
  not touch `doc/roadmap/milestones/`, so a task created by the command
  is unplaced until that lands or someone edits both by hand.
the_boards_ranking_still_ignores_a_duplicate: >-
  the loser is on the board and in no ranking, so `roadmap next` cannot
  recommend it and its milestone still shows one slot for two tasks.
  That is deliberate — the state is a defect to be renamed away, not
  one to be ranked — but it means the *only* pressure to fix it is the
  pre-commit hook. Worth a look if a duplicate ever survives a while.
a_slug_renamed_on_one_branch_reads_as_a_duplicate: >-
  and correctly, since `schema.yml` says a slug should stay stable
  after creation. If that turns out to bite during a rebase, the escape
  is `git commit --no-verify` as for every other finding.
```

## Friction

```yaml
the_done_gate_had_a_check_that_could_not_fail: >-
  `grep -c "new | path" bin/README.md   # new is not planned` counts the
  command-tree line, which lists `new` before `path` whether the command
  exists or not. It printed 1 before the change and 1 after. The prose
  above the tree is what says which commands exist today, and I updated
  that by eye instead. A gate line that cannot distinguish the two
  states reads as coverage it does not have.
two_numbers_in_the_plan_were_wrong_in_the_same_way: >-
  "fourteen fields empty" and "11 ms" were both written down as
  constants during preparation and both turned out different once
  derived or measured (thirteen, 26 ms). Neither cost anything, because
  the code derives both — but the plan asserting a number the code is
  supposed to derive gave two chances to be wrong and one to be caught.
running_it_is_what_found_the_design_error: >-
  the conflict finding was correct and unreadable — 350 characters
  naming one committed task eight times. Nothing in the plan or the
  tests would have shown it; driving the real command against the real
  repository with a real duplicate did, in one line of output. The
  fixture-shaped tests I had written first all passed.
the_plan_named_three_functions_for_what_they_read: >-
  `worktree_roots`, `claims`, and an `allocate` taking two roots. All
  three had to be renamed or resignatured during execution, and each
  time for the same reason: the name described the input rather than the
  answer. Cheap to fix, and it did not change the design — but the
  module sketch is the part of a plan that reads as settled and turned
  out not to be.
```
