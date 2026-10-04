# Log: F081

## Assumptions, checked before the first edit

Run under a lead. The lead started the task and owns every status
change and the store commit. The branch was cut from `f0659cf`.

| Assumption | Held? | What showed it |
| --- | --- | --- |
| `main` at `f0659cf` or later, checkout clean | yes | `git log -1 main` is `f0659cf`; `git status --short` printed nothing |
| Both suites pass, `adr check` clean | yes | cairn `Ran 645 tests … OK`; roady `Ran 692 tests … OK`; `bin/cairn adr check` printed `no findings`, exit 0 |
| The old phrases occur only at the inventory's places | yes | a grep for `done gate`, `gate line`, `mechanical line`, `Definition of done` outside `doc/design-notes/` found the inventory's lines, the friction ledger example, the retro example and the fixture `schema.yml`, nothing else |
| No test pins a skill's text or the number of skills | yes | `test_skills.py` writes its own fixture skills; `WhatThisInstallationShipsTest` only parses the real catalogue |
| roady reads only `required_sections` from `schema.yml` | yes | the only hit for `recommended_sections\|required_sections` in code is `roadmap/schema.py:112`, `required_sections` |
| Both stores' `instructions.md`, `00-RULES.md` and `50-result.md` schema block are identical | yes | `cmp` exit 0 for both files; `diff` of the block exit 0 |
| cairn's working set is empty; keepclone's holds B111 and B156 | partly | cairn's working set holds this task, in progress (the lead started it). keepclone's holds B111 and B156 |
| No other open task names the inventory's files | **no** | `roady task touching` names F083 (backlog) for `roady/doc/reference/skills.md`, `roady/doc/reference/roadmap.md` and `roady/doc/toolbox.md`. F083's plan is still uncommitted in the store. The two may meet at merge; reported to the lead, work goes on |

`cairn context <path>` could not be used: in this checkout it exits 1
with `doc/architecture/slices/schema.yml declares no registries`, on
the base tree, for any path. The plan's own reading stood in for it.

## Files the inventory missed

Two pages the change makes false, edited under "a doc the change makes
false":

- `roady/doc/reference/task.md`, "The transition commands": "Every
  skill ends in a status change". `task-review` writes nothing.
- `roady/doc/toolbox.md`, `skills list`: "The name it prints is what
  `roadmap next` reports as the action". `task-review` is not one.

## Decided by the lead

Veto row 8: `roadmap next` keeps `human-review` for a task in
`review`. No code change.

## Length

- `task-prepare` ends at 180 lines and `task-execute` at 303, inside
  the plan's limits (180, 304). To get there `task-execute` lost its
  two-stack example of product checks: its comments (`# must be
  clean`) were expected output, and `doc/toolbox.md` already names the
  project's commands.
- `task-review` ends at 128 lines, above the plan's aim of 80 to 110.
  The section separators the siblings carry were dropped; what is left
  is the plan's list. Not cut further.
- `task-review` gives no example id in its Input block. The siblings'
  `'F048'` example stays where it is; the plan leaves them alone.

## Wording of the five shapes

Veto row 11 calls the five shapes "what makes evidence unable to
fail". Two of them fail when they should pass: the grep that finds the
comment, and the diff against a moving `main`. The skills therefore
call them checks that "did not answer their question", and keep
"could it have failed" as a separate question for each piece of
evidence.

## The store

The store had uncommitted changes that are not this task's when the
edits were made: `tasks/backlog/` for F084 and F085, and an untracked
F083 plan. Only `instructions.md`, `00-RULES.md`, `schema.yml` and this
task's directory are this task's.

## Review round 1

Findings from the lead's review, each with what changed. All fixes are
in one commit on top of `8ab81b6`, without a footer.

1. **`task-review` told the reviewer to change code, yet forbade
   edits, and pointed at the executor's worktree.** The reviewer now
   works in its own checkout of the branch tip (its own worktree, or a
   copy where the change is not committed), never in the executor's.
   `may` allows probing in that copy and discarding it; `must_not`
   forbids touching the executor's worktree or branch. For a text-only
   change, the mutation is replaced by reading each changed passage as
   the agent who must follow it.
2. **A second round had nowhere to read answers from.** Lead's
   decision: the executor answers each finding in `40-log.md` under
   `Review round N` and updates `50-result.md` in place. Now said in
   `task-execute` §5, in `task-review`'s `back` exit, and in the
   store's Review Rules (`instructions.md`, still uncommitted).
3. **"the case below" was ambiguous.** `task-execute` §1 now says: stop
   and escalate only when a broken assumption leaves no way to follow
   the plan inside its Boundaries; otherwise log it and go on.
4. **A report could not carry a signal with findings.** The `signal`
   exit says it does not stop the review and one report can carry both;
   the report shape has `findings` and `signals`, and `exit` allows
   `back and signal`.
5. **`task-prepare` lost "a criterion nobody can check is a wish".**
   Restored: each criterion must be one that evidence can show.
6. **The five shapes belong where the evidence is written.** Lead's
   decision, overriding veto row 11: the list is in `task-execute` §3
   and stays in `task-review`; `task-prepare` keeps one sentence (write
   no check with its expected output, because it predicts a tree you
   cannot see) and names `task-execute` for the shapes.
7. **`transition.py` docstring said every skill ends in a status
   change.** Now "every skill but `task-review`, which writes
   nothing". Docstring only.
8. **`task-review` over 110 lines.** Now 110: the diagram, the repeated
   "lead, or the maintainer where no lead runs" and the "leave the tree"
   line are gone; §5 is folded into the `back` exit; Input and Scope
   share one block. One sentence says a brief may ask for another
   report shape, with the same content.
9. **`cairn context` failing.** `task-review` says to note the error
   and go on.

`task-execute` is now 311 lines, over the plan's 304: the five-shape
list (finding 6) and the round-N sentence (finding 2) are the growth.
`task-prepare` is 175.

## Review round 1, closed by the lead

Tip after the round: `8600218`. The same reviewer re-checked it and
accepted. The lead mirrors the rule files into keepclone's store at
the accept.
