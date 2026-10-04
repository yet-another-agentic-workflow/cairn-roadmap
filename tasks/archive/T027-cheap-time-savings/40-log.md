# Log: T027

Executed under a lead. The brief took over: the status commands (none
run), the store commit (none made), and the commit in the worked
repository (made on the task branch `chore/T027-cheap-time-savings`,
cut from 90d7bf4 by the brief, not from `main`).

## Assumptions

- Line counts: held. task-execute 311, task-review 110, task-prepare
  175, task-create 235, task-update 155 (`wc -l`).
- task-update line 86 is `grep -rl F014 "$(roady roadmap store)/tasks"`:
  held (lines 80-92 read).
- `roady roadmap search` exists and takes one term: held
  (`roady/bin/roady roadmap search --help`: one positional `term`; every
  file of every task, all three tiers, case ignored).
- No skill says anything yet about Bash calls in a worktree, heredocs or
  Read before Edit: held. A grep of the five skills for `heredoc`,
  `with Read`, `Bash call`, `Read before` found nothing; `worktree`
  appears only about branches and the shared store.
- No test pins the changed text: held. `bin/tests/test_skills.py` and
  `roady/bin/tests/test_skills.py` write their own skills; the one test
  reading a real skill's text reads `rfc-review`, which is not changed.
- `bin/cairn context <path>` fails with "doc/architecture/slices/
  schema.yml declares no registries": held, still fails (exit 1) on
  `roady/skills/task-execute.md`. Used `bin/cairn adr for` instead: P001
  only. Not fixed here.

## Lead's addition: milestone-lead

`roady/skills/milestone-lead.md` (200 lines) carries no shell rules for
briefs. Its brief list (lines 73-78) names scratch-file prefixes,
commits, status commands, signals, plain words and a short report;
nothing on Read, Edit, Write, heredocs, variables or output files. So
there is nothing in it for a later task to remove. The briefs a lead
writes by hand still may carry such rules (this task's brief did).

## Fitting the line budget

The plan allows task-execute +6 and task-review +5. A separate
paragraph costs a blank line, so the output rule and the background
sentence were folded into the existing "Start the long checks"
paragraph instead of each taking a line: one rule, "send the whole
output to a file and read the result there", answers both. In
task-review the two rules are bullets in § 2's list, which needs no
blank line.

The "every call starts at the worktree root, so no `cd ..`" point of
the plan was reduced to "run git in its own call": the refused shape
is `cd` and git in one call, and a git call on its own cannot carry it.

task-review first came to 116 lines (budget 115). Its block drops
"Edit and Write refuse an existing file Read has not opened": reviewers
made 22 of the 492 unread edits, the fewest of the roles that got a
line.

One of this execution's own Bash calls was refused: `cd` into the
worktree, `wc`, then `git diff | grep | awk` in one call. Split into
separate calls, it ran.

## Review round 1

Fixed in b39143b, on top of 9e7f906, without a footer. No skill gained
a line: task-execute is still 317 lines, task-review 115.

1. "never run the check a second time" read as a ban on legitimate
   reruns. task-execute § 3 and task-review § 2 now say "never run it
   again only to see more".
2. "a script" read as a ban on generators and formatters. Both skills
   now say "an inline script".
3. "run git in its own call" was stricter than what is refused
   (`git log | cat` runs). task-execute now says "do not `cd` before
   git"; task-review "no `cd` before git", with "Spell paths out (no
   variable, no `$(…)`)" to fit 80 characters.
4. 50-result.md now says that F086's "no-edit reruns" count does not
   see shell edits, and that the next baseline reads the sum of "first
   output filtered" and "first ran in the background" in
   `T027-causes.py` § 3 instead (181 here). It gives the baseline for
   carried tokens per executor run: 3454M / 209 runs, about 16.5M.

Re-run after the fixes: cairn 645 tests OK, roady 861 tests OK,
`bin/cairn adr check` no findings.

## Review round 1, closed by the lead

Tip after the round: `b39143b`. The same reviewer re-checked it and
accepted.
