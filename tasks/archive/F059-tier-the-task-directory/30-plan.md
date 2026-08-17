# Plan

# Analysis

## What the roadmap holds today

Measured on 2026-08-17, after `F058` and `T021` landed:

```text
129 task directories, all flat under doc/roadmap/tasks/
  67  done (65) or deprecated (2)   -> tasks/archive/
  59  backlog                       -> tasks/backlog/
   3  ready — F013, F052, F059      -> stay where they are
```

So the sweep is 126 renames and three directories left alone.

## What the code already does, and what it assumes

```text
roadmap/loading.py:77   rglob("00-meta.yml")   nesting needs no change
roadmap/loading.py:107  path = directory.relative_to(root)
                        already reports the tier: tasks/archive/<dir>
roadmap/loading.py:124  _check_task: status, directory-name, description
                        knows nothing about tiers, and stays that way
task/paths.py:27        EXEMPT — one entry, 00-RULES.md
task/paths.py:107       _is_scanned: everything under tasks/ is skipped
task/cli.py:31          EXIT_PATH_REFERENCES = 2
repository.py:9         "Nothing here writes"
.githooks/pre-commit    exec bin/cairn task check
```

Two things break on their own the moment a directory nests:

```text
.vscode/settings.json   maps the schema onto tasks/*/00-meta.yml — one
                        level, so validation stops at the tier
bin/README.md:52        the planned tree still names `task archive`
```

## The four documents that say the opposite

`00-RULES.md` already carries the three tiers; six places still
contradict it:

| Document | Line | What it says |
| --- | --- | --- |
| `CLAUDE.md` | 163 | "a task is a directory, whatever its status" |
| `doc/roadmap/instructions.md` | 31, 33 | "never a directory move" |
| `doc/roadmap/schema.yml` | 64 | "sit directly in their directory" |
| `doc/roadmap/schema.yml` | 262 | "the directory does not encode status" |
| `doc/roadmap/ROADMAP.md` | 17-23 | the tree, and "keeps its directory" |
| `doc/roadmap/ROADMAP.md` | 39 | the `tasks/*/00-meta.yml` mapping |

No ADR governs the roadmap directory; `00-RULES.md` and `schema.yml` do,
and the change to both is intended. The wording that survives is precise
rather than absolute: **status is recorded in `00-meta.yml` and nowhere
else; the tier is derived from it by a tool.** A tier is not a status —
three of the eight statuses share the working set — which is why
`tasks/<status>/` stayed rejected.

## The 28 path references, and who wrote them

| Where | Count | What happens |
| --- | --- | --- |
| living task files (backlog + working set) | 10 | become ids |
| `00-RULES.md`, the rule's counter-example | 1 | stays a path, gains its tier |
| inside finished tasks | 17 | left exactly as written |

Seven of the seventeen are recorded tool output or grep transcripts —
`T021`'s plan prints the directory `task path` answered with that day.
Rewriting one falsifies a record. That is what makes the archive the
guard's boundary rather than an exemption list: history is frozen by
where it sits, not by being named in `paths.py`.

The ten, by owning task and line:

```text
B012  10-description.md:90    a file in D007
F023  10-description.md:100   F052
F023  10-description.md:102   F050
F023  10-description.md:104   F026
F026  10-description.md:114   F054
F026  10-description.md:116   F023
F052  10-description.md:69    F023
F055  10-description.md:81    F026
F057  10-description.md:122   a file in T020
U003  10-description.md:17    a file in T009
```

Seven name a directory and become `` `F052` ``. Three name a file inside
one and become `` `T020`'s `10-description.md` `` — the id stays
move-proof and the reader still knows which file carried the point.

# Implementation Strategy

## The tier is a function of the status

```text
tier(backlog)                          = tasks/backlog/<id>-<slug>/
tier(done | deprecated | cancelled)    = tasks/archive/<id>-<slug>/
tier(ready | in-progress | review | blocked)
                                       = tasks/<id>-<slug>/
```

Every property this task wants falls out of that one function: the sweep
is "every task whose directory is not `tier(status)`", the guard is the
same predicate reported instead of repaired, and `F060`'s `accept` needs
no rule of its own.

## One verb: `cairn task organize`

```sh
bin/cairn task organize            # every task that is out of place
bin/cairn task organize F059       # one, in whichever direction
```

`organize` names the invariant rather than a direction. `archive` — the
name in `bin/README.md`'s planned tree — names one of three destinations
and would have to lie for the other two; `backlog → ready` and
`ready → backlog` are both real transitions. The tree entry is renamed in
the same pass.

Shapes rejected on the way:

| Rejected | Because |
| --- | --- |
| `task archive` + `task promote` | two verbs, one invariant; the rewrite-and-verify would exist twice, and `ready → backlog` has no home |
| `git mv` documented in `task-prepare` | the criterion asks that neither move be manual, and a skill cannot verify |
| a path rewriter inside the mover | with ids, a move invalidates nothing; the rewriter would exist to maintain the very form `T021` forbade |
| `tasks/<status>/<id>-<slug>/` | a move per transition; rejected in the design note |
| an exemption list for transcripts | grows from one entry to eight, and again with the next task that records output |
| `--dry-run` on `organize` | `task check` already prints exactly that list; two ways to ask one question |

## Where the code goes

```text
bin/cairn_lib/
├── repository.py        + move_tracked() — the one writer here
└── task/
    ├── tiers.py    NEW  tier_for_status(), tier_of(), misplaced(), organize()
    ├── paths.py         the boundary moves to tasks/archive/
    └── cli.py           + organize; check reports both finding kinds
```

`tiers.py` keeps the pure half pure: `tier_for_status` and `misplaced`
take a status and a loaded roadmap and answer with data, so the table
above is tested without a git repository. Only `organize` touches disk,
and it delegates the rename to `repository.move_tracked`.

`move_tracked` shells out to `git mv` rather than `Path.rename`, because
the criterion asks for renames in `git status`: `git mv` stages both
sides, so the rename is visible before the commit rather than after. It
is the first function in `repository.py` that writes, and the module
docstring says so and why.

`organize` takes no `--roadmap`, for `check`'s reason: it moves
directories inside this repository's git index, and a foreign roadmap has
no index here. `roadmap/` stays tier-agnostic, so `--roadmap` elsewhere
keeps working.

`check`'s exit code stays `2` and the constant becomes `EXIT_FINDINGS`:
two kinds of finding, one answer, and the hook only reads non-zero.

# Files to Modify

## The tool

| File | Why |
| --- | --- |
| `bin/cairn_lib/task/tiers.py` | new: the tier function, the drift query, the mover |
| `bin/cairn_lib/repository.py` | `move_tracked()`, and a docstring that admits one writer |
| `bin/cairn_lib/task/paths.py` | scan living task files; skip `tasks/archive/`; match a tier in the path |
| `bin/cairn_lib/task/cli.py` | the `organize` command; `check` reports drift; `EXIT_FINDINGS` |
| `bin/tests/test_task.py` | the tier table, drift, the mover, and the repository backstops |

The scan has to learn the tier segment as well as the boundary. Its
pattern is the task directory followed by an id, and after the sweep 126
of 129 tasks are one segment deeper — so without it the guard would pass
on the reference shape it now mostly meets.

## The documents

| File | Why |
| --- | --- |
| `doc/roadmap/instructions.md` | Source of Truth: status is metadata, the tier is derived |
| `doc/roadmap/schema.yml` | the layout, the status description, and a consistency rule for the tier |
| `doc/roadmap/task-meta.schema.json` | it mirrors `schema.yml`'s status description, sentence for sentence |
| `doc/roadmap/ROADMAP.md` | the structure tree, and the schema mapping |
| `CLAUDE.md` | the roadmap section's "whatever its status" |
| `doc/roadmap/00-RULES.md` | the counter-example gains its tier |
| `bin/README.md` | `archive` → `organize` in the planned tree |
| `bin/doc/task.md` | `organize`, the second finding kind, the archive boundary |
| `.vscode/settings.json` | `tasks/**/00-meta.yml` |

## The skills

| File | Why |
| --- | --- |
| `doc/roadmap/skills/task-create.md` | a new task is written into `backlog/` |
| `doc/roadmap/skills/task-prepare.md` | `organize` in the same commit as `status: ready` |
| `doc/roadmap/skills/task-execute.md` | how to find the task; the `backlog → in-progress` shortcut moves it |
| `doc/roadmap/skills/task-update.md` | `ready → backlog` moves the directory back |

# Task Checklist

1. `tiers.py`: `tier_for_status`, `tier_of`, `misplaced(roadmap)`,
   `organize(roadmap, ids)`. Create the tier directory before the first
   move into it; skip a task already in place; return what moved.
2. `repository.move_tracked(root, source, destination)`, and the
   docstring change that admits it.
3. `paths.py`: replace the `tasks/`-wide skip with `tasks/archive/`, and
   let the pattern match an optional tier between the directory and the
   id. `EXEMPT` stays at one entry.
4. `cli.py`: register `organize`; teach `check` the second finding kind
   and rename the exit constant.
5. Tests: the tier table; `misplaced` over a fixture roadmap; `organize`
   against a temporary `git init` tree, including idempotence and that
   history follows a file across the move; the two halves of the new
   boundary — a finding in a living task file, silence in
   `tasks/archive/`; and both repository backstops, no path reference and
   no task out of place. **Both backstops read.** A test that calls
   `organize` on this roadmap moves 126 directories as a side effect of
   running the suite; the mover is exercised on a temporary tree only.
6. Convert the ten living references, three of them in the file form.
7. The counter-example in `00-RULES.md`: add the tier it moved into.
8. The seven documents, then `.vscode/settings.json`.
9. The four skills.
10. `bin/cairn task check` — expect 126 tasks out of place, and 27 path
    references: the ten living ones plus the seventeen inside finished
    tasks, which are still scanned because the archive they are frozen by
    does not exist yet. The sweep in the next step silences those
    seventeen; only the ten are edited.
11. `bin/cairn task organize`, then the done-gate commands below.
12. Propose two commit messages: `feat(meta)` for the tool, the guard and
    the documents; `doc(roadmap)` for the 126 renames and the ten
    conversions.

# Boundaries

* **Nothing inside `tasks/archive/` is edited.** The directories move;
  their files do not. The seventeen path references and the seven
  transcripts are the record of what was true when written.
* **`EXEMPT` in `paths.py` stays at one entry.** If a second file seems
  to need one, the boundary is wrong, not the list.
* **`roadmap/` learns nothing about tiers.** Not `_check_task`, not
  `LIFECYCLE_ORDER`, not `model.py`. The loader reads a roadmap that may
  not be this one; the tier is the `task` group's rule.
* **No status, milestone, epic or score changes in the sweep.** It moves
  directories. A task whose status is wrong stays wrong and visible.
* **No milestone level under `archive/` or `backlog/`.** Both are flat;
  which milestone held what is a `roadmap status` query.
* **Slugs are not renamed**, so every rename is a pure move and
  `git log --follow` keeps working.
* **`organize` must not require a clean working tree.** It follows an
  uncommitted status edit — that is how the two land in one commit.
  `F060`'s `accept` is the command with preconditions.
* **Do not implement `cairn task accept`.** That is `F060`. Leave
  `organize` callable as a function so it has something to call.
* **This task's own `40-log.md` and `50-result.md` must not spell a real
  task path.** The guard now scans the working set, and this task sits in
  it. Use the placeholder form, or the id.
* **`epics/` and `milestones/` are untouched.**

# Definition of done

```sh
python3 -m unittest discover -s bin/tests      # all green
bin/cairn task check ; echo $?                 # "no findings", 0
bin/cairn task organize ; echo $?              # "nothing to move", 0
bin/cairn roadmap status | wc -l               # 129, as before the move
bin/cairn roadmap next && bin/cairn roadmap overview
bin/cairn task path F048                       # doc/roadmap/tasks/archive/...
git status --short | grep -c '^R'              # 519
git status --short -- doc/roadmap/tasks | grep -cv '^R'   # 2, both edits
ls doc/roadmap/tasks | wc -l                   # 5: three ready, backlog, archive
grep -rn "never a directory move" doc/ CLAUDE.md   # returns nothing
```

Git detects a rename per **file**, not per directory: 126 directories hold
519 files. What the criterion asks is that nothing reads as a delete, which
is the second line — the only non-rename entries under `tasks/` are the two
files this task edited in place.

`git log --follow` across the move needs the move committed, and no command
here commits. It is covered instead by a test that commits inside a
temporary tree, and becomes observable in this repository at the maintainer's
commit.

`bin/cairn task check` is also the hook, so the last commit of this task
proves the guard on itself.

# Risks

| Risk | What would show it |
| --- | --- |
| A partial sweep leaves a half-moved tree | `organize` moves one task per `git mv` and prints each; re-running skips what is in place, so the fix is to run it again |
| Rename detection fails and 126 directories read as deletes | `git status --short \| grep -c '^R'` is in the gate; content is unchanged, so similarity is 100% |
| The extended scan finds a living reference this plan did not count | `task check` in step 10 lists them before anything moves; more than the ten means re-measure, not silence the check |
| The `**` glob is not honoured by the YAML extension | open a nested `00-meta.yml` and mistype a field; the schema should still object |
| The hook now blocks a commit mid-edit — status flipped, directory not moved | intended, and the message names the command that fixes it; `bin/doc/task.md` says so |
| A future living task needs to record output containing a real path | it will trip the hook; the placeholder form is the way out, and `bin/doc/task.md` documents it |
