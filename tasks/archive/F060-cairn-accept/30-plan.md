# Plan

# Analysis

## What accepting costs today

The reflog of `main` still carries the sequence this task removes:

```text
main@{3}  merge feat/T021-...       Fast-forward
main@{2}  merge keepclone-agent1    Fast-forward
main@{1}  merge feat/F059-...       Fast-forward   <- status edit missing
main@{0}  reset: moving to keepclone-agent1        <- the recovery
```

`F059` was merged, the missing `status: done` was noticed afterwards, the
commit was amended in the agent worktree, and `main` was reset onto the
fixed branch. Three of the four entries are the workflow; the fourth is
the defect. Note the shape of the failure: by the time the flip is
missed, the commit has usually already reached `main`, and then
`accept`'s second precondition would refuse — which is correct. `accept`
is the step *before* the merge.

Two facts about this repository shape the command:

```text
main lives in its own worktree           {keepclone}/keepclone
the three agent worktrees hold branches  keepclone-agent1..3
```

So a branch name does **not** carry the task id — `keepclone-agent1` and
`feat/F059-tier-the-task-directory` were both used — and `git switch
main` cannot run in the worktree where `accept` does: `main` is checked
out elsewhere. The id comes from the command line, the branch from
`HEAD`, and the merge line is addressed at the worktree that holds
`main`.

## What the tool already has

```text
task/tiers.py:119     organize(roadmap, ids) — git mv, staged, no
                      precondition on the working tree
task/tiers.py:169     _misplacement() derives the destination from the
                      task's status as loaded
repository.py:45      move_tracked() — the one writer today
repository.py:67      _git_output() — one git command that has to succeed
task/cli.py:36        EXIT_FINDINGS = 2, "a finding is an answer"
task/hook.py          the precedent for a module running its own git
roadmap/loading.py:32 load_roadmap(root) — the only reader of a meta file
.githooks/pre-commit  exec bin/cairn task check
```

`F059`'s follow-up note is explicit: `accept` calls `organize` for the
move rather than inventing a rule, because `organize` takes ids and has
no precondition on the working tree — the preconditions are `accept`'s.

Two lookups of "the task with this id, in any case" already exist, in
`paths.task_directory` and `tiers._task`. `accept` would be the third.

## What git answers, and with which command

Verified against a throwaway repository on 2026-08-17:

```text
git rev-parse --abbrev-ref HEAD      the branch, or "HEAD" when detached
git log -z --format=%H%n%B main..HEAD
                                     NUL-terminated records, newest
                                     first, each "hash\nmessage";
                                     empty means HEAD is reachable
                                     from main
git status --porcelain               "" is a clean tree; ?? is untracked
git worktree list --porcelain        records split by a blank line:
                                     worktree <path> / HEAD <sha> /
                                     branch refs/heads/<name>
git mv <dir> <tier>/<dir>            stages the rename, and carries an
                                     uncommitted edit with it
git add <moved file>                 the content change, which git mv
                                     does not stage
git commit --amend --no-edit         one commit, hooks run
```

`main..HEAD` answers three criteria with one call: reachability (empty),
the commit count, and the messages the footer cross-check reads.

`--abbrev-ref` rather than `symbolic-ref`, because it prints `HEAD` and
exits 0 on a detached head instead of exiting 1 — no exit-code-as-answer
quirk to carry. git refuses to create a branch named `HEAD`, so the
sentinel is unambiguous.

## The one rule that needs reconciling

`00-RULES.md` already describes this command in the present tense, with
the three preconditions, and it needs only the two clarifications this
preparation settled. But its own list of what the tooling may not do says:

```yaml
never:
  - "commit or push on the maintainer's behalf"
```

`accept` writes a commit object. The reconciliation is in the same file,
forty lines up — it amends a commit the maintainer already made, and it
prints the merge instead of running it — so the never-list gains that
clause rather than a new rule. No ADR governs the roadmap directory;
`00-RULES.md` and `schema.yml` do, and this change to `00-RULES.md` is
the intended one.

# Implementation Strategy

## Five steps, in an order that is forced

```text
1  load the roadmap, find the task            unknown id -> exit 1
2  read the branch state from git             nothing written yet
3  refuse, if anything refuses                exit 2, tree untouched
4  --dry-run: print the plan                  exit 0, tree untouched
5  write:  set_status(review -> done)
           reload the roadmap
           organize([id])                     git mv, staged
           git add the moved 00-meta.yml
           git commit --amend --no-edit
```

Step 5's order is not a preference. `_misplacement` derives the
destination from the status **as loaded**, so `organize` on a roadmap
loaded before the edit sees a task in `review`, concludes it is already
in its tier, and moves nothing. The status has to be on disk and the
roadmap re-read before the move. And `git mv` stages the rename of the
index entry, which still holds the old content, so the content change
needs its own `git add` afterwards.

Every precondition is answered in step 3, which is what makes "refusing
leaves the repository exactly as it found it" a property of the order
rather than of a rollback.

## Preconditions are pure; only one function writes

The split `tiers.py` established:

```python
branch_state(root) -> BranchState     # the only git reader here
refusals(task, state) -> tuple[Refusal, ...]      # pure
plan(task, state) -> Acceptance                   # pure
perform(roadmap, acceptance) -> str               # the only writer
```

`BranchState` carries the branch, the commits ahead of `main`, the
`git status --porcelain` lines, and the path of the worktree holding
`main`. Everything after it is a function of that data, so the four
refusals and the merge line are tested with no git repository at all.

The four refusals, all that apply rather than the first:

```text
F060 is ready, not review
the tip commit is already reachable from main
the working tree holds uncommitted changes        + one line per path
HEAD is detached; there is no branch to merge
```

The fourth is a refusal rather than an error because the tree is
otherwise fine: there is simply no branch to name in the merge line.

Reporting all of them costs one round trip instead of three. They go to
**stderr**, and stdout stays empty: this command's stdout is the record
of a transition, and a refusal is not one. That also removes the
stream-interleaving problem `check` has to flush around.

## The status edit is a line edit

`set_status` rewrites the one `^status:` line. Round-tripping through
PyYAML would reflow every `>-` block scalar, drop the field order the
file was written in, and touch 20 lines to change one. All 129 metadata
files carry `status:` once, unquoted, at line 3 to 6 — measured — so the
line form is not a guess.

It raises rather than guessing when the file does not hold exactly one
top-level `status:` line, and it returns the status it replaced, so a
test can assert what was there.

## Where the code goes

```text
bin/cairn_lib/
├── repository.py       + Commit, current_branch(), commits_ahead(),
│                         commits_behind(), uncommitted(),
│                         worktree_holding(), stage(), amend_head()
├── roadmap/model.py    + Roadmap.task(id) — the lookup, once
└── task/
    ├── accept.py  NEW  BranchState, Refusal, Acceptance, branch_state,
    │                   refusals, plan, perform
    ├── status.py  NEW  set_status() — the first writer of a task file
    └── cli.py          + the accept command, its output, its warning
```

The git reads go into `repository.py` rather than a module of their own:
it already owns `REPOSITORY_ROOT`, `tracked_files` and the one `git mv`,
and its docstring's claim that `move_tracked` is the only writer changes
in the same pass. `hook.py` stays the exception it documents — it needs
an exit code as an answer, and none of these do.

`status.py` is separate from `accept.py` because it is a different kind
of thing: the first function in this tool that writes a roadmap file's
*content*. `accept` writes a transition; `set_status` writes a field.

`Roadmap.task(task_id) -> Task | None` sits beside `Roadmap.milestone`,
normalises the case, and returns `None` — so `paths.task_directory` and
`tiers._task` keep their own messages, which their tests assert.

## What it prints

```text
$ bin/cairn task accept F060
F060: review -> done
  3 commits ahead of main; amending the tip 2cce4b5 "the tip subject"
  doc/roadmap/tasks/<id>-<slug> -> doc/roadmap/tasks/archive/<id>-<slug>
amended 9f21ab0
next: git -C {keepclone}/keepclone merge --ff-only keepclone-agent1
```

`--dry-run` prints the same block with `would amend` and no `amended`
line. The move line reuses `cli._named`, so it reads exactly as
`organize`'s does.

The footer cross-check warns on stderr, and only when **no** commit ahead
of `main` names the task — `F059` landed two commits and its result notes
the maintainer may want the footer on the tip only, so reading the tip
alone would warn on a correct branch:

```text
no commit ahead of main carries 'Closes F060'.
The footer is a cross-check; check you are on the right branch.
```

When `main` is not an ancestor of `HEAD`, `merge --ff-only` will refuse,
so the `next:` block prints the rebase line above it. That is derived
from `commits_ahead` plus `git rev-list --count HEAD..main`, and it is
the difference between a printed command that runs and one that looks
plausible. `rev-list --count` rather than `merge-base --is-ancestor`,
whose answer is an exit code — the quirk `--abbrev-ref` was chosen to
avoid two paragraphs up.

## Shapes rejected on the way

| Rejected | Because |
| --- | --- |
| refuse a branch with more than one commit | `F059` deliberately landed two; the tip is where the flip belongs |
| make the missing footer a fourth refusal | the criterion enumerates three, and a cross-check that blocks is a source |
| roll back the edit and the move when the amend fails | untested code running after something already went wrong; the partial state is the one the maintainer builds by hand |
| `--no-verify` on the amend | the guard running on the amended commit is the point of having a guard |
| derive the destination by calling `misplaced` before the edit | it answers "already in place"; the status must be written first |
| a `--roadmap` flag | `organize`'s reason: it writes this repository's git index |
| verify `status_requirements` for `review` | that is the reviewer's read, and a fourth precondition |
| resolve the branch from the task id | the branch names in use carry no id |
| exit 1 on a refusal | a script could not tell "not acceptable yet" from "git is missing" |

# Files to Modify

## The tool

| File | Why |
| --- | --- |
| `bin/cairn_lib/task/accept.py` | new: the branch state, the refusals, the plan, the transition |
| `bin/cairn_lib/task/status.py` | new: the one `status:` line, and why it is a line edit |
| `bin/cairn_lib/repository.py` | the seven git functions, and a docstring that no longer claims one writer |
| `bin/cairn_lib/roadmap/model.py` | `Roadmap.task(id)`, so the lookup exists once |
| `bin/cairn_lib/task/paths.py` | `task_directory` uses it |
| `bin/cairn_lib/task/tiers.py` | `_task` uses it |
| `bin/cairn_lib/task/cli.py` | the `accept` command, its output, its refusal report |
| `bin/tests/test_task.py` | the refusals, `set_status`, the transition, the output |

## The documents

| File | Why |
| --- | --- |
| `bin/doc/task.md` | a `task accept` section, the command table, the structure tree, the exit codes, the tests note |
| `bin/README.md` | `accept` stops being planned; `repository.py`'s line; the exit-code table gains a refusal |
| `doc/roadmap/00-RULES.md` | the two clarifications, and the never-list clause about amending |
| `doc/roadmap/instructions.md` | Review Rules: the command that performs `review -> done` |

# Task Checklist

1. `repository.py`: `Commit`, `current_branch`, `commits_ahead`,
   `commits_behind`, `uncommitted`, `worktree_holding`, `stage`,
   `amend_head`. Update the module docstring — `move_tracked` is no
   longer the only writer.
2. `roadmap/model.py`: `Roadmap.task(task_id)`. Point
   `paths.task_directory` and `tiers._task` at it; their messages and
   their tests stay as they are.
3. `status.py`: `set_status(meta_path, status) -> str`, raising when
   there is not exactly one top-level `status:` line.
4. `accept.py`: `BranchState`, `Refusal`, `Acceptance`, `branch_state`,
   `refusals`, `plan`, `perform`. `FINISHED_STATUS` comes from
   `roadmap/model.py`; `ACCEPTS_FROM = "review"` and
   `MAIN_BRANCH = "main"` are named here.
5. `cli.py`: register `accept` with `--dry-run`; print the block, the
   refusals on stderr, and the footer warning.
6. Tests, against a temporary `git init` tree with `user.name` and
   `user.email` configured locally — never against this repository:
   * each refusal in isolation, and two at once, over a fixture
     `BranchState`, with no git;
   * `set_status` — the edit, the returned previous status, a file with
     no status line, a file with two;
   * the transition end to end: the meta says `done`, the directory is
     in the archive, the branch still has the same number of commits,
     the tree is clean afterwards, and the tip's message is unchanged;
   * `--dry-run` leaves the status, the directory and the tip hash as
     they were;
   * a refusal writes nothing: same status, same directory, same hash;
   * an amend that fails leaves the edit and the rename staged;
   * the footer warning fires when no commit names the task, and stays
     silent when the first of two does;
   * the merge line names the worktree holding `main`, and falls back to
     the bare form when `main` is checked out nowhere.
7. `bin/doc/task.md`, then `bin/README.md`.
8. `00-RULES.md`: the untracked-file clause, the warn-only footer, and
   the never-list clause naming the amend.
9. `instructions.md`: one line under Review Rules.
10. The done gate below. `--dry-run` against `F060` itself is the honest
    end-to-end read: it must refuse, because this task's status is
    `in-progress` while it is being worked.
11. Carry both preparation entries from `40-log.md` into
    `50-result.md`'s Friction section, which is what `roadmap friction`
    will read. The log entry stays where it is — it is append-only.
12. Propose one `feat(meta)` commit message, footer `Closes F060`.

# Boundaries

* **Do not merge, do not push, do not create a commit.** The one write
  to history is `--amend` on a commit that has not reached `main`, which
  is the second precondition's whole purpose. The merge is printed.
* **`roadmap/` gains the lookup and nothing else.** Not
  `SUGGESTED_ACTIONS` — `review` keeps answering `human-review`, because
  accepting is still the maintainer's step and still has no skill. Not
  `_check_task`, not `LIFECYCLE_ORDER`, not the loader.
* **`organize` is called, not reimplemented.** No second path that moves
  a task directory, and no change to `tiers.py` beyond the lookup.
* **No fourth precondition.** Not the required files for `review`, not
  the footer, not whether the branch is behind `main`. Three refusals
  and a detached head, which is the absence of a branch rather than a
  fourth rule.
* **`set_status` writes the status line only.** Not `updated:`, not a
  score, not the whole mapping through PyYAML.
* **No `--roadmap`, and no argument for the target branch.** `main` is a
  named constant; a clone with another default branch is not a case this
  repository has.
* **The amend runs the hooks.** No `--no-verify`, and no attempt to
  detect or work around the pre-commit check.
* **`50-result.md` and `40-log.md` must not spell a real task path.**
  This task sits in the working set, which the guard scans. Use the
  placeholder form or the id — as this plan does.
* **Nothing under `frontend/` or `backend/`, and no other task's
  files.**

# Definition of done

```sh
python3 -m unittest discover -s bin/tests          # all green
bin/cairn task accept F060 --dry-run ; echo $?     # refused, 2
bin/cairn task accept F999 ; echo $?               # names F999, 1
bin/cairn task accept --help                       # names --dry-run
bin/cairn task check ; echo $?                     # "no findings", 0
bin/cairn task organize ; echo $?                  # "nothing to move", 0
bin/cairn roadmap status | wc -l                   # 129, unchanged
grep -n "place | accept" bin/README.md             # accept is not planned
```

The dry run against `F060` refuses on the status, and that is the pass:
while the task is being worked its status is `in-progress`, so the first
precondition is exactly the one that must speak. The accepting run
happens at the maintainer's hand, after review, and is the last proof
this task can have — it accepts itself.

`bin/cairn task check` is also the hook, so the commit this task
proposes is verified by the guard the amend will re-run.

# Risks

| Risk | What would show it |
| --- | --- |
| The amend swallows an unrelated staged change | it cannot: the third precondition refuses on any porcelain output, untracked included, before the first write |
| The status edit lands and the amend does not | reported, with the edit and the rename left staged and the finishing command printed; a test asserts that state |
| Rename detection collapses to add+delete because the meta changed | a fixture with a four-line meta already crossed the similarity threshold in the throwaway repository; the tests assert the file is at its new path with `done` in it, not that porcelain prints `R` |
| A test drives the CLI and rewrites this repository | `F059`'s recorded friction; `accept` takes no `--roadmap`, so every write test calls `perform` against a temporary tree and the CLI is exercised only on the paths that refuse |
| `git log -z` parsing breaks on a message containing a NUL | git rejects NUL in a commit message; the record separator is safe |
| The amend needs an identity the temporary test repository lacks | configure `user.name` and `user.email` locally in `setUp`, as the existing git tests do for their calls |
| `main` does not resolve | `_git_output` raises `CairnError` and the entry point exits 1 with git's own message; not a refusal, and not worth a probe of its own |
| The printed merge line is stale by the time it is run | it names a worktree and a branch, both read a moment earlier; if the maintainer switches branches in between, `--ff-only` refuses, which is the safe direction |
