# Result: F081

## Commit

Two commits on `feat/F081-run-the-gate-lines`, by the lead's brief
(see "Under a lead" below): `8ab81b6`, then `8600218` with the fixes
from review round 1 and no footer. The lead handles where
`Closes F081` ends up.

```text
fix(roadmap): let a reviewer probe its own copy, and answer findings in the log
```

The first commit's message:

```text
feat(roadmap): let the executor show a task is done, and a reviewer judge it

A plan's done gate asked the preparer to predict the proof on a tree it
could not see. The lines kept failing to answer their question, and
executors stopped or bent the code to pass them.

The plan now carries the product checks its paths imply and the
preparer's assumptions. The executor checks the assumptions at its
start and gives evidence per acceptance criterion after the change. A
new task-review skill judges that evidence with a fresh context and
ends in accept, back to the executor, or a signal to the lead.

Closes F081
```

Proposed for the store, naming the task without a keyword:

```text
doc(roadmap): judge a task by its evidence, and name the reviewer

The workflow rules still asked a plan for a done gate and named no
reviewer but the human. They now ask for product checks and
assumptions, evidence per criterion in the result, a review by the
task-review skill with three exits, and the executor's answers to a
review under "Review round N" in the log. Part of F081.
```

## Summary

The done gate is gone from the skills and the store's rules. A plan's
`Definition of done` now holds the product checks the paths imply and
the preparer's assumptions about the tree. The executor checks those
assumptions before its first edit, logs a broken one and goes on, and
ends with evidence per acceptance criterion under a new
`Acceptance Criteria` section of `50-result.md`. A new skill,
`task-review`, ships with roady: a fresh reviewer judges that evidence,
runs its own checks, and ends in accept, back to the executor, or a
signal to the lead. The reviewer probes in its own checkout, never the
executor's; the executor answers findings under `Review round N` in
`40-log.md`. Where to look first: `roady/skills/task-review.md`,
then §1 and §3 of `task-execute`, then §3 of `task-prepare`.

## Acceptance Criteria

Each line says what ran, what it showed, and how it could have failed.
The base is `f0659cf`; base copies of the skills were taken with
`git show f0659cf:<path>`.

1. **`task-prepare` and the plan template ask for assumptions and
   product checks, not predicted gate lines.**
   - `grep -cE "# (no issues|all green|returns nothing)"` on
     `task-prepare`: base 3, now 0. These were the expected-output
     comments of the old example.
   - `grep -ci assumption`: base 0, now 4. `grep -ci "product check"`:
     base 0, now 2. The template line now reads `Definition of done:
     the product checks, and your assumptions about the tree`. §2
     still says a criterion nobody can check is a wish.
   - A search of every shipped text and the store's rule files for
     `done gate|gate line|mechanical line|definition of done|baseline|
     expected output|returns nothing|all green|no issues` (excluding
     design notes and tests) finds only: the friction ledger and retro
     examples and the slices schema (left alone by the plan, or
     unrelated), the store schema's `Definition of done` heading (kept),
     and the new text that names the old gate as what not to write.
2. **`task-execute` checks the assumptions first, logs a broken one,
   and ends in evidence per criterion.**
   - `grep -c` on `task-execute`, base then now: "mechanical gate lines
     before the first edit" 1 → 0; "assumptions against your own tree
     before the first" 0 → 1; "A broken assumption is a log line, not
     an escalation" 0 → 1; "give evidence for each acceptance
     criterion" 0 → 1; "Review round N" 0 → 1 (also once each in
     `task-review` and the store's `instructions.md`).
   - The result's sections, extracted from each of the three sources
     with `sed` and `grep`: `task-execute` §5, store `instructions.md`
     and store `schema.yml` all read `Commit, Summary, Acceptance
     Criteria, Changes, Tests, Documentation, Follow-up`. Before the
     change none of them had `Acceptance Criteria`.
3. **`task-review` ships.**
   - `roady skills list` prints `task-review` with its description;
     `roady skills install` into a scratch directory printed
     `6 linked` (the reference page said 5 before).
   - `grep` on the skill finds "Start fresh" (fresh context), "could it
     have failed?" (evidence against criteria), "## 2. Run your own
     checks" and "your own checkout", the three exits `accept:`,
     `back:`, `signal:`, and "open an RFC" under `must_not`. It is 110
     lines.
   - No task id: `grep -nE "\b[A-Z]{1,3}[0-9]{3}\b"` on the skill exits
     1. The same pattern finds `'F048'` in `task-prepare` and
     `task-execute`, so it does find ids.
   - `WhatThisInstallationShipsTest` parses every shipped skill; the
     roady suite passed with the new file in it.
4. **The store's rule files say the same.** cairn's `instructions.md`
   (version 3.0) now names the product checks and assumptions in the
   plan, the assumption check and the evidence in Execution Rules, the
   `Acceptance Criteria` section, and the reviewer, its checks and the
   three exits in Review Rules. `00-RULES.md` names
   `reviewing_a_task: the task-review skill`. Not yet mirrored:
   `cmp` with keepclone's `instructions.md` was exit 0 before the edit
   and is exit 1 now (`differ: byte 45, line 3`). The lead's mirror is
   in Follow-up; this criterion is complete once that `cmp` is exit 0
   again.
5. **The five shapes are named.** By the lead's decision in review
   round 1 they are listed where evidence is written and judged, and
   `task-prepare` keeps one sentence pointing there. `grep -cE
   "explaining the absence|line wrapping split|already true on the
   base|tip, which moves|does not show"`: base 0 in every skill; now
   `task-execute` 5, `task-review` 5, `task-prepare` 0. `task-prepare`
   says "Write no check with its expected output", and why, and names
   `task-execute` for the shapes.

## Changes

| File | What it now does |
| --- | --- |
| `roady/skills/task-review.md` | New, version 1.0, 110 lines. Input and scope (probes only in its own copy, never the executor's worktree; no roady writes; no RFC), what to read with a fresh context, judging the evidence and the five shapes, own checks (mutation, or a close reading for text-only changes; probes; docs; `cairn context`, going on if it fails), three exits with the second round folded into `back`, a report that can carry findings and signals together |
| `roady/skills/task-execute.md` | Version 3.0. Assumptions checked before the first edit; a broken one is a log line; escalate only when it leaves no way to follow the plan inside its Boundaries; old gate lines read as assumptions. §3 "Show it is done": evidence per criterion, each able to fail, the five shapes, product checks from the diff, a failing check run on the base. Result gains `Acceptance Criteria`; review findings answered under `Review round N` in the log. §6 names `task-review` before the accept |
| `roady/skills/task-prepare.md` | Version 3.0. Criteria say what is different, not how it is proven, and each must be checkable. `Definition of done` = product checks without expected output, and assumptions. One sentence against expected output, naming `task-execute` for the shapes. A lasting rule goes to an ADR and a check or guard. §4 reads assumptions against the strategy |
| `roady/bin/roady_lib/task/transition.py` | Module docstring: every skill but `task-review` ends in a status change. No behaviour change |
| `roady/doc/reference/skills.md` | Lists `task-review` in the list, error and install samples (6 linked); says it is not a `roadmap next` action |
| `roady/doc/reference/roadmap.md`, `roady/doc/toolbox.md` | `human-review` is the accept; `task-review` is the judgement before it. The toolbox's `skills list` entry no longer says every name is a `roadmap next` action |
| `roady/doc/reference/task.md` | "Every skill but `task-review` … ends in a status change" |
| `roady/WORKFLOW.md` | A row for `/cairn:task-review <ID>` after `roady task review` |
| `CLAUDE.md` | `task-review` in the list of roady's skills |
| store `instructions.md` | Version 3.0; see criterion 4 |
| store `00-RULES.md` | `reviewing_a_task` in the index |
| store `schema.yml` | `Acceptance Criteria` in `50-result.md: recommended_sections` |

## Tests

Run on the final tree after review round 1, and by the pre-commit hook
at each commit:

- `uv run --python 3.11 --with pyyaml -m unittest discover -s bin/tests`:
  `Ran 645 tests … OK` (645 on the base too).
- the same from `roady/`: `Ran 692 tests … OK` (692 on the base).
- `bin/cairn adr check`: `no findings`.
- `roady/bin/roady task check`: `no findings`.

The change is text and one docstring; no test covers a skill's wording, so the
suites show nothing broke, not that the text is right.

## Documentation

Updated: the pages in Changes. Left alone, as the plan says: the design
notes, `doc/friction/00-RULES.md`, `skills/workflow-retro.md`, the
fixture under `roady/bin/tests/project/`, the other skills (their
`'F048'` example id included), and `SUGGESTED_ACTIONS` in
`roadmap/model.py` (veto row 8, decided by the lead).

## Under a lead

Steps of the skill the lead's brief took over: the status changes (the
lead ran `roady task start`; `roady task review` not run), the commit
in the checkout (made on the task branch, not pushed), and the store
commit (the store is left uncommitted for the lead).

## Follow-up

**Mirror into keepclone's store.** Before the edit, cairn's and
keepclone's `instructions.md` and `00-RULES.md` were byte-identical
and the `50-result.md` block of `schema.yml` was identical. So:

- copy cairn's `instructions.md` and `00-RULES.md` over keepclone's
  whole, then `cmp` both (expect exit 0);
- in keepclone's `schema.yml`, under `50-result.md:
  recommended_sections`, add `- Acceptance Criteria` after
  `- Summary`.

When committing cairn's store, take only `instructions.md`,
`00-RULES.md`, `schema.yml` and this task's directory: the store also
holds other sessions' uncommitted edits (F083, F084, F085).

**keepclone texts outside this task** (from the plan's inventory, not
touched): its lead memory file's "boundaries and done gate" and "each
gate grep can fail" (the lead skill, F085); "gate line" / "done gate"
for product checks in keepclone's `doc/toolbox.md`, `mobile/CLAUDE.md`,
`mobile/doc/slices/README.md`, `mobile/doc/slices/core/core.md`,
`mobile/doc/architecture/editor.md` and
`core/doc/architecture/bindings.md`.

**Overlap with F083.** F083's plan names `roady/doc/reference/skills.md`,
`roady/doc/reference/roadmap.md` and `roady/doc/toolbox.md`, which this
change also edits.

**`cairn context` fails in cairn's own checkout** with
`doc/architecture/slices/schema.yml declares no registries`, on the
base tree, so the skills' first read cannot be run here. Filed as
friction.
