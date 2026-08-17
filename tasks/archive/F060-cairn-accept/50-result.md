# Result

# Commit

```text
feat(meta): accept a reviewed task in one operation

Accepting was three edits in two places: the status in 00-meta.yml,
the directory into the archive tier, and both onto the commit that
did the work. The status edit is the one that got forgotten, and by
the time it was noticed the branch had usually been merged, which
cost an interactive rebase plus a reset across the other worktrees.

'cairn task accept <ID>' makes the whole transition, and refuses —
naming every reason that applies, on stderr, exiting 2 — unless the
task is in review, the tip commit has not reached main, and the
working tree holds nothing else uncommitted. It amends rather than
commits, which is what keeps a status-only commit out of the log,
and prints the merge instead of running it.

Closes F060
```

# Summary

`bin/cairn task accept <ID>` performs `review → done`: the status edit,
the move into the archive tier, and both folded into the tip commit of
the branch it runs on. It writes one commit object and nothing else —
the merge is printed, addressed at the worktree that holds `main`, and
never run.

The interesting part for a reviewer is the order in `accept.perform`
and the split around it. Every precondition is answered before the
first write, which is what makes "a refusal leaves the repository
exactly as it found it" a property of the order rather than of a
rollback; and the status has to be on disk and the roadmap re-read
before `organize` is called, because `organize` derives a task's
destination from the status **as loaded**.

# Changes

## The tool

| File | What it now does |
| --- | --- |
| `bin/cairn_lib/repository.py` | `Commit`, and the seven git functions the transition needs: the branch, what it carries, what is uncommitted, which worktree holds a branch, and the two writes — `stage` and `amend_head`. Its docstring no longer claims one writer. |
| `bin/cairn_lib/task/accept.py` | new. `branch_state` is the only git reader; `refusals`, `plan` and `next_commands` are functions of what it returns; `perform` is the only writer, and its five steps are ordered by necessity. |
| `bin/cairn_lib/task/status.py` | new. `set_status` rewrites the one top-level `status:` line and returns what it replaced, refusing when a file does not hold exactly one. |
| `bin/cairn_lib/roadmap/model.py` | `Roadmap.task(id)` — the case-normalising lookup, now in one place. |
| `bin/cairn_lib/task/paths.py`, `tiers.py` | use that lookup; their own messages are unchanged. |
| `bin/cairn_lib/task/cli.py` | the `accept` command with `--dry-run`, the transition block on stdout, the refusals and the footer warning on stderr, and `EXIT_REFUSED`. |
| `bin/tests/test_task.py` | 36 tests: the four refusals over a fixture `BranchState`, the plan and the merge line, `set_status`, the transition against a temporary `git init` tree, and what each stream carries. |

## The documents

| File | What changed |
| --- | --- |
| `bin/doc/task.md` | a `task accept` section — why an amend, what it refuses, why the merge is printed, why the footer only warns, and what is left staged when the amend fails — plus the command table, the structure tree and the tests note. |
| `bin/README.md` | `accept` exists rather than being planned; `repository.py`'s line now covers the writes; the exit-code table names the refusal. |
| `doc/roadmap/00-RULES.md` | the untracked-file clause, the warn-only footer, and the never-list entry that reconciles "never commit on the maintainer's behalf" with an amend of a commit the maintainer already made. |
| `doc/roadmap/instructions.md` | one line under Review Rules naming the command that performs `review → done`. |
| `30-plan.md` | the rebase line is derived from `rev-list --count`, not `merge-base`; see the log. |

# Tests

```text
python3 -m unittest discover -s bin/tests     162 tests, OK
bin/cairn task accept F060 --dry-run          refused, exit 2
bin/cairn task accept F999                    names F999, exit 1
bin/cairn task accept --help                  names --dry-run
bin/cairn task check                          no findings, exit 0
bin/cairn task organize                       nothing to move, exit 0
bin/cairn roadmap status | wc -l              129, unchanged
grep -n "place | accept" bin/README.md        the tree line, intact
```

The dry run against this task refuses on the status, which is the pass:
while the task is being worked its status is `in-progress`, so the first
precondition is the one that must speak. The accepting run is the
maintainer's, after review, and is the last proof this task can have —
it accepts itself.

Rehearsed once against a throwaway `git clone --local` of this
repository, with the pre-commit hook installed there and this change
committed on a branch, which is the only way to run the accepting path
before the maintainer does:

```text
F060: review -> done
  1 commit ahead of main; amending the tip 01053c3 "feat(meta): ..."
  ...tasks/<id>-<slug> -> ...tasks/archive/<id>-<slug>
amended 5e467b8
next: git merge --ff-only feat/F060-cairn-accept
```

Afterwards, in the clone: the status is `done`, the directory is in the
archive with git recording renames, the branch still carries one commit,
its message and `Closes F060` footer are unchanged, the tree is clean,
the guard ran on the amended commit and passed, and a second run refuses
with `F060 is done, not review`. The clone was then deleted.

Nothing under `frontend/` or `backend/` was touched, so neither gate was
run.

The write path is exercised only against a temporary `git init` tree,
never against this repository: `accept` takes no `--roadmap`, so a test
that drove the CLI would accept a real task. That includes the failure
case — a hook that refuses every commit, to prove the edit and the
rename are left staged and `git status` says so.

# Documentation

Updated: `bin/doc/task.md` and `bin/README.md` for the command and the
shape of the tool; `doc/roadmap/00-RULES.md` for the two clarifications
and the never-list reconciliation; `doc/roadmap/instructions.md` for the
review step.

Left alone deliberately:

* **No ADR.** No ADR governs the roadmap directory — `00-RULES.md` and
  `schema.yml` do, and both were already written in the present tense
  about this command.
* **`SUGGESTED_ACTIONS["review"]` still answers `human-review`.**
  Accepting is the maintainer's step and still has no skill; the command
  does not change who decides.
* **`doc/roadmap/skills/`** — accepting has no skill file to update.

# Follow-up

* **The counterpart is missing.** A review that sends work back is
  `review → in-progress` plus, sometimes, a move; it is still a hand
  edit. Whether that deserves a command is a question for the next time
  it costs something.
* **The command's own acceptance is its last untested path.** Every
  branch of `perform` is covered against a temporary tree, but the run
  that matters — this repository, this branch, `main` in another
  worktree — happens once, at the maintainer's hand, on this task.
* **`worktree_holding` answers for one branch at a time.** If a later
  command needs the whole map (which worktree holds what), it should
  parse the porcelain records once rather than call this per branch.

# Friction

**The footer keyword for a prepared task is undefined, and the
precedent teaches the wrong answer.** (Preparation.) The proposed
message first carried `Closes` naming a task that was already merged,
pattern-matched off a result file. The three existing `prepare` commits
carry no footer at all, so git history reads as "a prepare commit has no
footer", while what was wanted is `Prepares <ID>`.
`instructions.md`'s footer block derives the keyword from `task.status`
and gives three examples — `Closes`, `Creates`, `Deprecates` — none of
them the `backlog → ready` transition; `CLAUDE.md` lists the same three.
Neither file is wrong; the vocabulary is incomplete, and an agent
filling the gap from git history fills it wrongly.

**Friction found while preparing has no file to go in.** (Preparation.)
`50-result.md` owns the Friction section and `40-log.md` owns
corrections, and neither file exists until a task is executed —
`schema.yml` requires them at `review` and `in-progress`. `roadmap
friction` is planned to harvest result files, so an observation made
during preparation reaches it only by being written into a file the
preparation step does not own. Both entries above therefore lived in
`40-log.md` for a status and a half before reaching here.

**The execute skill's "start the long checks in the background" is
written for one kind of gate.** This task's gate is a 1.4-second Python
suite; backgrounding it and collecting it later costs more than running
it. The instruction is right for the Flutter and Gradle gates and reads
as unconditional.

**A refusal reports the whole working tree, which during execution is
the task's own diff.** Running the done gate's dry run mid-task prints
fifteen lines of "uncommitted changes" to say one thing: the status is
not `review`. Correct, and noisy in exactly the situation the gate asks
for it.
