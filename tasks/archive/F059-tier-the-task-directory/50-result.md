# Result

## Commit

Two commits, and the **order matters**: the sweep first, the tool second.
A tool-first commit would be a hash whose code defines three tiers while
126 tasks sit outside them — the state its own guard exists to refuse.

```text
doc(roadmap): put every task in the tier its status implies

126 of 129 task directories move: 67 finished ones into archive/, 59
not started into backlog/. Three ready tasks stay in the working set,
which is what an editor and an agent should see first. Content is
untouched, so every move is a pure rename and history follows it.

Ten references between living tasks named a directory instead of an
id and would have broken on the move; they name the id now. The
seventeen inside finished tasks are left exactly as written — a plan
that quotes what a tool answered that day is a record, not a mistake.

Closes F059
```

```text
feat(meta): derive a task's tier from its status, and guard it

The tier was a rule four documents contradicted and nothing enforced.
It is now a function of the status: cairn task organize moves a task
to where its status says it belongs, cairn task check reports the two
disagreeing, and the pre-commit hook refuses that commit. One
invariant, so accepting a task needs no rule of its own.

The guard's boundary moves from the whole task directory to the
archive. A living task is scanned like any other file; a finished one
is frozen by where it sits, which keeps the exemption list at one
entry as more tasks record tool output.

Closes F059
```

Both carry `Closes F059`; the maintainer may prefer it only on the second.

## Summary

`doc/roadmap/tasks/` had 129 flat directories, 67 of them finished. It now
has three tiers, and which tier a task sits in is derived from its status
rather than maintained by hand:

```text
tier(ready | in-progress | review | blocked) = tasks/<id>-<slug>/
tier(backlog)                                = tasks/backlog/
tier(done | deprecated | cancelled)          = tasks/archive/
```

Every property falls out of that one function. `cairn task organize` is
the sweep — "every task whose directory is not `tier(status)`" — and
`cairn task check` is the same predicate reported instead of repaired, so
the pre-commit hook refuses a tree where a status was flipped without the
move. `F060`'s `accept` calls `organize` rather than inventing a rule.

The rename is a `git mv`, staged, which is what lets the move and the
status edit that caused it ride one commit and keeps `git log --follow`
working across it.

Reviewing this is two reads: the tool and the documents, then a diff of
519 renames with no content change.

## Changes

### The tool

| File | What it now does |
| --- | --- |
| `bin/cairn_lib/task/tiers.py` | new. `tier_for_status`, `tier_of`, `misplaced` are pure; `organize` is the only one that touches disk |
| `bin/cairn_lib/repository.py` | `move_tracked()` — one `git mv`, and the module docstring admits its one writer |
| `bin/cairn_lib/task/paths.py` | the scan stops at `tasks/archive/` instead of `tasks/`, and matches an optional tier before the id |
| `bin/cairn_lib/task/cli.py` | the `organize` command; `check` reports both finding kinds; `EXIT_PATH_REFERENCES` → `EXIT_FINDINGS` |
| `bin/tests/test_task.py` | the tier table, `tier_of`, `misplaced`, `organize`, the new boundary, and both repository backstops |

`bin/cairn_lib/roadmap/` is untouched: the loader reads a roadmap that may
not be this one, so the tier stays the `task` group's rule. It already
globbed recursively and already reported a path relative to the roadmap
root, so it needed no change to see the tiers.

### The roadmap

* 126 directories moved; 67 into `archive/`, 59 into `backlog/`.
* Ten references between living tasks became ids. Seven named a directory
  and became `` `F052` ``; three named a file inside one and became
  `` `T020`'s `10-description.md` ``, so the reader still knows which file
  carried the point.
* `00-RULES.md` names `organize` and the archive boundary, and its
  counter-example — the one path this repository allows — gained the tier
  it moved into.

### The documents

| File | What changed |
| --- | --- |
| `CLAUDE.md` | "a task is a directory, whatever its status" → three tiers, derived |
| `doc/roadmap/instructions.md` | Source of Truth: status is metadata, the tier follows from it |
| `doc/roadmap/schema.yml` | the tier layout, the status description, and a consistency rule |
| `doc/roadmap/task-meta.schema.json` | the same status sentence, which editors validate against |
| `doc/roadmap/ROADMAP.md` | the structure tree, and the `tasks/**` schema mapping |
| `doc/roadmap/00-RULES.md` | `organize`, the guard's boundary, the counter-example's tier |
| `bin/README.md` | `archive` → `organize` in the planned tree; the exit code; why no test sweeps this repository |
| `bin/doc/task.md` | `task organize`, the second finding kind, and the archive as a boundary rather than a list |
| `.vscode/settings.json` | `tasks/*/00-meta.yml` → `tasks/**/00-meta.yml` |

### The skills

| File | What changed |
| --- | --- |
| `task-create.md` | a new task is written into `backlog/` |
| `task-prepare.md` | `organize` in the commit that sets `status: ready`; find the task with `task path` |
| `task-execute.md` | find the task by id; the `backlog → in-progress` shortcut moves it; the working set is scanned, so a log may not spell a path |
| `task-update.md` | `ready → backlog` and `in-progress → backlog` take the directory with them |

## Tests

```text
python3 -m unittest discover -s bin/tests        126 tests, OK
```

Added: the tier table over all eight statuses and an unknown one;
`tier_of` including a directory nested deeper than a tier; `misplaced`
over a fixture roadmap — in place, both directions, id order, a subset,
an unknown id; `organize` against a temporary `git init` tree — the move,
creating the tier, idempotence, a rename in `git status`, `git log
--follow` across the move, an uncommitted status edit, and a named
subset; and the two halves of the new boundary, a finding in a living
task file and silence in `tasks/archive/`.

Both repository-level backstops read: no tracked file names a task by its
path, and no task sits outside its tier.

The done gate, over this repository:

```text
bin/cairn task check              "no findings", 0
bin/cairn task organize           "nothing to move", 0
bin/cairn roadmap status | wc -l  129
bin/cairn roadmap next            recommends F059, exit 0
bin/cairn roadmap overview        129 tasks, 22 columns
bin/cairn task path F048          doc/roadmap/tasks/archive/<id>-<slug>
git status --short | grep -c '^R' 519
ls doc/roadmap/tasks | wc -l      5
grep -rn "never a directory move" doc/ CLAUDE.md   nothing
```

Two gate lines were wrong and are corrected in the plan. `grep -c '^R'`
expected 126: git detects a rename per file, and 126 directories hold 519
of them. `git log --follow` on this repository needs the move committed,
which no command here does — it is asserted inside the temporary tree
instead, and becomes observable here at the maintainer's commit.

Not run: `flutter analyze`, `flutter test`, `gradlew test`. Nothing under
`frontend/` or `backend/` changed.

## Documentation

Updated in the same pass: the eight files and four skills above. No ADR —
no decision record governs the roadmap directory; `00-RULES.md` and
`schema.yml` do, and the change to both was the intended one.

Left alone deliberately:

* **Everything inside `tasks/archive/`.** The directories moved; their
  files did not. Seventeen path references and seven recorded transcripts
  are the record of what was true when written.
* **`doc/design-notes/2026-08-17-agent-workflow.md`**, which describes an
  archive command that rewrites paths — a shape this task rejected, under
  a name that became `organize`. `doc/design-notes/00-RULES.md` says a
  note is never edited to stay current.
* **`bin/cairn_lib/roadmap/`** — not `_check_task`, not `LIFECYCLE_ORDER`,
  not `model.py`.

## Follow-up

* `F060`'s `cairn task accept` calls `organize` for the move to the
  archive. The function takes ids and has no precondition on the working
  tree, which is what `accept` needs; the preconditions are `accept`'s.
* `roadmap next` prints a `Path:` line. It resolves a task the way `task
  path` does, so it is not a rule violation, but a reader copying it into
  a file would create one. Whether the field should print the id instead
  is a question for whoever next touches that output.
* `schema.yml`'s new consistency rule — "task directory MUST sit in the
  tier its status implies" — is enforced by the `task` group rather than
  by the loader's `_check_task`, which is where the other rules in that
  list live. Deliberate here; if a third such rule appears, the split is
  worth revisiting.

## Friction

* **The plan's inventory of contradicting documents came from prose.**
  `task-meta.schema.json` carries `schema.yml`'s status description
  sentence for sentence and was missed, and it is the copy an editor
  actually validates against. A grep for the sentence found it; a grep for
  the file's role would not have.
* **A test that drove the CLI rewrote the repository.** `task organize`
  takes no `--roadmap` by design, so the obvious shape of the tier
  backstop — run the command, expect "nothing to move" — moved 126
  directories while the suite ran. The mistake was cheap here because the
  sweep was the intended end state, and would not have been on any other
  task.
* **Two gate numbers were plausible and wrong.** 126 renames and a
  `git log --follow` line both read as verifiable and neither was, one
  because git counts files and one because the check needs a commit the
  workflow forbids. A gate line that cannot run before the maintainer's
  commit is worth marking as such when the plan is written.
* **The guard cannot see the file being written.** `task check` reads
  `git ls-files`, so a log or a result an agent has just created is
  invisible to it until someone stages the file. Both of this task's new
  files did contain a real path, and finding them took a hand-run scan
  over `--cached --others`. `T021` recorded the same gap from the other
  side; this is the second task where the fix was to remember to look.
* **Step order hid a count.** Checklist step 10 asked for the pre-sweep
  reading of `task check` and predicted only one of its two numbers,
  because the boundary it relies on is created by step 11. Reading the
  gate against the step that produces it would have caught it.
