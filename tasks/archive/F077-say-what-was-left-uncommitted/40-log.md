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

## Rework round 1 (under the lead)

The review's six findings, one commit on top of 09f92ef: **78c69d4**,
`fix(roadmap): …`, no footer (09f92ef carries `Closes F077`).

Baseline before the first edit: roady 680 OK, cairn 645 OK.

### What was wrong, and what changed

```yaml
1 place's left half:
  was:   _placement_account read uncommitted_files over the files place
         wrote, so a filled 10-description.md, or a hand-written
         milestone in 00-meta.yml (task-split), printed "left nothing"
         while git showed " M"
  now:   cli._read_account, shared by transitions and place, reads
         uncommitted_files over (*paths, *directories); place names
         roady task ready <ID> (or the next transition by status)
2 guards that survived mutation:
  nested store: NestedStoreTest (store at doc/roadmap in the worked
         repository) — a transition, and accept --sha --dry-run vs the
         real run
  untracked subdirectory: accept --dry-run with an untracked art/x.txt,
         would carry == carried
3 organize's fallback line:
  was:   both sides always; for a task no commit held, git refused the
         source ("pathspec ... did not match")
  now:   carried.left_by_a_move names the sides git status shows
         anything under (commit_paths' rule); the test runs the
         printed line
4 deletions:
  was:   "gone.md" for a file the commit deleted
  now:   "gone.md (deleted)" where every side of a name was deleted, so
         a move is not; a rename in the directory reads as --no-renames
         gives it (old deleted, new carried). New reader
         repository.committed_deletions (diff-tree --diff-filter=D);
         would_carry marks a file not on disk the same way, so a dry
         run still names what the real run carries
5 place <unplaced> --milestone none:
  was:   ValueError from max() over no writes in report_placement
  now:   max(..., default=0): "T005: none", then "nothing to commit;
         T005 is already placed there ...", exit 0
6 docs: roady/CLAUDE.md and the reference's hook-variable paragraphs
  keep the reasoning (one rule, -C alone, no caller can get it wrong),
  drop the F077/F080 references, and say narrowing is a change of its
  own; README's "an amend" is "a pathspec commit"
```

Reference: the carried/left definitions (task directory, the deleted
mark), place's left line, the no-op for `--milestone none`, organize's
narrowed pathspec. task-create § 6: the end of the skill is one `left`
line, the description, naming `roady task ready <ID>`; any other is a
field place did not commit. Skill version left at 2.3: the same
unlanded change.

### Mutations, each alone, test_store_report.py run, reverted

```yaml
M1a place's account with left emptied:        2 fail — reorder, filled
                                               description
M1b left read over the written paths only:    the same 2
M2 diff-tree without --relative:              2 fail — both nested tests
M3 uncommitted_files without removeprefix:    1 fail — nested dry run
M4 status without --untracked-files=all:      1 fail — untracked art/
M5 move pathspec back to both sides:          2 fail — pure, and the
                                               printed line run
M6 no deleted mark:                           3 fail
M7 would_carry ignores what is not on disk:   1 fail — deletion dry run
M8 max() without default:                     1 error — the no-op test
M9 deleted when any side is (moves marked):   10 fail
```

The script restored each file in a finally; the ten original strings
were counted back (10) before the final run.

### Validation

```yaml
roady suite:  Ran 690 tests, OK (680 + 10)
cairn suite:  Ran 645 tests, OK
bin/cairn adr check:    no findings
roady task check:       no findings
hook:         ran on 78c69d4: both suites OK, task check no findings
```

Seen and left, not in the brief: a no-op `place` prints "nothing to
commit; … its files are unchanged" even where the task's `00-meta.yml`
is ` M` (a reorder to where the task already is, after a preparer's
edit) — the sentence stands in for both halves, and its left half is
then not true. Fixed in round 2.

## Rework round 2 (under the lead)

One item: that sentence. Third commit, **8c01c1c**, `fix(roadmap): stop
calling files unchanged while git shows them left`, no footer.

```yaml
was:  report_commit and report_placement_commit printed "nothing to
      commit; <ID> is already <...> and its files are unchanged" with
      no reading of git; _account and _placement_account returned None
      on a no-op
now:  _read_account takes written=None: nothing carried, the left half
      read over the paths and the task's directory as after a commit.
      report_nothing_committed, shared by both callers: nothing left ->
      today's sentence; something left -> "nothing to commit; <ID> is
      already <...>" and the left lines
place: the account is read over every file the placement planned to
      write (the commit holds only the changed ones, so carried is the
      same), so a no-op beside a hand edit to the list names the list,
      with its pathspec commit
callers:
  transitions (ready/start/review with nothing to commit, start on an
      in-progress task), merged accept: report_commit. A transition's
      commit names the task's directory in every tier, which is what
      the left reading covers, so it can never have something left and
      nothing committed; with a " M" file each commits it instead
  place no-op: report_placement_commit — the shape that occurs
  landing accept: always commits (the status changes); a stopped
      landing prints no account, as before
```

Tests (43 in test_store_report.py, +2): ready/start/review on a task
already in that status with a ` M` description — no "nothing to
commit", carried `10-description.md`, left nothing, store clean; place
no-op beside a ` M` `00-meta.yml` — the last two lines are the sentence
without "unchanged" and `left …: roady task start T001 commits it`, HEAD
unchanged. Changed: the no-op over a hand-edited list now asserts no
pre-write `git -C` line and the list's left line with its commit; the
nothing-to-commit test asserts the whole sentence.

Mutations (the round-1 script, extended; all thirteen re-run):

```yaml
R2a no-op's left half not read (uncommitted -> ()):  2 fail — both
                                                      place no-op tests
R2b nothing-committed always claims unchanged:       the same 2
R2c place reads left over changed paths only:        1 fail — the list
                                                      no-op
M1a-M9 (round 1):                                    each still fails
```

Reference: "Always printed" says when the sentence holds both halves,
with the shape that does not, and why a transition never prints it;
place's no-op paragraph points to it.

```yaml
roady suite:  Ran 692 tests, OK
cairn suite:  Ran 645 tests, OK
hook:         ran on 8c01c1c: both suites OK, task check no findings
```

Lead, before the accept: `a4dab98` on `8c01c1c` makes `task new`'s
00-meta.yml line say `place` commits it only when it changes the
milestone, `task ready` otherwise (the re-check's nit; its test pins
the line). Tip: `a4dab98`.
