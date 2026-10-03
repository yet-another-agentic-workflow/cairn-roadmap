# Log

## Launch (under a lead)

Worktree detached at main 8315608, branch
`feat/F077-say-what-was-left-uncommitted` cut from it. The lead's brief
took over the status changes (`task start`, `task review`), the store
commit and the commit in this repository; see 50-result.md.

### The plan's references, re-checked against what F080 left

```yaml
task start:
  where:   task/cli.py _run_start, through _run_transition — as planned
  refuses: transition.start_refusals, by status and by tier, before any
           read; it never moves a directory (backlog/ and archive/ are
           refused, an in-progress task is already in the working set)
  effect:  gets the report through _run_transition with no code of its own
merged accept:
  where:   task/merged.py (read, refusals, plan, perform) and
           cli._run_accept_merged
  printer: report_merged prints the block before the write; the store
           commit line is report_commit's, in cli.py — so merged.py needed
           no edit (the plan's "only if its store commit line is printed
           there" case does not arise)
repository: commit_named and commits_brought_in exist (F080's, read by
           merged.py only); nothing here uses them
transition.perform: moves whenever change.moves — the status's tier is
           not the directory's — so ready and review move an out-of-tier
           directory; start refuses first
suite command: uv run --python 3.11 --with pyyaml -m unittest discover
           -s bin/tests — as roady/CLAUDE.md (T026) says
```

Line numbers drifted from the plan's Analysis, nothing else:
`commit_paths` 621 (plan 557), `_run_transition` 461 (437),
`report_status_change` 479 (455), `report_commit` 508 (484),
`_run_accept` 525 (501), `report_landing` 719 (646), `_run_place` 634
(561), `report_placement` 753 (680), `_run_organize` 364 (355),
`report_allocation` 822 (749), `accept._steps` 360 (344); the reference's
"stages nothing" is line 454, not 451. No intent in the plan disagrees
with the code F080 left.

### Baseline, before the first edit

```yaml
roady suite:  Ran 649 tests, OK
cairn suite:  Ran 645 tests, OK
BASE:         8315608466118c0dfcaa00d67559ed9b37847bd9
"git diff --name-only BASE -- ':!roady'":           nothing
forbidden writers diff:                             nothing
test_task.py removed lines without splitlines:      0
WORKFLOW.md "milestone's order **uncommitted**, until": line 15
reference 'no roady command commits':               0
reference 'chore(roadmap): place':                  0
reference 'stages nothing':                         line 454
reference 'left nothing':                           0
roady/CLAUDE.md 'carried':                          0
task-create 'roady task ready':                     0
bin/cairn adr check:                                no findings
```

## What the plan left to the executor, and what was chosen

- **The new module is `task/carried.py`** — the vocabulary the output
  prints. Pure: it reads nothing; `cli.py` reads git through three new
  readers in `repository.py` (`committed_files`, `uncommitted_files`,
  `files_under`) and hands the readings over.
- **Paths in `left` lines are the store's**, as the printed `git -C
  <store> commit --` line spells them, so the fallback line can be
  pasted. `organize` gets one `left` line per task, naming the
  destination directory with a trailing slash, and both sides as the
  fallback pathspec.
- **`place` commits only the files whose text it changes**, compared
  before the write. `placement.plan` rewrites the list a task joins with
  identical text on a no-op, and handing every planned write to
  `commit_paths` would commit an unrelated uncommitted edit to that list
  on a placement that changed nothing — against "a placement that
  changes no file commits nothing". Its `git -C … commit --` line is
  printed only when there is a file to commit.
- **`report_landing` takes the account as an optional argument**: the
  two `ReportAcceptanceTest` calls stay as they are, which the gate's
  test_task.py line requires; `None` prints the commit line alone.
- **`accept._transition_of` became `accept.as_transition`**, because
  `cli.py` now reads the accept commit back by the transition's paths.
- **The merged path's `--dry-run` prints `would carry` too.** The plan's
  #10 names `accept --dry-run`; the merged path is the same flag on the
  same command, and leaving it out would be the one dry run that
  cannot answer B018's question.
- **`new`'s #9 lines** say the metadata rides `roady task place <ID>`
  "with the milestone": a task left unplaced has its fields committed by
  `task ready`, which the reference and the skill say.
- **The reference's `task new` "What it does not do"** said it writes two
  files and stops with no `git add`; `new` has committed since before
  this task. Corrected while the section was being edited.

No line count or unpacking in test_task.py or F080's test files had to
change: the suite passed unchanged after the code (649 OK).

## Mutations, each against test_store_report.py

```yaml
M1 Transition.paths back to (source[, destination]):
  fails: test_the_move_rides_the_next_transition_both_sides — HEAD
         lists the task under tasks/ and tasks/backlog/ (probe 2's
         defect, reproduced); and both TransitionPathsTest cases
M2 place commits every planned write, no text comparison:
  fails: test_a_placement_that_changes_no_file_commits_nothing — the
         hand edit to the list was committed as "place T002"
M3 commit_paths stops staging on-disk paths (the B018 shape):
  fails: start and review subtests (carried ['00-meta.yml'], the
         untracked plan missing — and the carried line still agreed
         with git), new, the ignored-file test. ready and accept pass:
         a move's intent-to-add stages the untracked records itself
M4 would_carry ignores the files a move takes along:
  fails: both dry-run tests and the pure would_carry test
M5 carried names lose their de-duplication:
  fails: 7 — every moving transition names both sides twice
M6 NEXT_TRANSITION blocked -> review:     fails: the table test
M7 organize prints no left lines:          fails: the organize test
M8 report_landing prints "left nothing" whatever happened:
  fails: test_a_landing_that_stops_before_the_store_prints_no_account
M9 place never commits:                    fails: 4 place tests
```

Every mutation reverted; the diff was checked clean of them before the
final run.

## Validation

```yaml
roady suite:  Ran 680 tests, OK (649 + 31 in test_store_report.py)
cairn suite:  Ran 645 tests, OK
gate:         every line as expected — see 50-result.md
hook:         the commit ran the tracked pre-commit: both suites OK,
              task check no findings
```
