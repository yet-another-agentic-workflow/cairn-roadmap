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
