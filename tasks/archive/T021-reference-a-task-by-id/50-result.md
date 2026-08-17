# Result

## Commit

```text
feat(meta): name a task by its id, and guard the rule

A path into the task directory is stale the moment the task moves
tiers, and F059 is about to move 64 of them. `cairn task path <ID>`
answers where a task sits, wherever it currently sits, so that nothing
has to write the path down; `cairn task check` reports what still
does, and the tracked .githooks/pre-commit runs it before a commit.

The two Dart comments citing F048 by path now cite it by id, which is
what 40 ADRs and architecture documents already do. 00-RULES.md keeps
the one counter-example a rule needs, exempt by name in the checker.

Closes T021
```

## Summary

The rule "a task is referenced by its id, never by its path" had no
lookup to replace the path with and no guard to hold it. It has both.

```text
cairn task path <ID>    id -> directory, wherever the task sits today
cairn task check        every file that still names a task by its path
        --install-hook  run that check before every commit in this clone
```

`task path` goes through the roadmap loader, which finds a task by its
`00-meta.yml` below `tasks/`, so the answer follows a task into whatever
tier F059 moves it to. `task check` scans what git tracks, exits 2 on a
finding — an answer, not a failure — and skips two things by design: the
task directory itself, which is history, and `doc/roadmap/00-RULES.md`,
which carries the rule and has to be able to show what it forbids.

The guard is enforced twice, because the hook misses `--no-verify` and
every clone where nobody turned it on: the hook for the commit, and a
test in `bin/tests/test_task.py` for the suite.

## Changes

| File | What it now does |
| --- | --- |
| `bin/cairn_lib/repository.py` | New. `REPOSITORY_ROOT`, and `tracked_files()` over `git ls-files -z`. Belongs to no group: the roadmap hangs off the root and the task group reports relative to it |
| `bin/cairn_lib/task/errors.py` | New. `TaskError(CairnError)`, raised by two modules here |
| `bin/cairn_lib/task/paths.py` | New. `task_directory()`, `path_references()`, `Reference`, the id pattern and the one-entry exemption. The scan is a pure function over a root, a file list and the prefix |
| `bin/cairn_lib/task/hook.py` | New. `install_hook()`: reads and writes `core.hooksPath` locally, idempotent, refuses a foreign value |
| `bin/cairn_lib/task/cli.py` | New. `add_group()`, the two handlers, `report_findings()`, `EXIT_PATH_REFERENCES`, and the prefix derived from the roadmap's default root |
| `bin/cairn_lib/task/__init__.py` | New. Re-exports the group's public names |
| `bin/cairn_lib/cli.py` | `GROUPS` gains the task group — the only change the top level needed |
| `bin/cairn_lib/roadmap/loading.py` | `DEFAULT_ROADMAP_ROOT` derives from `REPOSITORY_ROOT`; same value, verified |
| `bin/cairn` | Docstring: the group, its two usages, and exit code 2's second meaning |
| `bin/README.md` | The group table, the planned tree, the exit-code table, git as a dependency, the hook and how to turn it on |
| `bin/doc/task.md` | New. What both commands answer, what counts as a finding, the exemption, the hook, the structure |
| `bin/tests/test_task.py` | New. 20 tests: the lookup, the matching rules, the reporting, the backstop, the hook |
| `.githooks/pre-commit` | New, mode 755. Three lines: `exec bin/cairn task check` |
| `README.md` | A "Working in this repository" section: install PyYAML, turn on the hook |
| `doc/roadmap/00-RULES.md` | The rule names the guard beside the resolver, and says why this file is the exempt one |
| `doc/principles/P001-…` | `derives:` gains T021 |
| `doc/principles/P003-…` | `derives:` gains T021; `binds:` gains `.githooks/**` |
| `frontend/lib/notes/presentation/note_editor/note_editor_screen.dart` | The F048 citation is `` `F048` ``, matching line 666 in the same file |
| `frontend/test/notes/note_editor_screen_test.dart` | The same, and two comment lines became one |

## Tests

```text
python3 -m unittest discover -s bin/tests    100 tests, OK  (80 before)
fvm flutter analyze                          No issues found! (4.0s)
fvm flutter test test/notes/…_screen_test    +78 All tests passed!
fvm dart format --set-exit-if-changed        2 files, 0 changed
```

The 20 new tests: `path` against a roadmap in a temporary directory
(prints the directory, resolves a lowercase id, fails on an unknown id
with a message naming it and no traceback); the scan against a fixture
tree with no git involved (reports file, line and id; ignores a
placeholder, the bare directory, anything under the prefix, the exempt
file, a file that is not UTF-8, and one git lists that the tree no
longer holds); the reporting (the finding line, exit 2, advice on
stderr); this repository holding no finding; the hook being present and
executable; and `install_hook()` against a temporary `git init`
repository — it sets the path, is idempotent, and refuses a foreign
value.

By hand, from the repository root:

```text
task path F048 / f048            doc/roadmap/tasks/F048-editor-control-chrome
task path F999                   error: no task with id 'F999' … / exit 1
task check                       no path references / exit 0
task --help, cairn --help        name path, check, roadmap, task
git grep -nE …                   no output, tracked and --untracked alike
test -x .githooks/pre-commit     passes; sh .githooks/pre-commit exits 0
roadmap status | next | --json   byte-identical to the step-1 baseline
```

The guard was watched firing end to end: a path reference appended to
`doc/prototype.md` was reported as `doc/prototype.md:104: F048 named by
path`, by `bin/cairn task check` and by `sh .githooks/pre-commit`, both
exiting 2; the file was then restored and both went quiet.

`--install-hook` was **not** run against this repository — the boundary
forbids it, since `.git/config` is shared by three worktrees. The
maintainer still has to run it once:

```sh
bin/cairn task check --install-hook
```

The roadmap comparison needed one correction to mean anything: all three
baselines differ because this task's own status moved to `in-progress`,
which is a column `status` prints. Re-run against a copy of the roadmap
with the status put back, stdout, stderr and exit codes are identical for
all three commands. `40-log.md` has the detail.

## Documentation

Updated: `bin/README.md`, `bin/doc/task.md` (new), the root `README.md`,
`doc/roadmap/00-RULES.md`, P001 and P003.

Deliberately left alone:

```yaml
CLAUDE.md:        agents never commit, so the hook is not theirs to know
tasks/*:          26 path references in 20 task files, four of them in
                  this task's own description and plan. History; F059
                  rewrites the ones its move invalidates, and the check
                  skips the whole prefix
design note:      2026-08-17-agent-workflow.md is a dated record
bin/doc/roadmap.md: the roadmap group did not change what it answers
```

## Follow-up

```yaml
- id: pyyaml-blocks-the-hook
  what: >-
    `task check` reads no roadmap, but registering the groups imports
    the roadmap loader for DEFAULT_ROADMAP_ROOT, and that import
    SystemExits without PyYAML. Confirmed: on a clone without it, every
    commit is refused with "PyYAML is required. Install it with: pip
    install pyyaml". Actionable, but about the wrong subject.
  owner: F058's open follow-up
  mitigation: the root README's install line sits directly above the
    hook line, so the two are read together
- id: maintainer-turns-the-hook-on
  what: one command, once, and it covers all three worktrees
- id: the-other-four-task-commands
  what: new, place, accept, archive belong to F061, F063, F060, F059.
    Only the planned tree in bin/README.md mentions them
- id: broken-pipe-and-help-without-pyyaml
  what: F058's two other follow-ups, walked past untouched as the
    boundary required
```

## Friction

**A gate that diffs output the workflow itself changes.** Step 1 of the
plan captures the roadmap's output, step 11 diffs it — and step 1 of the
skill sets the task's status, which is one of the columns `status`
prints. Every line moved. The comparison is still worth making, but it
has to be made against a roadmap with the status put back, and the plan
did not say so.

**A document about the guard cannot show the guard's own output.** The
plan anticipated that a page showing the *wrong* shape must use the
placeholder form. It turns out `task path`'s *correct* output is the
same shape, so `bin/doc/task.md` prints the placeholder for its own
example and explains why. Worth knowing before writing the next page
that documents a path.

**Steps 6 and 7 do not survive writing the module in one pass.** "Add
the check, watch it report the one finding, then add the exemption" is
three lines apart in the same file. The finding was watched by running
the scan with the exemption emptied, which is the same evidence; a
checklist that splits one module into two steps buys a detour.

**`bin/cairn` was invoked with a relative path throughout.** Every
command in the plan's gate reads `bin/cairn …`, which fails silently
from anywhere but the repository root — the shell's working directory
after a `cd frontend` for `fvm` is one such place. Nothing broke that
was not obvious, but the gate would be sturdier written from `$(git
rev-parse --show-toplevel)`.
