# Log

## Preparation, 2026-08-17

**The footer keyword for a prepared task is undefined, and the precedent
taught the wrong answer.** The proposed commit message first carried
`Closes F059` — a task already merged, pattern-matched off the result
file this session had just read closely. Corrected to name F060, and
then corrected again: the three existing `prepare` commits carry no
footer at all, so the precedent read as "a prepare commit has no
footer", while what was wanted is `Prepares F060`.
`instructions.md`'s footer block derives the keyword from `task.status`
and gives three examples — `Closes`, `Creates`, `Deprecates` — none of
them the `backlog → ready` transition; `CLAUDE.md`'s commit block lists
the same three. Nothing in either file is wrong; the vocabulary is just
incomplete, and an agent filling the gap from git history fills it
wrongly.

**Friction found while preparing has no file to go in.**
`50-result.md` owns the Friction section and `40-log.md` owns "a
correction from the user", and neither file exists until a task is
executed — `schema.yml` requires them at `review` and `in-progress`.
`roadmap friction` is planned to harvest result files, so an
observation made during preparation reaches it only by being written
into a file the preparation step does not own. Both entries above are
therefore recorded here, two statuses early.

## Execution, 2026-08-17

**"One `merge-base` question" would have re-introduced the quirk the
plan had just rejected.** `git merge-base --is-ancestor` answers with an
exit code, and `repository.py` has no path for that — its one runner
raises when git exits non-zero, which is why `hook.py` runs its own git
and says so. The rebase line is derived from `git rev-list --count
HEAD..main` instead: the same question, answered on stdout. The plan
says so now.

**Two tests were written against a repository they had misread.** Both
asserted things about `main` in the temporary tree — that the worktree
holds it, and that a second commit without a footer clears the
cross-check — while the fixture checks out a feature branch after
renaming `main`, and the first commit on it already carries `Closes
T001`. Both failures were the fixture being right: `main` is checked out
nowhere there, which is exactly the case the bare merge line exists for,
and a footer on an earlier commit is exactly what the warning must not
fire on. The tests now assert those two properties instead.
