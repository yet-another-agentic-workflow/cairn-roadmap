# Plan

## Open to veto

Prepared under a lead with the maintainer away. Each question was closed
with the best-grounded default; veto any of them before `task ready`.

| # | Question | Default taken | Grounds |
| - | -------- | ------------- | ------- |
| 1 | Does `task start` commit the store? | **Yes**, through `_run_transition` unchanged: status, move, and a pathspec commit of that task's directory, message `chore(roadmap): start <ID>`. | Every command that changes a status commits today (`new`, `ready`, `review`, `accept`); the two that do not (`organize`, `place`) are edits that ride a status commit. Uncommitted, the status edit and `organize`'s staged rename sit in the one index every worktree shares, where any hand commit in the store sweeps them in under the wrong message. The board reads the disk either way, so nothing visible is lost by committing; the cost is one store commit per execution. It also leaves F077 nothing to report for `start` but "committed". |
| 2 | Which statuses does `start` take? | **`ready`, `review`, `blocked`**, and `in-progress` again (a resumed session: nothing to commit, or the records written since). **Refused**, exit 2, nothing written: `backlog` — the refusal names `roady task ready <ID>` — and `done`, `cancelled`, `deprecated`. | The AC names `ready` and `review`; `blocked → in-progress` is the store's own arrow back from a resolved blocker. `backlog → in-progress` is in the store's table too, but `start` commits the directory, so from `backlog` it would commit a plan nobody has read — the review gate F077 says must survive. `ready` first costs one command. `ready` and `review` keep accepting any status: their contract is not this task's. |
| 3 | What does "the hook passes" mean? | `roady task check`, run from the worked repository, reports **no finding about that task**. Findings about other tasks are not `start`'s. | keepclone's tracked hook runs `roady task check` with no id, over the whole store; D018 was blocked a second time by another session's misplaced task. The test drives the entry point the hook runs rather than a hook script — neither roady nor its fixtures ship one that calls it. |
| 4 | When does `accept` take the merged path? | When `HEAD` has **no commit ahead of `main`** (today's refusal condition) **and `--sha` is given**. Anything else takes today's path unchanged, and a `--sha` beside a branch with commits ahead still lands that branch, as now. | The AC names `--sha` as the trigger; `HEAD` having nothing ahead is what accept already reads (`commits_ahead`). Deciding on the named commit alone would change what `--sha` means on a branch that does have work to land. |
| 5 | How is "already on main" verified? | Each `--sha` is read as `<repo>@<commit>` (split at the last `@`). **At least one must name this repository** — `repository_name(root)`, the name accept records by default — and **every one that does must resolve to a commit `main` contains** (`is_ancestor(root, commit, main)`). Entries naming another repository are recorded unverified, as `--sha` is today. A malformed entry, an unresolvable commit, one `main` lacks, or no entry naming this repository: a refusal, exit 2, nothing written. | Only the working directory's repository can be asked (roady CLAUDE.md: never a stored path or an inferred sibling). Requiring this repository's commit is what makes the verification more than a formality, and it catches an accept run from the wrong checkout. |
| 6 | What does the merged path refuse, besides #5? | Only **status not `review`**. Not an unclean tree, a detached `HEAD`, a branch behind `main`, or any landing refusal (home branch missing, held elsewhere, not fast-forwarding). | Those exist because accept merges, switches and deletes in the working tree. The merged path touches none of it, so refusing over them would block a correct accept for a reason that does not apply. |
| 7 | What does the merged path write and print? | **One write**: the store commit, same message shape as a landing accept (`chore(roadmap): accept <ID>`, the title, `Work: <every --sha as given>`, `Closes <ID>`). stdout: the transition, the move, the store commit line, the `Work:` entries, and a line saying **nothing was merged and no branch was switched or deleted**. `--dry-run` prints the same and writes nothing. The footer cross-check reads the named commits of this repository and **warns, never refuses**, when none carries `Closes <ID>`. | The store's rules: the footer is a cross-check that warns and proceeds. On this path it is also the one check that catches a typo naming an unrelated commit `main` happens to hold. One message shape keeps every accept greppable. |
| 8 | Reporting, against F077 | `start` reuses `report_status_change`, `report_commit` and `report_refusals` **unchanged**. The merged path may add one report function of its own, or reuse those two plus one line; `report_transition` and `report_landing` are not edited. | Lead: F077 owns what every store write reports. The "merged nothing" line is the one sentence the AC requires. |
| 9 | Where do the new rules live? | `start`'s statuses and its refusal beside the other transition constants in `task/transition.py`; the merged path in a **new module**, `task/merged.py` (name the executor's), with the module docstring saying what it refuses to do: merge, switch, delete, read a landing. | `accept.py` is already the landing path's (392 lines); the merged path shares its store write and nothing of its branch reading. A reader / judge / writer split as `accept.py` and `placement.py` keep, so the refusals are tested on data with no git. |
| 10 | A task already `in-progress` whose directory is out of its tier — the hand edit's shape (D018, T065) | `start` **moves it**: `transition.perform` runs the move whenever the directory is out of the tier its status implies, not only when the status changed. `ready` and `review` get the same, since they share `perform`. | Today `perform` moves only on a status change, so `start` on that task would commit nothing, move nothing, and leave `task check` failing — the AC broken on the evidence's own case. For `ready`/`review` the change only ever puts a misplaced task where `check` says it belongs. |

## Analysis

### What writes the store today

```yaml
task new:      writes two files, commits them      (_run_transition "create")
task ready:    status, move, commits the directory (_run_transition)
task review:   status, move, commits the directory (_run_transition)
task accept:   status, move, commits the directory, as roady, after the
               merge; Work: and Closes in the message (accept.perform ->
               transition.perform)
task organize: git mv, staged, never committed     (tiers.organize)
task place:    two line edits, neither staged nor committed
```

- `task/transition.py`: `plan` (80) decides with **no precondition on the
  previous status**; `perform` (107) writes the status only when it
  changes, re-loads, `organize`s that one id, then `commit_paths` with
  both sides of a move. `message` (142) is `chore(roadmap): <verb>
  <ID>` plus the title.
- `task/cli.py`: `_run_ready`/`_run_review` (427, 432) are one line each
  into `_run_transition` (437), which prints `report_status_change`
  then `report_commit`. A new command is `_add_<name>_command` plus a
  handler; `--roadmap` comes from `RoadyParser` (`roady_lib/cli.py`),
  and `guesses_repository` must not be set.
- Tiers (`task/tiers.py`): `ready`, `in-progress`, `review` and
  `blocked` share the working set; only `backlog` and the three final
  statuses (`roadmap/model.py: FINAL_STATUSES`) live elsewhere. So
  `start` from an allowed status moves a directory only when it was
  already out of place — a status hand-edited without the move, the
  shape D018 and T065 left.
- `perform` guards the status write **and the move** behind
  `changes_status`. A task hand-set to `in-progress` and left in
  `backlog/` is therefore neither moved nor committed by a transition to
  the status it already has (#10).

### What the hook checks

keepclone's `.githooks/pre-commit` runs `roady task check` with no id.
`_run_check` (cli.py) reports four kinds of finding over the store **as
it is on disk**, not as committed: path references in the worked tree,
`misplaced` (status against tier), duplicate ids across the store's
branches and worktrees, and milestone disagreements. Only `misplaced`
is about status. Probe, in a scratch worked repository with a sibling
store: a `backlog/` task hand-set to `in-progress` exits 2 with "1 task
out of place"; after `organize` it exits 0, `no findings`.

### How accept decides "already reachable from main"

`branch_state` (accept.py 111) reads `commits_ahead(root, "main")` —
`git log main..HEAD`. `refusals` (133) refuses when it is empty, before
anything is written. `--sha` is `action="append"` and never parsed: the
strings go verbatim into `Work:` (`_run_accept`, cli.py 501, and
`store_message`, accept.py 254), replacing the default
`repository_name(root)@<tip>`. Probe: a reviewed task whose commit is on
`main`, `HEAD` on `main`, `--sha <repo>@<that commit> --dry-run`: exit
2, "the tip commit is already reachable from main". `landing.read` then
`landing.refusals` run for every accept, before the dispatch this task
adds.

`repository.py` already has what the verification needs except one
reader: `is_ancestor` (474) raises `RoadyError` — exit 1, not a refusal
— when a revision does not resolve, and nothing reads one commit's
message by name.

`doc/reference/task.md` § "The order is the recovery plan" says that
re-running accept fixes "work on main, task still review". It does not
today: the branch is then level with `main` and refused. The merged path
is what makes that sentence true, with `--sha`.

## Implementation Strategy

**`task start`** is a fourth caller of `_run_transition`, with a
precondition the other three lack. `transition.py` gains the
`in-progress` constant, the statuses `start` takes, and a pure function
answering the refusals for a task (Open to veto #2); `cli.py` gains
`_add_start_command` and `_run_start`, which refuses through
`report_refusals` (exit 2, nothing written) or hands on to
`_run_transition(configuration, id, "start", IN_PROGRESS)`. The one
change below it: `perform` writes the status when it changes, and moves
the directory whenever `change.moves` (#10). No change to `plan`,
`message` or `commit_paths`.

Rejected: a precondition table for `ready` and `review` too, read from
`instructions.md`'s transitions — it changes two commands' contracts
nobody asked about, and the table is prose in the store, not data.
Rejected: `start` without a commit — see #1.

**The merged accept** is a branch in `_run_accept` taken right after
`branch_state`: `HEAD` has nothing ahead and `--sha` is given (#4). It
does not call `landing.read`. The new module reads (parse each `--sha`,
resolve this repository's commits, ask `is_ancestor` against `main`,
read their messages), judges (#5, #6, status), and plans; the one write
is `transition.perform` with accept's message. `store_message` may
change its parameters to what it reads (id, title, work) so both paths
share it; it must produce the same text for a landing accept.

The `already reachable` refusal on the landing path gains one detail
line naming `--sha <repo>@<commit>` as the way to record work `main`
already holds. Its reason line stays as it is.

Rejected: a `--merged` flag — the AC names `--sha`, and the state
(`HEAD` level with `main`) already says which path applies. Rejected:
deciding on the named commit regardless of `HEAD` — #4. Rejected:
recording a normalised (resolved, abbreviated) hash instead of what was
typed — `--sha` is recorded verbatim on the landing path, and two
spellings of one field would be two things to keep true.

**The skill and the docs** follow the commands: `task-execute` names
`roady task start` at the status step and in the contract, and the
reference, toolbox, workflow table and roady's CLAUDE.md each gain the
command and the merged path where they list commands or describe
accept.

## Files to Modify

```yaml
roady/bin/roady_lib/task/transition.py:
  the in-progress constant, the statuses start takes, its refusals;
  perform moves whenever the directory is out of its tier (#10); the
  module docstring ("every skill ends in one" — start begins one)
roady/bin/roady_lib/task/cli.py:
  _add_start_command, _run_start; the merged dispatch in _run_accept;
  the detail on the already-reachable refusal is accept.py's; the
  module docstring and add_group's description name start
roady/bin/roady_lib/task/merged.py (new):
  the merged path: parse, read, refusals, plan; docstring says what it
  refuses to do
roady/bin/roady_lib/task/accept.py:
  the refusal detail; store_message's parameters if shared
roady/bin/roady_lib/repository.py:
  at most one reader: a commit by revision, or None when it does not
  resolve — through the existing private helpers, so F078's environment
  handling applies
roady/bin/tests/test_start.py (new), test_accept_merged.py (new):
  the claims below; new files rather than test_task.py, which T026 and
  this task would otherwise both append to
roady/bin/tests/test_roadmap_option.py:
  MINIMAL_ARGUMENTS gains ("task", "start"): ("F001",) — the walk fails
  by name without it
roady/skills/task-execute.md:
  Input expects; the contract's during line; § 1's status step and the
  "working note" paragraph; § 6's failure paragraph only as far as it
  tells an agent to set in-progress by hand; Version 2.2 -> 2.3
roady/doc/reference/task.md:
  intro paragraph (lists the writers; its "folds it into the commit
  that did the work" is already false and sits in the sentence that
  gains start), the command table, "The transition commands" (start,
  its statuses, its refusal), "Run from inside the store" (start
  answers there), task accept (a subsection for work main already
  holds; "What it refuses"; the recovery paragraph), Structure (the new
  module)
roady/doc/toolbox.md:
  a section for task start (Who: agent, task-execute); accept gains
  the merged path and one example line
roady/WORKFLOW.md:
  a row for roady task start after /cairn:task-execute; accept's row
roady/CLAUDE.md:
  "Writing to a store": task start in the list of writers
```

## Task Checklist

1. Baseline into `40-log.md`: the suite, and the gate's mechanical lines.
2. `task start`: the constants and refusals in `transition.py`, the
   command in `cli.py`, the `MINIMAL_ARGUMENTS` row.
3. Prove, one test per claim, driving `main([...])` against temporary
   repositories (never the fixture project, never this one):
   - from `ready`, `review` and `blocked`, `start` sets `in-progress`,
     the directory is in the working set, and the store's tip commit
     carries that task's directory and nothing else
   - a `ready` task whose directory still sits in `backlog/` is moved
     to the working set, both sides in the one commit (no `backlog/`
     path for it left in `git ls-files`)
   - an `in-progress` task whose directory sits in `backlog/` — the
     hand edit's shape — is moved by `start` and committed, both sides
   - **after `start`, `task check` run from a worked repository whose
     store is a sibling reports nothing about that task and exits 0** —
     on each of the two out-of-place tasks above, which are the cases
     that fail without the move
   - `ready` run on a `ready` task left in `backlog/` moves it too (the
     shared `perform`)
   - another task's staged change in the store stays staged and out of
     the commit; another out-of-place task is not moved
   - `backlog` is refused, exit 2, stderr names `roady task ready`, and
     the store's `HEAD` and the task's files are unchanged
   - each final status is refused the same way
   - `start` on an `in-progress` task with nothing changed says nothing
     to commit, exit 0, `HEAD` unchanged
4. The merged path: the module, the dispatch, the refusal detail.
5. Prove, in a sibling store with a worktree on its own branch (the
   arrangement `LandingCommandTest` builds), one test per claim:
   - with the task's commit on `main` and `HEAD` level with it, `accept
     --sha <repo>@<commit>` exits 0; the task is `done` in the archive;
     the store's commit message carries `Work: <repo>@<commit>` and
     `Closes <ID>`
   - nothing in the worked repository moves: `main`, every branch ref,
     the branch `HEAD` is on, and `git status` are identical before and
     after — the task's branch, if it still exists, is not deleted
   - stdout says nothing was merged, and names no `merge`, `switch` or
     `branch --delete` command
   - a commit of this repository that `main` does not contain is
     refused, exit 2, both repositories unchanged
   - `--sha` naming no commit of this repository is refused the same
     way; so is one that does not resolve, and one with no `@`
   - a status other than `review` is refused on this path too
   - an uncommitted change in the worked tree does not refuse it, and
     is still there afterwards
   - `--dry-run` writes nothing in either repository
   - named commits carrying no `Closes <ID>` warn on stderr and the
     accept proceeds
   - without `--sha`, `HEAD` level with `main` is refused as before, and
     the refusal's detail names `--sha`
   - the refusals of this path, as a pure function over data, with no
     git (as `RefusalTest` does for the landing path)
6. `task-execute`, then the docs in Files to Modify.
7. The done gate; `50-result.md`; the store edits below listed in it
   for the lead.

## Boundaries

- **`landing.py` is not edited.** The merged path runs no `GitStep` but
  the store's commit.
- **The landing path behaves as today**: its refusals, their order, the
  order of its steps, its output and its exit codes. The one change is a
  detail line under "the tip commit is already reachable from main".
  No existing assertion in `test_task.py` is removed or rewritten.
- **`--sha` on the landing path stays unparsed and unverified.**
  Validating it there changes what an accept that works today accepts.
- **`ready`, `review` and `new` gain no precondition.** `transition.plan`
  and `commit_paths` keep their behaviour; `transition.perform` changes
  only as #10 says — a status already in place is still not rewritten,
  and a task in its tier is still not moved.
- **No `report_*` function is edited** (`report_status_change`,
  `report_commit`, `report_transition`, `report_landing`,
  `report_refusals`), and no command gains a "what it left" line. That
  is F077.
- **`roady_lib/cli.py` and `configuration.py` are not edited.** `start`
  takes `--roadmap` from `RoadyParser`, declares no flag of its own, and
  does not set `guesses_repository` (roady CLAUDE.md, "Writing to a
  store").
- **`repository.py`**: at most one new reader. `HOOK_VARIABLES`,
  `_environment` and `present_files` are F078's and stay as they are.
- **`start` reads no working tree** and cuts no branch; `task-execute`
  still runs `git switch -c` itself. It does not check `depends_on`:
  that is the skill's contract, not a tool's answer.
- **`blocked` keeps no command.** Moving into `blocked`, `backlog`,
  `cancelled` or `deprecated` is task-update's or a hand edit, as now.
- **cairn is not touched** (`bin/`, `skills/`, `doc/`, the top-level
  `CLAUDE.md`): T025 and F079 are working there.
- **In `roady/doc/reference/task.md`, `## Tests` is T026's**; in
  `roady/doc/toolbox.md`, the "needs Python 3" sentence is T026's and
  the `roadmap search` row T025's; in `roady/CLAUDE.md`, `## Tests` is
  T026's. Edit around them.
- **`task-execute`**: only the lines named in Files to Modify. Not "Under
  a lead", not the description of `accept` in § 6.
- **No store file** — `00-RULES.md`, `instructions.md`, `schema.yml` —
  is edited by the executor. The lead commits those (below).

## Store edits, for the lead

The store's own rules name the transitions; these are store commits,
not part of the branch.

```yaml
instructions.md:
  "Review Rules": "If changes are required: move task back to
    in-progress" — name `roady task start <ID>`.
  "Review Rules", last paragraph: accept's transition — add that work
    main already holds is recorded with --sha and nothing is merged.
00-RULES.md:
  "Status lives in 00-meta.yml, and a tool writes it": name
    `roady task start` for the move into in-progress; the precondition
    "the tip commit is not reachable from main" gains its exception —
    --sha naming this repository's commit that main contains, in which
    case nothing is merged, switched or deleted.
schema.yml, task-meta.schema.json: no change; no status is added.
```

Found while grounding, and not F080's: both files still describe accept
as amending the work's tip commit and printing the merge for the
maintainer to run (00-RULES.md, that same section and "What the roadmap
tooling may not do"; instructions.md, "Review Rules"), and 00-RULES.md
says nothing but `organize` stages — transitions `git add` too.
`roady/doc/reference/task.md` describes what the code does now (accept
lands the branch and commits the store). The lead may fold the
correction into the same store commit.

## Definition of done

Each line is judged against the baseline in `40-log.md`. `BASE` is
`$(git merge-base main HEAD)`, so a sibling task landing on `main`
moves none of them.

```sh
cd roady && python3 -m unittest discover -s bin/tests   # all green; the
                                    # command roady/CLAUDE.md names, if
                                    # T026 has changed it by then
roady/bin/roady task start --help >/dev/null; echo $?   # 0 (baseline 2)
grep -n 'status: in-progress` in `00-meta.yml`' roady/skills/task-execute.md
                                                    # nothing (baseline 108)
grep -n 'working note' roady/skills/task-execute.md # nothing (baseline 110)
grep -c 'roady task start' roady/skills/task-execute.md   # >= 2 (baseline 0)
grep -lF 'task start' roady/doc/toolbox.md roady/doc/reference/task.md \
  roady/WORKFLOW.md roady/CLAUDE.md                 # all four (baseline none)
git diff --name-only "$(git merge-base main HEAD)" -- ':!roady'
                                                    # nothing
git diff --name-only "$(git merge-base main HEAD)" -- \
  roady/bin/roady_lib/task/landing.py roady/bin/roady_lib/cli.py \
  roady/bin/roady_lib/configuration.py              # nothing
git diff "$(git merge-base main HEAD)" -- roady/bin/tests/test_task.py \
  | grep -c '^-[^-]'                                # 0
```

## Risks

- **The merged path accepts the wrong task.** A `--sha` typo naming an
  unrelated commit `main` holds passes every refusal. What shows it: the
  `Closes <ID>` warning on stderr (#7); the test that a commit without
  the footer warns is what keeps it.
- **A store inside the worked repository.** The merged path's commit
  lands on whatever branch is checked out there, as `ready` and
  `review` already do; on a task branch already merged, that commit is
  one `main` lacks. cairn and keepclone keep sibling stores; the tests
  use one. Not solved here — say so in the reference if it is touched.
- **`start` commits records the reviewer left uncommitted** in the task
  directory (sent back from `review`). That is the directory-limited
  commit every transition makes; the test that another task's staged
  change stays out is what bounds it.
- **Merge conflicts with T026 and T025** in `roady/doc/reference/task.md`,
  `roady/doc/toolbox.md` and `roady/CLAUDE.md`: different sections, so
  textual only. Whoever lands second rebases.
- **`is_ancestor` raises on an unresolvable revision**, which would be
  exit 1 with git's text rather than a refusal. The claim "one that does
  not resolve is refused, exit 2" is what catches it.
- **`roadmap next` / `skills list`** map `review` to `human-review` and
  `in-progress` to `task-execute`; after `start` from `review` the board
  recommends execution, which is the intent. Nothing to change; a test
  is not needed.
