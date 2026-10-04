# Result: T027

## Commit

Committed on `chore/T027-cheap-time-savings` as 9e7f906, parent 90d7bf4
(the lead's brief: commit on the task branch, never push or merge).
Review round 1's wording fixes are b39143b on top, without a footer.

```
chore(roadmap): tell agents what a worktree refuses, and what to use instead

Agents lost a round on each of 769 refused Bash calls, edited 492 files
Read had not opened, and re-ran 181 checks only to see more of their
output. Each rule now sits in the skill of the role that hit it, and
names the tool to use rather than the shape to avoid.

Closes T027
```

Steps the lead's brief took over: no `roady task start` or `roady task
review` was run, nothing was committed in the store, and this file and
`40-log.md` are left uncommitted for the lead. The branch was cut from
90d7bf4, as the brief said, not from `main`.

## Summary

Text only, in five of roady's skills. No code, no guard change, no
change to `milestone-lead`, cairn's `CLAUDE.md`, `doc/toolbox.md` or a
store's rules (the plan's Boundaries).

- `task-execute` § 1 and `task-review` § 2 now say that in a worktree
  Claude Code refuses a Bash call it cannot verify, and name what to use:
  Read for reading files, Edit or Write for changing them, paths spelled
  out, no `cd` before git.
- `task-execute` § 3 and `task-review` § 2 now say: send a check's whole
  output to a file at a literal path, read more of it from that file,
  never run it again only to see more.
- `task-prepare` and `task-create` now say to open the task's files with
  Read first, because Edit refuses a file Read has not opened.
- `task-update`'s example uses `roady roadmap search F014` instead of a
  `$(…)` grep that a worktree refuses.

## Acceptance Criteria

### 1. The cause of each of the four is found in the transcripts' data

Shown by the preparation, and re-checked here: `T027-causes.py` run on
`probe/out` (`uv run --python 3.11 python T027-causes.py out` from the
task's `probe/`) prints the same numbers as `30-plan.md` "Analysis":
769 refusals (heredoc writes a file 174, variable holds a path 135),
492 unread edits (289 shown by cat/sed -n/head/tail, 35 by grep), 1086
reruns (108 first output filtered, 73 first ran in the background),
and 56.9% of carried shell output from cat/sed -n/head of files. This
criterion is the plan's work; execution found nothing that changes it.

### 2. Each is answered at the lowest cost in context

The plan chose a skill line over a tool or guard change for all four
(veto rows 3 and 4: the refusal is Claude Code's, not cairn's guard).
Each line went only into the skills of the roles that showed the loss:

| loss | skills | why only these |
|---|---|---|
| refused calls | task-execute, task-review | 642 of 769 are executors' and reviewers' |
| edit before Read | task-execute, task-prepare, task-create | executor 185, preparer 166, filer 68 of 492 |
| test reruns | task-execute, task-review | executors 96, reviewers 31 of 181 |
| long output | the same output-to-a-file line | the avoidable part is the reruns (veto 6) |

Check that could fail: `git grep -n -E "refuses a Bash call|whole
output to a file|Read has not opened|roadmap search F014" 90d7bf4 --
roady/skills` finds nothing on the base; `grep` of the same pattern on
the branch finds the new lines in all five skills.

Each line was read as the agent who must follow it, against the rest
of its skill:

- task-execute § 3: the background paragraph and the output line are
  now one paragraph; it says to read the result from the file, which is
  how a background run is collected, so the two cannot conflict.
- task-review "What to read": `git diff <base>` takes the hash spelled
  out, which the new "never in a variable or `$(…)`" line agrees with.
  The new lines are about files and git calls; the duty to run one's own
  checks in § 2 is unchanged.
- task-review says "you write no file", and the new line says "change
  them with Edit or Write": the change it means is a probe in the
  reviewer's own copy, which the scope's `may` already allows.
- `roady roadmap search F014` ran in this worktree, exit 0, and listed
  F063, F086 and T027: it searches every file of every task in all
  three tiers, so the sentence after the example ("neither is complete
  on its own") stays true.

### 3. The number the next baseline should move, per loss

Run as `30-plan.md` "How to measure" says. Numbers are from this
baseline (853 runs; F086's runs per role: executor 209, reviewer 197,
preparer 168).

| loss | number to read | where in the script output | baseline | expected |
|---|---|---|---|---|
| refused calls | refusals per run, executor / reviewer / preparer | `T027-causes.py` "## 1. refused in a worktree", line "by role:", divided by F086's runs per role | 1.78 / 1.37 / 0.60 | falls |
| refused calls | "heredoc writes a file" and "variable holds a path" | `T027-causes.py` "## 1.", the two shape lines | 174, 135 | falls |
| edit before Read | unread edits after a shell view | `T027-causes.py` "## 2. Edit/Write before Read", "shown by cat/sed -n/head/tail" + "shown by grep", per run | 324 in 853 runs | falls |
| edit before Read | `edit_before_read` | `F086-analyse.py` § 8, "failed or denied tool calls by class" | 492 | falls |
| test reruns | "first output filtered, run again to see more" + "first ran in the background", and their hours | `T027-causes.py` "## 3. test reruns" | 181, 0.86 h | falls |
| long output | share of "cat/sed -n/head of files" | `T027-causes.py` "## 4. shell output re-read" | 56.9% | falls as reads move to Read |
| long output | carried tokens per executor run | `F086-analyse.py` § 2 "carried M" / executor runs | 3454M / 209 runs, about 16.5M | must not rise |

The baseline's "no-edit reruns" count (`F086-analyse.py`) counts only
Edit and Write as an edit, so it does not see an edit made through the
shell; for the next baseline, read the sum of "first output filtered,
run again to see more" and "first ran in the background" in
`T027-causes.py` § 3 (181 here) instead.

Compare runs on the same auto-mode text (`T027-automode.py`), not
before against after: the softer text since 2026-10-02 moves the same
numbers without T027.

### 4. The skills grow no more than they must

| skill | before | after | plan's limit |
|---|---|---|---|
| `roady/skills/task-execute.md` | 311 | 317 | 317 |
| `roady/skills/task-review.md` | 110 | 115 | 115 |
| `roady/skills/task-prepare.md` | 175 | 176 | 176 |
| `roady/skills/task-create.md` | 235 | 236 | 236 |
| `roady/skills/task-update.md` | 155 | 155 | 155 |
| total | 986 | 999 | 999 |

Counted with `wc -l` before the first edit and after the last. Every
new line is 80 characters or shorter.

## Changes

- `roady/skills/task-execute.md` (3.0 to 3.1): a four-line paragraph in
  § 1 after the working-set paragraph; § 3's background paragraph now
  also says where the output goes and that a check is not run again
  only to see more. Its reason ("in sequence, the slower of the two is wasted")
  was shortened to make room.
- `roady/skills/task-review.md` (1.0 to 1.1): two bullets at the top of
  § 2's list, the shell rules and the output rule. The reviewer's
  version leaves out "Edit and Write refuse a file Read has not
  opened": reviewers made 22 of the 492 unread edits, and the line
  budget did not hold both.
- `roady/skills/task-prepare.md` (3.0 to 3.1): the reading-list bullet
  for the task's files says to read them with Read.
- `roady/skills/task-create.md` (2.3 to 2.4): § 3 says to open the two
  files `roady task new` wrote with Read before filling them.
- `roady/skills/task-update.md` (2.2 to 2.3): the example at line 86.

The lines as added:

```text
task-execute § 1:
**In a worktree, Claude Code refuses a Bash call it cannot verify.** Read
files with Read; change them with Edit or Write, not `cat`, `sed`, a heredoc
or an inline script. Edit and Write refuse an existing file Read has not opened.
Spell each path out, never in a variable or `$(…)`; do not `cd` before git.

task-execute § 3 (the paragraph's new end):
they run**: in sequence, the slower of the two is wasted. Send each check's
whole output to a file at a literal path and read its result, and any more
of it, from that file; never run it again only to see more.

task-review § 2:
* **In a worktree, Claude Code refuses a Bash call it cannot verify.** Read
  files with Read; change them with Edit or Write, not `sed`, a heredoc or an
  inline script. Spell paths out (no variable, no `$(…)`); no `cd` before git.
* Send a check's whole output to a file at a literal path and read more of
  it from that file; never run it again only to see more.

task-prepare, What to read:
* the task's `00-meta.yml` and `10-description.md`, with Read, not `cat` or
  `sed`: you edit them, and Edit refuses a file Read has not opened

task-create § 3:
Open both files with Read before you fill them: Edit refuses a file Read
has not opened.   (appended to the paragraph on `roady task new`)

task-update § 1:
roady roadmap search F014
```

## Tests

From the worktree, output to files in the scratchpad:

- cairn: `uv run --python 3.11 --with pyyaml -m unittest discover -s
  bin/tests`: 645 tests, OK.
- roady: the same from `roady/`: 861 tests, OK.
- `bin/cairn adr check`: no findings.
- The commit's pre-commit hook ran both suites again: 645 OK, 861 OK.

No test reads the changed text (assumption checked in `40-log.md`).

## Documentation

The skills are the documentation changed. Left alone on purpose:
cairn's `CLAUDE.md`, `doc/toolbox.md`, the store's `instructions.md`
and `00-RULES.md` (Boundaries: each is loaded by more runs than the
roles that need the lines).

## Follow-up

- `roady/skills/milestone-lead.md` carries no shell rules for briefs;
  its brief list (lines 73-78) has nothing the new lines duplicate, so
  there is nothing to remove there. Briefs a lead writes by hand may
  still repeat the rules (this task's brief did): once these skills are
  on `main`, a brief needs none.
- `roady/README.md` line 170 still shows `cd "$(roady roadmap
  store)/tasks/F074-slug"`, a shape a worktree refuses. The README is
  for people, not loaded by an agent's role, and outside this plan.
- `bin/cairn context <path>` still fails in this repository with
  "doc/architecture/slices/schema.yml declares no registries".
- During this execution, one of my own Bash calls was refused (a `cd`
  with `wc` and a `git diff` in a pipe in one call): the shape the new
  line forbids.
