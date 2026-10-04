# Plan: T027

Prepared under a lead, with no maintainer in the session. Every open
question is closed by a default in the table below.

## Open to veto

| # | chosen | alternative | why |
|---|---|---|---|
| 1 | The shell lines go into `task-execute` and `task-review`; `task-prepare` and `task-create` get only the Read line | a line in every skill; cairn's `CLAUDE.md`; the lead's briefs | 642 of 769 refusals are executors' and reviewers'. A preparer's refusals are mostly `sed -n` on a path in a variable, which the Read line answers. `CLAUDE.md` is loaded by every run, and a brief repeats the rule at every launch (384 of 617 briefs already did) |
| 2 | Each line names the tool to use instead, not only the shape to avoid | a list of refused shapes | In the briefs, "write files with Write" cut heredoc refusals from 157 to 17; "no shell-variable paths" moved variable refusals from 74 to 61 only |
| 3 | No wrapper command for test output; one skill line: whole output to a file, read the file | `cairn run -- <command>` that writes the output to a file and prints a summary | The wrapper needs a skill line before anyone uses it, plus code, docs and tests. A redirect to a literal path does the same and is not refused |
| 4 | No guard change for the refusals | `cairn guard bash` refuses or rewrites the shapes first | The refusal is Claude Code's own check (see Analysis). Refusing earlier still costs the round. A silent rewrite is against the guard's design: "the reason is the fix" (`bin/cairn_lib/guard/cli.py`) |
| 5 | No rule for the 117 unread edits of a file the run had opened or written itself | "Read a store file before every edit" | A preventive Read costs one call every time. The failure costs one call, and only when it happens |
| 6 | No rule on how much of a file to read (question 4) | "read ranges, not whole files"; "`git diff --stat` first" | Reading the code is the work. Less of it trades the agent's view of the code against tokens, which the task puts out of scope |
| 7 | `roady roadmap status` keeps its default | list open tasks only, `--all` for the rest | 1% of shell output carried, and only leads; a changed default reaches every user; the lead's checks belong to F085 |
| 8 | T027's numbers come from its own `probe/` scripts; F086's scripts stay as they are | correct F086's "no-edit reruns" count in `F086-analyse.py` | The F086 baseline stays comparable with the next run. `T027-causes.py` prints the corrected numbers beside it |
| 9 | `task-update`'s example becomes `roady roadmap search F014` | keep the `grep … "$(roady roadmap store)/tasks"` example | T025 made `roadmap search` the answer, and `$(…)` is refused in a worktree |
| 10 | Each changed skill's `Version` goes up one minor step | no bump; a major step | The lines add guidance and change no contract |

## Analysis

All counts come from the same 853 runs as the F086 baseline
(`F086-runs-2026-10-05.jsonl`, in `{cairn}/metrics`)
and from the transcripts. The scripts are in this task's `probe/`;
"How to measure" below says how to run them. Classes are regular
expressions over the command text, so a count is a first match, not a
judgement. The 30-case sample in question 3 was read by hand.

### Who refuses: Claude Code, not cairn

Every one of the 769 refusals says: "This agent is isolated in the
worktree <path>, but this command … Refusing to run it — a
worktree-isolated agent's git operations must target its own worktree."
That is Claude Code's check for an agent launched with worktree
isolation. cairn's guard (`bin/cairn_lib/guard/`, run as the plugin's
PreToolUse hook in `hooks/hooks.json`) judges only `fvm`, `flutter`,
`dart` and `pkill -f`/`pgrep -f`. Its denials read "fvm runs only
from …"; there are 38 in the data, all fixed by T025 (table below).

### One cause behind questions 1, 2 and 4: Claude Code's auto-mode text

From 2026-09-22 to 09-27, Claude Code gave each subagent in auto mode
this text: "Do your work through the Bash tool wherever it can
accomplish the job: read files with cat, head, or sed -n, … make file
changes with sed, heredocs, or short scripts, rather than using the
dedicated Read, Edit, or Write tools." Since 2026-10-02 the text is
softer: "The choice is yours: prefer Edit or Write when a shell edit
would be fragile."

| project | text | runs | refusals per run | unread edits per run |
|---|---|---|---|---|
| keepclone | strong (09-22 to 09-27) | 559 | 1.13 | 0.64 |
| keepclone | none (before 09-22) | 132 | 0.67 | 0.33 |
| keepclone | soft | 54 | 0.09 | 0.35 |
| cairn | soft (10-02 to 10-04) | 55 | 0.84 | 0.76 |

The strong text doubled both rates in keepclone. It sits in Claude
Code and cannot be changed here. It has already changed, so the next
baseline shows part of the fall without T027.

### The lead's briefs already carried shell rules

384 of 617 lead briefs (from 2026-09-23) carried rules such as "a guard
refuses heredocs and shell-variable paths … Write and edit files ONLY
with the Write and Edit tools".

| role | refusals per run, rules in the brief | without |
|---|---|---|
| executor | 1.57 (103 runs) | 1.98 (106 runs) |
| reviewer | 1.11 (81 runs) | 1.55 (116 runs) |
| preparer | 0.48 (89 runs) | 0.72 (79 runs) |

By shape, with rules against without: heredoc writing a file 17 against
157; variable holding a path 61 against 74; relative `cd`, then git 53
against 23. A rule that names the tool to use worked. A rule that only
forbids a shape did not.

### 1. Refused calls: 769

Roles: executor 372, reviewer 270, preparer 100, other 24, filer 3.
keepclone 723, cairn 46. 314 runs had one; median 2 per run; 35 runs
with five or more hold 221.

| shape (first match) | calls | executor | reviewer | preparer |
|---|---|---|---|---|
| heredoc writes a file (`cat > f <<EOF`) | 174 | 75 | 75 | 19 |
| variable holds a path (`F=…; sed -n 1,40p $F`) | 135 | 39 | 40 | 54 |
| other (brace groups, `sed -i 'Na\…'`, false positives) | 127 | 78 | 30 | 5 |
| relative `cd`, then git (`cd WT/mobile && fvm …; cd .. && git …`) | 76 | 41 | 34 | 1 |
| heredoc feeds a script (`python3 - <<EOF`) | 70 | 54 | 15 | 1 |
| git in a pipe or a compound command | 59 | 28 | 27 | 3 |
| loop (`for f in …; do …; done`) | 54 | 22 | 23 | 7 |
| `git -C` (a variable, or the shared checkout) | 33 | 19 | 11 | 2 |
| command substitution (`$(…)`) | 28 | 9 | 12 | 6 |
| heredoc, other | 13 | 7 | 3 | 2 |

- 109 of the 135 "variable" calls are `sed` reading a file whose path
  is in a variable: a file read through the shell.
- The relative `cd` comes from Flutter: the guard sends `fvm` into
  `mobile/` or `frontend/` (correct), and the agent then runs
  `cd ..` and git in the same call.
- 30 calls carried `$(roady task path …)`. `roady/skills/task-update.md`
  line 86 itself teaches `"$(roady roadmap store)/tasks"`.
- About 20 are Claude Code false positives: the word `trap`, `alias`,
  `enable` or `source` as an argument (`grep -n "trap" doc/toolbox.md`,
  `adb shell … airplane-mode enable`). Claude Code's side.

The next call after a refusal: a rewritten Bash call 491, Write 140,
Read 66, Edit 29, refused again 37. So each costs about one round:
1.7 h of model time in all (F086's estimate).

### 2. Edit or Write before Read: 492

Roles: executor 185, preparer 166, filer 68, main 25, reviewer 22,
other 21, lead 5. 478 of 492 are files in a store:
`10-description.md` 214, `50-result.md` 94, `00-meta.yml` 78,
`40-log.md` 55, `30-plan.md` 24.

| what showed the file before | calls | mostly |
|---|---|---|
| `cat`, `sed -n`, `head`, `tail` | 289 | preparer 129, filer 47, executor 47 |
| the run had opened or written it itself | 117 | executor 107 |
| `grep` | 35 | filer 17, executor 12 |
| never named before in the run | 28 | preparer 24 (a file `roady task new` or a lead wrote) |
| other | 23 | |

- 229 of the shell views showed several files in one call
  (`cd <task> && cat 00-meta.yml 10-description.md 30-plan.md`).
- The 117: the same path, a median of 11 tool calls and 2.8 minutes
  after the run's own Write or Edit; 48 had a `git commit` between, 42
  had no shell call between. Claude Code no longer counted the file as
  read. Why is not visible in the transcripts; it is Claude Code's side.
- About 1.3 h of model time (F086's estimate).

### 3. Tests run again with no Edit or Write since: 1,086, 5.6 h

F086 counts only Edit and Write as an edit, so a change made through
the shell is invisible to it.

The 30-case sample (seed 7, read by hand):

| why | cases |
|---|---|
| an edit inside the same command (`python3 - <<EOF`, `sed -i`, a mutation script, then the test) | 10 |
| an edit through the shell between the two runs (`cp`, a script, `cargo fmt`) | 9 |
| the first output was cut by `tail` or `grep`; run again with another filter | 5 |
| the first run went to the background | 2 |
| the first call was refused in the worktree and never ran | 2 |
| not the same test (a signature collision in the count) | 2 |
| a flaky test; checking after a commit hook; habit | 0 |

The same classes over all 1,086, by script:

| class | reruns | test time |
|---|---|---|
| edit inside the command | 543 | 2.29 h |
| edit through the shell between | 163 | 1.05 h |
| first output filtered, run again to see more | 108 | 0.46 h |
| other option or directory changed | 100 | 0.41 h |
| first call was refused (never ran) | 91 | 0.96 h |
| first ran in the background | 73 | 0.40 h |
| same command | 8 | 0.03 h |

706 (65%) follow a real change and 91 are first runs. The avoidable
part is the filter and the background runs: 181 reruns, 0.86 h of test
time and one round each. Executors 96 of them, reviewers 31, main
sessions 34.

### 4. Long shell output

Share of the shell output that later calls re-read (carried
characters, 8,674M over 53,496 results):

| command | share | note |
|---|---|---|
| `cat`, `sed -n`, `head` of files | 56.9% | project source 52%, docs/skills/rules 24%, store 19%, scratch logs 2.5% of these |
| `grep` | 12.8% | |
| `find`, `ls`, `wc` | 7.0% | often `ls && cat …` of a task directory |
| other | 6.7% | |
| `roady`, `cairn` | 4.7% | `cairn context` 2.6%, `roadmap status` 1.0% |
| `git diff`, `git show` | 4.5% | 22% of a reviewer's |
| test suites | 2.7% | 90% of test calls already filter or redirect |
| `git`, other | 2.2% | |
| python scripts | 1.5% | |
| build, lint, format | 0.9% | 80% already filter or redirect |

By role: executor files 58%, grep 16%; reviewer files 48%, git diff
22%; preparer files 63%; filer files 59%; lead files 42%, other 26%,
roady/cairn 14%. Results of 5k-20k characters carry 53%. A file read
twice by different tools (cat, then Read) is 4% of file views.

So the long output is not test or build output: it is files read
through the shell, which is the work itself, pushed into Bash by the
strong auto-mode text. Moving reads to Read moves this share to Read
results; it does not shrink it. No low-risk saving is left beyond the
reruns of question 3 (veto 6).

### Already fixed by tasks landed 2026-10-03/04

The baseline's keepclone runs end on 2026-09-27. These causes are
already removed; T027 does not fix them again. "est h" is one round of
the run's mean model time per call, plus the call's own tool time
where the call was the waste.

| cause | count | est h | fixed by |
|---|---|---|---|
| executor test, build or lint before its first edit (a gate baseline; an upper bound, some reproduce a bug) | 497 | 3.73 | F081 |
| status edited with `sed -i` in `00-meta.yml` | 119 | 0.34 | F080 (`roady task start`) |
| `grep` or `cat` of `gen/tasks.csv` | 106 | 0.29 | T025 (`roady roadmap search`) |
| guard refused `fvm`/`flutter`/`dart` in another worktree | 38 | 0.11 | T025 |
| `pkill -f` killed its own shell (lost work not counted) | 27 | 0.08 | T025 |
| roady found no store, or `--roadmap` in the wrong place | 26 | 0.07 | F078 |
| cairn or roady on Python below 3.11, or without PyYAML | 3 | 0.01 | T026 |
| auto-mode text "use Bash, not Read/Edit/Write" | 559 runs | see above | Claude Code (softer text since 10-02) |

F077 left no signature in the transcripts. Overlap with the four: 14
executor unread edits of `00-meta.yml` go with F080; up to 72 refusals
held a store path in a variable or `--roadmap`, which F078 makes
unneeded in part.

## Implementation Strategy

Text only, in roady's skills, at the narrowest place each loss occurs.
No code changes. Each added line names the tool to use (veto 2).

**`task-execute` and `task-review`: one short block each, at most four
lines**, saying:

- in a worktree, Claude Code refuses a Bash call it cannot verify;
- read files with Read and change them with Edit or Write, not `cat`,
  `sed`, a heredoc or a script; Edit and Write refuse a file Read has
  not opened in this run;
- a path is spelled out, never held in a variable or `$(…)`;
- git runs alone in its call; every call starts at the worktree root,
  so no `cd ..`.

In `task-execute` it belongs where the worktree work starts (§ 1); in
`task-review`, under § 2, where the reviewer runs its own checks.

**`task-execute` § 3 and `task-review` § 2: one line each**: a long
check's whole output goes to a file at a literal path, and more lines
are read from that file; a check is never run again to see more of its
output. In `task-execute`, the paragraph "Start the long checks in the
background" says the result is collected from the background run's
output, not by a second run.

**`task-prepare`, "What to read": one line**: read the task's files with
Read, not `cat` or `sed`; preparation edits them, and Edit refuses a
file Read has not opened.

**`task-create` § 3: one line**: Read the two files `roady task new`
wrote before filling them.

**`task-update` line 86**: the example becomes `roady roadmap search
F014`; the sentence after it stays true.

Rejected shapes are in the veto table (3, 4, 5, 6, 7).

### What the lead's briefs and keepclone's CLAUDE.md should carry

- **The lead (F085, `milestone-lead`; not edited here):** once these
  skills carry the shell lines, a brief needs no shell rules. 384 of
  617 briefs repeated them, and the lead's own briefs are 19% of what
  its context re-reads.
- **keepclone's `CLAUDE.md` (the maintainer's):** nothing. Every run
  loads it, and the losses sit in three roles whose skills are
  narrower homes.
- **cairn's `CLAUDE.md`:** nothing, for the same reason.

## Files to Modify

| file | lines now | planned at most | why |
|---|---|---|---|
| `roady/skills/task-execute.md` | 311 | 317 | shell block (≤4), output to a file (1), background sentence (≤1) |
| `roady/skills/task-review.md` | 110 | 115 | shell block (≤4), output to a file (1) |
| `roady/skills/task-prepare.md` | 175 | 176 | Read the task's files |
| `roady/skills/task-create.md` | 235 | 236 | Read what `task new` wrote |
| `roady/skills/task-update.md` | 155 | 155 | the example uses `roadmap search` |

Each also gets its minor version step (veto 10).

## Task Checklist

1. Check the assumptions below against the tree; log each.
2. `task-execute`: the shell block in § 1; the output line in § 3; the
   background sentence.
3. `task-review`: the shell block and the output line in § 2.
4. `task-prepare`: the Read line under "What to read".
5. `task-create`: the Read line in § 3.
6. `task-update`: the example at line 86.
7. Bump the five versions.
8. Read each changed passage as the agent who must follow it: no line
   contradicts another line of the same skill (for example the
   background paragraph of `task-execute` § 3, or the `git diff` block
   of `task-review`'s "What to read").
9. Run the product checks; give the line counts before and after in
   `50-result.md`, with the numbers below as the expected movement.

## Boundaries

- No code change: not `bin/cairn_lib/guard/`, not roady's commands.
  The refusals are Claude Code's; the guard's design stays (veto 4).
- Do not edit `milestone-lead` or anything F085 is writing.
- Do not edit keepclone, its `CLAUDE.md`, or its store.
- Do not edit cairn's `CLAUDE.md`, `doc/toolbox.md` or a store's
  `instructions.md`/`00-RULES.md`: each is loaded by more runs than the
  roles that need the lines.
- Do not touch the reviewer's duty to run its own checks
  (`task-review` § 2), the executor's step size, or anything about the
  fixed start of a run: out of scope by the task.
- Do not change F086's scripts or data.
- No skill grows past the "planned at most" column.

## Definition of done

Product checks (no expected output):

```bash
uv run --python 3.11 --with pyyaml -m unittest discover -s bin/tests
cd roady && uv run --python 3.11 --with pyyaml -m unittest discover -s bin/tests
bin/cairn adr check
```

Assumptions about the tree, to check before the first edit:

- The five skills have the line counts in "Files to Modify".
- `roady/skills/task-update.md` line 86 is
  `grep -rl F014 "$(roady roadmap store)/tasks"`.
- `roady roadmap search` exists and takes one term.
- No skill yet says anything about Bash calls in a worktree, heredocs
  or Read before Edit.
- No test in `roady/bin/tests/test_skills.py` or
  `bin/tests/test_skills.py` pins the text that changes; they read the
  skills' frontmatter and names.
- `bin/cairn context <path>` fails in this repository with
  "doc/architecture/slices/schema.yml declares no registries" (seen
  during preparation); if it still does, use `bin/cairn adr for` and
  log it, and do not fix it here.

## How to measure

The next baseline runs F086's three commands, then, from this task's
`probe/` (in the store; `roady task path T027`):

```bash
uv run --python 3.11 python T027-probe.py <runs.jsonl> \
    <F086 probe dir> ~/.claude/projects <out dir>
uv run --python 3.11 python T027-causes.py <out dir>
uv run --python 3.11 python T027-fixed.py <runs.jsonl> \
    <F086 probe dir> ~/.claude/projects T027-probe.py
uv run --python 3.11 python T027-automode.py <out dir>/T027-refused.jsonl \
    <out dir>/T027-unread.jsonl
```

`probe/out/` holds this preparation's output (kept out of git). The
numbers that should move, per run of the role, against this baseline:

| question | number | where | baseline |
|---|---|---|---|
| 1 | refusals per executor / reviewer / preparer run | `T027-causes.py` § 1 "by role", divided by F086's runs per role | 1.78 / 1.37 / 0.60 |
| 1 | refusals of shape "heredoc writes a file" and "variable holds a path" | `T027-causes.py` § 1 | 174, 135 |
| 2 | unread edits after a shell view, per run | `T027-causes.py` § 2 "shown by cat/…" + "grep" | 324 in 853 runs |
| 2 | `edit_before_read` | F086-analyse.py § 8, "failed or denied tool calls by class" | 492 |
| 3 | reruns "first output filtered" + "first ran in the background", and their test time | `T027-causes.py` § 3 | 181, 0.86 h |
| 4 | share of "cat/sed -n/head of files" in shell output carried | `T027-causes.py` § 4 | 56.9% (expected to fall as reads move to Read) |
| 4 | carried tokens per run, executor | F086-analyse.py § 2 "carried M" / runs | must not rise |

Read the auto-mode table (`T027-automode.py`) beside them: runs on the
soft text fall without T027.

## Risks

- **The auto-mode text and T027 move the same numbers.** Compare runs on
  the same text (`T027-automode.py`), not before against after.
- **Read output is longer than `cat`** (line numbers). If carried tokens
  per executor run rise, the Read line costs more than it saves; that
  shows in the question-4 row.
- **A line read as forbidding the shell for tests or git.** The lines
  are about files; a reviewer reading them should find that unambiguous.
- **Claude Code changes its refusal rules.** The lines name the tools to
  use, not the refused shapes, so they stay true if the shapes change.
- **The 30-case sample is small.** The class split over all 1,086 is a
  regular expression; the sample is what checks it.
