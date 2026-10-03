# Plan

## Open to veto

Prepared under a lead with the maintainer away. Each question was closed
with the best-grounded default; veto any of them before `task ready`
— except #7, which the maintainer decided on 2026-10-03.
Planned against the code F080 will leave (it lands first, after T026,
F079 and T025); **re-check this plan at launch** — `depends_on: F080`
makes `roady task path F077` warn once F080's result is newer.

| # | Question | Default taken | Grounds |
| - | -------- | ------------- | ------- |
| 1 | What do `review` and `accept` commit today? (description, Q1) | **Answered by the code, not a default.** Both commit the task's **whole directory**, both sides of the move, untracked files included, and leave nothing in it. `WORKFLOW.md`'s review row ("records committed") is right. The row that is wrong is **create's**: the milestone order is not committed by `task ready`, nor by any command — which #7 changes. | Probe (Analysis). `commit_paths` (repository.py 557) stages every on-disk path of the pathspec before a pathspec commit. That staging landed in 3df04e7 at 16:34 on 2026-08-19; keepclone's B018 report predates it (its "trip to the store", b67a66f, is 16:23) and its accept, 91c9c24 at 16:55, ran on the fixed code and carried all five files. |
| 2 | Always printed, or only when something was left? (Q2) | **Always.** Every write reports what it committed and what it left, and "left nothing" is a line. | A line that is sometimes absent cannot be told apart from a roady that never prints it or a check that did not run, and B018's executor needed the positive answer ("did the log ride?"), not silence. One shape for every writer is one word to grep. The cost is one line per command. |
| 3 | Does cairn write the store? (Q3) | **No; this task is roady's alone.** | `bin/cairn_lib` writes nothing but `skills install`'s symlinks; `provider.py` calls only `task touching` and `task deriving`, both read-only; the friction inbox is a different store, outside git, written by hand by agents. The store's own `00-RULES.md` says "`cairn` is read-only over the roadmap entirely". T025 and F079 add no writer. |
| 4 | Where does the report come from? | **From git, after the write**: "carried" is the files the store commit holds under the task's paths; "left" is what `git status` still shows for the paths the command wrote. Never from the plan. | A report derived from what the command meant to do would have printed B018's wrong answer with confidence. Read back from git, the line agrees with `git status` in the store by construction, and a regression of the staging shows up as a non-empty "left". |
| 5 | What does it look like? | Under the existing `<store>: committed <hash>` line, two lines: `carried <files>` (names within the task's directory, each once; a milestone list by its store-relative path) and `left nothing` — or one `left` line per path still uncommitted. `place` prints the same block as a transition: its existing lines, the `git -C <store> commit -- <paths>` it runs, then the committed, carried and left lines. `organize`, which commits nothing, ends its block with one `left` line per task it moved, naming what commits it (#6). A write with nothing to commit keeps one sentence ("nothing to commit; …"), which already says both halves. All on stdout; stderr and exit codes are unchanged. | Inside each command's existing block (AC1). New lines rather than a longer committed line, so a list of five records stays readable; the price is updating the few tests that count lines (Boundaries). |
| 6 | What does a `left` line say commits it? | **The task's next transition, by its status**: `backlog → roady task ready`, `ready` and `blocked → roady task start`, `in-progress → roady task review`, `review → roady task accept`. For a task in a final status, which no transition commits — `organize` moving a hand-finished task into `archive/` — **"no roady command commits it"**, followed by the pathspec `git -C <store> commit -- <paths>` that would, as `report_status_change` already prints one. | Every transition commits the task's whole directory, so the next one is what commits an edit inside it — a fact of the code, not a judgement. With #7 a milestone list is never left by a command, so a final status is the one case with no committer. The status → command table is the store's transitions as F080 leaves them; it is a constant beside `READY_STATUS`, tested as a table. |
| 7 | The milestone order `place` writes: commit it, or report it? | **Decided by the maintainer, 2026-10-03; not open to veto.** `place` commits what it wrote — the list it leaves, the list it joins, and the task's `00-meta.yml` when the field changes — in **one** pathspec commit through `commit_paths`, as the store's identity, message `chore(roadmap): place <ID>` with the title below it, the way `new` commits its skeleton. Moving between two milestones is both lists and the field in that one commit; a reorder within a milestone is the one list; `--milestone none` is the list it leaves and the field. A placement that changes no file's content commits nothing and prints a nothing-to-commit sentence, exit 0. It gains no `--dry-run`, as `ready` and `review` have none. Transitions **never** carry a milestone list. | Keepclone's 11 origins: creation ended with the order uncommitted and no command to commit it. `place` is not part of the review gate: it writes `00-meta.yml` only when the milestone changes, so a reorder never commits a preparer's edits, and the description and plan still ride `task ready` alone. Committing the shared list sweeps in another agent's uncommitted edit to the same file — no more than the hand commit it replaces did, and with every `place` committing, such an edit can only be a hand edit. A transition carrying the list would sweep it under an unrelated task's message, which is why they still do not. |
| 8 | `organize`'s staged move, which no later transition finishes | **A transition commits the task's directory in every tier**, so a move `organize` staged rides that task's next transition, both sides. Paths git has nothing to record for are already dropped by `commit_paths`. | Probe 2: after `organize`, a transition that does not move the task commits the new side alone; the deletion stays staged, the store's HEAD holds the task in two tiers, and `task check` says nothing, because it reads the checked-out tree. `00-RULES.md` says the move rides the status commit. Without this, #6 would have `organize` report "no roady command commits the deletion" — a tool describing a defect it owns. |
| 9 | `new` and the fields filled after it | `new`'s report adds what commits what is filled next: the task's `00-meta.yml` rides **`roady task place`**, the description rides **`roady task ready <ID>`**. `task-create` runs `place` as its last step, after the fields are scored, so its commit carries them. | That is where the review gate is named (AC2): creation leaves the description for `ready`, and F073, B031 and the 2026-09-21 session each found nothing saying whether the rest was meant to ride a later transition. The skill places in § 3 today, before § 4 and § 5 fill `depends_on` and the scores, which would leave them behind the place commit. |
| 10 | `accept --dry-run` | Names the files the store commit **would** carry, read the same way. | The rehearsal is the "trip to the store first" B018 needed, answered without one. |
| 11 | Files git ignores in a task directory | **Neither carried nor left**, and not listed. | `instructions.md` ("Artifacts") has a task ignore its own artifacts on purpose. `git status` does not show them either, so #4 already behaves this way. |
| 12 | Where the code lives | `repository.py`: one or two readers (the files a commit holds under paths; the porcelain status of paths). A **new module** in `task/` — name the executor's — holding the pure part: what was carried and left, and what commits each left path. `transition.py`: #6's table and #8's paths. `cli.py`: the printing, and `place`'s commit in `_run_place` after `placement.perform`, as `_run_new` commits after `create` — `placement.py` stays the pure planner and the writer of files. | One module per concern, pure where it can be: the classification is tested with no git, as `RefusalTest` does for accept. |

## Analysis

### What writes the store, probed

Scratch worked repository with a sibling store copied from
`roady/bin/tests/project/doc/roadmap`, every command run from the
worked repository, `git status` and the store's HEAD read after each:

```yaml
task new:      writes 00-meta.yml, 10-description.md; "create F004"
               commits both; status after: clean
task place:    writes milestones/v1-first/meta.yml and the task's
               00-meta.yml; status after: both " M" (and any hand fill)
               — what #7 changes
task ready:    "ready F004" carries both files as renames
               backlog/ -> tasks/; status after: the milestone list
               still " M" — ready never takes it
task review:   carries 00-meta.yml, and 30-plan.md (its corrected
               content), 40-log.md, 50-result.md, all untracked before
task organize: one staged rename per task ("R"/"RM"); commits nothing
task accept:   carries every file into archive/, including a result
               edited after review and an untracked 60-extra.md;
               another task's staged rename stays staged
```

Probe 2: a task hand-set `ready` in `backlog/`, `organize`, then `task
review` (same tier, no move): the commit carries `tasks/<id>-<slug>/`
only; `D  tasks/backlog/<id>-<slug>/…` stays staged; `git ls-tree HEAD`
lists the task under both tiers; `task check` prints `no findings`.

### Where it is decided and printed (12a5c7b; F080 adds to it)

- `transition.py`: `Transition.paths` (67) — source, plus destination
  on a move; `perform` (107) — status, `organize`, `commit_paths`.
  F080 (#10) makes `perform` move whenever the directory is out of its
  tier, and adds the `in-progress` constant and `start`'s statuses.
- `repository.py`: `commit_paths` (557) returns the hash or None;
  `uncommitted` (302) is whole-tree; `move_path` (183) stages with an
  intent-to-add first.
- `cli.py`: `_run_transition` (437) prints `report_status_change` (455)
  then `report_commit` (484) — shared by `new` ("create"), `ready`,
  `review` and F080's `_run_start`. `_run_accept` (501) prints
  `report_transition` (607), then `report_rehearsal` on a dry run or
  `report_landing` (646), whose first line is the store commit.
  F080's merged path (in `_run_accept`, module `task/merged.py` or as
  named) prints its own store commit line. `_run_place` (561) prints
  `report_placement` (680) before writing, then `placement.perform`
  and nothing else; `placement.plan` (125) emits the field write only
  when the milestone changes, and always rewrites the list it joins —
  with identical text on a no-op. `_run_organize` (355) prints
  one line per move. `report_allocation` (749) ends `new`'s first block
  with the `next: fill them` line, which a test reads as the last line.
- `accept._steps` (344) renders the store step from
  `_transition_of(acceptance).paths`, so #8 reaches accept's printed
  command and its commit through `Transition.paths` alone.

## Implementation Strategy

1. **Read back, don't predict** (#4). After a store commit, read the
   files it holds under the transition's paths; after any write, read
   the porcelain status of the paths written. A pure function turns
   the two readings, the task's id and status into the report's data:
   carried names, and each left path with what commits it (#6).
2. **One printer for the commit half**, called wherever a store commit
   line is printed today: `report_commit`, `report_landing` (only when
   the store step ran), and F080's merged-accept report. `start` gets it
   through `_run_transition` with no change of its own.
3. **One printer for the left half**, used by those and by `place` and
   `organize`.
4. **`Transition.paths` names the task's directory in every tier** (#8).
   The printed `git -C … commit -- …` line is the pathspec the commit
   ran with, so it lengthens with it.
5. **`place` commits** (#7): `_run_place` prints the `git -C … commit
   --` line before writing, as `report_status_change` does, writes,
   then commits the written paths through `commit_paths` with the
   store's identity and prints the commit half (step 2).
6. **`new`** adds the line of #9; **`accept --dry-run`** the carried
   half as "would carry" (#10).
7. **Docs and the skill follow the commands**, and `WORKFLOW.md`'s
   column states what the commands now print.

Rejected: a flag to turn the report on (#2). Rejected: `commit_paths`
returning the list it committed — it would answer from the pathspec,
not from the commit, and its callers would all change; a reader after
it is one call. Rejected: a transition committing a milestone list (#7). Rejected:
`place` committing inside `placement.py` — it would put git into the
module its tests drive with no repository.
Rejected: reporting the deletion `organize` leaves instead of committing
it (#8).

## Files to Modify

```yaml
roady/bin/roady_lib/repository.py:
  the reader(s) of #12, through the existing private helpers so F078's
  environment handling applies
roady/bin/roady_lib/task/transition.py:
  the status -> next transition table (#6); Transition.paths across
  every tier (#8) and its docstring; the module docstring
roady/bin/roady_lib/task/<new module>.py:
  carried / left / what commits each; docstring says what it refuses:
  to write, stage or commit anything
roady/bin/roady_lib/task/cli.py:
  report_commit, report_landing, _run_place (the commit of #7) /
  report_placement, _run_organize, _run_new's hint, the accept dry
  run, F080's merged report; the module docstring and add_group's
  description (place now commits)
roady/bin/roady_lib/task/<F080's merged module>:
  only if its store commit line is printed there rather than in cli.py
roady/bin/tests/test_store_report.py (new):
  the claims below; a new file, beside T026's and F080's edits
roady/bin/tests/test_task.py (and F080's test files):
  only the line counts and unpackings the added lines change
roady/doc/reference/task.md:
  "It says what git it runs" and the accept example (the new lines);
  task place ("stages nothing" and "has no --dry-run" paragraphs:
  it commits the files it wrote, #7, and why no dry run); task
  organize (what it reports, and that the move rides the task's next
  transition); "The whole task directory rides the commit" (every
  tier); the intro paragraph's list of writers
roady/WORKFLOW.md:
  the create row: skeleton, fields and milestone order committed (new,
  then place), the description uncommitted until `task ready`; review
  and accept rows say what the commit carries; the two-repositories
  paragraph names place among roady's commits; F080's start row if its
  column needs it
roady/CLAUDE.md:
  "Writing to a store": every writer reports what it carried and left,
  through the shared printers; a new writer uses them
roady/skills/task-create.md:
  `roady task place` moves from § 3 to the last step, after § 5's
  scores (#9); Output: new commits the skeleton, place commits the
  fields and the order, the description rides `roady task ready`;
  Version bump (after T025's, which edits § 1)
```

## Task Checklist

1. **At launch**: confirm F080 landed and read `_run_start`, the merged
   path and the function printing its store commit; confirm T026's
   suite command. Where they differ from Analysis, correct this plan
   and say so in `40-log.md`. Baseline: the suite and the gate's
   mechanical lines, into `40-log.md`.
2. The reader(s) in `repository.py`.
3. `transition.py`: the table (#6) and the paths (#8).
4. The new module.
5. `cli.py`: the printers and their callers.
6. Prove, one test per claim, driving `main([...])` against temporary
   worked repositories with a sibling store (never the fixture project,
   never this repository); the mechanism is the executor's:
   - `new` names both files it wrote as carried, says left nothing, and
     names `roady task ready <ID>` as what commits the fields filled
     next
   - `ready`, `review` and `start` name every file their commit holds,
     untracked records included, and say left nothing; afterwards the
     store's `git status` for that task's directory is empty — the
     line agrees with git
   - `accept` names `40-log.md` and `50-result.md` written untracked,
     and the archived `30-plan.md` holds the content written after the
     last commit — the superseded plan is never what is archived
   - `accept --dry-run` names the same files the real run then
     carries, and writes nothing in either repository
   - F080's merged accept prints the same two halves
   - `place` into a milestone commits the list it joined and the
     task's `00-meta.yml` in one commit as the store's identity,
     subject `chore(roadmap): place <ID>`, and says it carried both and
     left nothing; nothing else in the store is in that commit
   - `place` from one milestone to another commits both lists and the
     field in that one commit
   - a reorder within a milestone commits the list alone; an
     uncommitted edit to the task's `00-meta.yml` stays uncommitted
   - a placement that changes no file commits nothing, says so, exit 0,
     the store's HEAD unchanged
   - another task's uncommitted edit, in its own directory, is neither
     committed nor named by `place`
   - a refused `place` writes and commits nothing (as today)
   - `organize` names each task it moved as left, with that task's next
     transition, or "no roady command" for a final status
   - after `organize` and a transition that does not move the task, the
     store's HEAD holds the task in one tier and nothing is staged for
     it (#8)
   - another task's staged change is neither committed nor named
   - a transition with nothing to commit prints the one sentence, exit 0
   - a file the task directory's `.gitignore` excludes is not named
   - `task-create`'s steps run in order leave only `10-description.md`
     modified in the store — checked by reading the skill against the
     command, not by a test
   - with no git: the status → next transition table, every status,
     final statuses answering none; and the pure classification
   - a landing that stops before the store step prints no carried line
     and its stderr block is unchanged
7. The docs in Files to Modify.
8. The done gate; `50-result.md`; the store edits below listed in it
   for the lead.

## Boundaries

- **No command commits anything it does not commit today**, except
  #7 — `place` commits exactly the paths it wrote — and #8, the
  other-tier side of the same task's directory. `organize` still
  commits nothing, and **no transition ever commits a milestone list**.
  That is what keeps the review gate: a prepared task's description and
  plan are committed by its own transition and by nothing else.
- **No writer changes what it writes.** `placement.py`, `tiers.py`,
  `new.py` and `landing.py` are not edited — `place`'s commit is in
  `_run_place`; `commit_paths` keeps its behaviour (pathspec-limited,
  staging on-disk paths only).
- **Output is added to, never reworded.** Every existing stdout line
  stays as it is — but for the printed `commit --` pathspec, which #8
  lengthens — and stderr, refusals and exit codes are unchanged,
  including `report_landing`'s failure block and `report_refusals`.
- **`task touching` / `task deriving` JSON is untouched** (roady
  CLAUDE.md: cairn reads it).
- **`roady_lib/cli.py` and `configuration.py` are not edited**; no
  command gains a flag (#2, #7).
- **`repository.py`**: readers only. `HOOK_VARIABLES`, `_environment`
  and `present_files` are F078's.
- **cairn is not touched** (`bin/`, `skills/`, `doc/`, the top-level
  `CLAUDE.md`).
- **`test_task.py`**: no assertion is removed or weakened; only a line
  count or an unpacking that an added line changes is updated, each
  listed in `40-log.md`. The same for F080's test files.
- **Other tasks' text**: `## Tests` in `roady/CLAUDE.md` and in the
  reference is T026's; `roady/doc/toolbox.md` and `task-create` § 1
  are T025's; F080's rows and paragraphs are edited only where they
  state what a write commits.
- **No store file** is edited by the executor (below).

## Store edits, for the lead

```yaml
00-RULES.md, "What the roadmap tooling may not do":
  the "stage what it wrote" and "commit or push on the maintainer's
  behalf" entries describe the opposite of the code — new, ready,
  review, accept (and start) — and now place — stage and commit;
  accept runs the merge.
  F080's plan found the same; one store commit can correct both, and
  say that every writer reports what it committed and left.
00-RULES.md, "Milestone and order change together", and
instructions.md, "Updating Metadata" (the place bullet):
  place writes the field and the order together *and commits them*.
00-RULES.md, "cairn is read-only over the roadmap entirely": true;
  keep.
```

## Definition of done

Each line is judged against the baseline in `40-log.md`. `BASE` is
the merge base, so a sibling task landing on `main` moves none of them.

```sh
BASE=$(git merge-base main HEAD)
(cd roady && uv run --python 3.11 --with pyyaml -m unittest discover -s bin/tests)
                                                  # all green
git diff --name-only "$BASE" -- ':!roady'        # nothing
git diff --name-only "$BASE" -- roady/bin/roady_lib/task/placement.py \
  roady/bin/roady_lib/task/tiers.py roady/bin/roady_lib/task/new.py \
  roady/bin/roady_lib/task/landing.py roady/bin/roady_lib/cli.py \
  roady/bin/roady_lib/configuration.py           # nothing
git diff "$BASE" -- roady/bin/tests/test_task.py \
  | grep '^-[^-]' | grep -vc 'splitlines'        # 0
grep -nF "milestone's order **uncommitted**, until" roady/WORKFLOW.md
                                                  # nothing (baseline 15)
grep -c 'no roady command commits' roady/doc/reference/task.md
                                                  # >= 1 (baseline 0)
grep -c 'chore(roadmap): place' roady/doc/reference/task.md
                                                  # >= 1 (baseline 0)
grep -n 'stages nothing' roady/doc/reference/task.md   # nothing (baseline 451)
grep -c 'left nothing' roady/doc/reference/task.md   # >= 1 (baseline 0)
grep -c 'carried' roady/CLAUDE.md                # >= 1 (baseline 0)
grep -c 'roady task ready' roady/skills/task-create.md  # >= 1 (baseline 0)
```

## Risks

- **F080 lands in another shape.** The merged path's printer, the
  `start` statuses (#6's table) and `perform`'s move are F080's. What
  shows it: the launch step, and the aged-plan warning `depends_on`
  raises.
- **`place` sweeps a shared list** (#7). An uncommitted hand edit to
  the same milestone list rides the place commit under this task's
  message. What shows it: the carried line names the list, and `git
  show` in the store the hunk; the place tests bound the rest.
- **A preparer re-placing a task into another milestone** commits the
  task's `00-meta.yml` with its uncommitted preparation edits — the
  re-scored `ai_confidence`, `depends_on` — before the maintainer's
  read. The report prints `carried 00-meta.yml, milestones/<m>/meta.yml`
  and `left nothing`: it names the file, not the lines. The description
  and the plan are not touched, and a reorder within the milestone
  writes no `00-meta.yml`. `task-prepare` does not call `place`.
- **`task-create` placing before scoring** leaves the scores behind the
  place commit; moving `place` to the skill's last step (#9) is what
  prevents it, and a session following an older copy of the skill
  shows it as a modified `00-meta.yml` with no report naming it.
- **#8 commits a directory of the same name left in another tier** —
  a duplicate the store already holds. What shows it beforehand:
  `task check`'s duplicate-id finding; the test that another task's
  staged change stays out bounds the rest.
- **A consumer reads these commands' stdout by line.** No consumer in
  cairn does (it reads only the JSON of `touching` and `deriving`);
  tests that count lines are the ones to update.
- **The printed `commit --` line lengthens** with three tier paths. It
  stays the pathspec that ran, which is the property it is printed for.
- **`git status --porcelain` collapses an untracked directory** into one
  entry unless told otherwise, so a dry run reading it could name a
  directory where the real run names files. The dry-run claim is what
  catches it.
- **Merge conflicts** with T025 (task-create skill) and F080 (reference,
  WORKFLOW, roady CLAUDE.md): different sections; whoever lands second
  rebases.
