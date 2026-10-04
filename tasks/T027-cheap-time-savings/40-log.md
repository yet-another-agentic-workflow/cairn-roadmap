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
