# Plan

# Analysis

## What exists today

`bin/cairn` is one entry point with one group. The top level knows a list
of groups and nothing about any command (`bin/cairn_lib/cli.py:21`), a
group registers itself through `add_group(groups)`, and the failure path
belongs to the top level: it catches `CairnError` and `OSError`, prints
`error: …` and exits 1.

```text
bin/
├── cairn                 sys.path, then cairn_lib.cli.main
├── cairn_lib/
│   ├── cli.py            GROUPS = (roadmap_cli,)
│   ├── errors.py         CairnError
│   ├── exits.py          EXIT_OK, EXIT_ERROR
│   └── roadmap/          the first group; loader, model, three commands
├── doc/roadmap.md        one reference file per group
└── tests/                80 tests, unittest, no test dependency
```

`bin/README.md` records the command-tree convention and the planned tree,
in which `cairn task new | path | place | accept | archive` is already
written down. `path` is this task's; the other four belong to F061, F063,
F060 and F059.

The loader already answers the lookup this task needs. `loading.py:78`
globs `tasks/**/00-meta.yml`, so a task is found wherever it sits, and
`loading.py:108` stores `path` as the directory relative to the **roadmap
root** (`tasks/F048-editor-control-chrome`). What `cairn task path` has to
print is relative to the **repository root**, which is one join away.

## What the repository actually holds

Measured on 2026-08-17 by reading every tracked file:

```text
1033 tracked files, 2.7 MB scanned, 11 skipped as not UTF-8
scan cost: 49 ms, plus 2 ms for git ls-files
```

Three references outside `doc/roadmap/tasks/` name a task by path:

| File | Line | Id | |
| --- | --- | --- | --- |
| `frontend/lib/notes/presentation/note_editor/note_editor_screen.dart` | 552 | F048 | convert |
| `frontend/test/notes/note_editor_screen_test.dart` | 748 | F048 | convert |
| `doc/roadmap/00-RULES.md` | 20 | F054 | the rule's own counter-example |

Both code sites are a parenthetical citation at the end of a comment, and
the file already uses the bare-id form eleven lines further down
(`note_editor_screen.dart:666` — `(\`F006\`)`), which is also what the 40
ADR and architecture files do. So the conversion has a precedent to copy
rather than a style to invent.

Three shapes must **not** match, and all three exist today:

```text
doc/roadmap/tasks/                      the directory itself   design-notes/00-RULES.md:85
doc/roadmap/tasks/<task>/00-meta.yml    a placeholder          skills/task-execute.md:15
doc/roadmap/tasks/<task-id>-<slug>/     a placeholder          skills/task-create.md:115
```

Requiring an id — `[A-Z][0-9]+` after the prefix — excludes all three
without an exception list.

## What is settled, and by whom

The three open questions were put to the maintainer on 2026-08-17:

```yaml
the check:      its own command, cairn task check
                (F058's follow-up asked this: the "later cairn check" it
                 named has no owning noun; the task group owns this one)
enforcement:    a tracked .githooks/pre-commit, turned on per clone by
                cairn task check --install-hook, noted in the root README;
                plus a test asserting this repository is clean, for the
                routes the hook misses (--no-verify, a clone never set up)
the exemption:  an allowlist in the checker naming doc/roadmap/00-RULES.md,
                with the reason — the rule has to show what it forbids
```

Nothing here contradicts an ADR; no ADR governs `bin/`. Two principles
do: P001 (*tool narrows, agent argues*) `binds: bin/**` and is the reason
this is a command rather than a paragraph, and P003 (*an instruction
violated twice becomes a guard*) is the reason it gets a hook — the rule
was violated exactly twice before it was written down.

# Implementation Strategy

## The shape

```text
bin/
├── cairn                       docstring gains the group and the exit code
├── cairn_lib/
│   ├── cli.py                  GROUPS = (roadmap_cli, task_cli)
│   ├── repository.py           NEW  REPOSITORY_ROOT, tracked_files()
│   ├── roadmap/loading.py      DEFAULT_ROADMAP_ROOT via REPOSITORY_ROOT
│   └── task/                   NEW  the group
│       ├── __init__.py
│       ├── errors.py           TaskError(CairnError)
│       ├── paths.py            task_directory(), path_references()
│       ├── hook.py             install_hook()
│       └── cli.py              add_group(); the two handlers
├── doc/task.md                 NEW  the group's reference page
└── tests/test_task.py          NEW
.githooks/pre-commit            NEW  tracked, mode 755
```

`repository.py` exists because two things now need the repository root:
`task/paths.py`, and `roadmap/loading.py`, which computes it today inline
as `parents[3]`. One expression, one place. `tracked_files()` shells out
to `git ls-files -z` — the first subprocess in cairn, and the honest
answer to "what does the repository hold": it excludes `frontend/build/`,
which holds copies of the very Dart comments being scanned.

`TaskError` gets its own module rather than sitting in the module that
raises it, as `RoadmapError` does in `loading.py`. Two modules raise this
one, and neither is the other's owner.

## `cairn task path <ID>`

```sh
$ bin/cairn task path F048
doc/roadmap/tasks/F048-editor-control-chrome
$ bin/cairn task path F999 ; echo $?
error: no task with id 'F999' in doc/roadmap
1
```

Repository-relative, no trailing slash, one line, nothing else on stdout,
so it composes: `cat "$(bin/cairn task path F048)"/10-description.md`. The
id is upper-cased before lookup, so `f048` resolves. `--roadmap` is
accepted, as on every roadmap command; when the roadmap given is not
inside the repository, the absolute path is printed instead.

## `cairn task check`

```sh
$ bin/cairn task check
frontend/lib/notes/.../note_editor_screen.dart:552: F048 named by path
1 path reference. Name the task by its id; bin/cairn task path <ID>
resolves one. See doc/roadmap/00-RULES.md.
$ echo $?
2
```

Exit 2, not 1: 1 means the tool could not do its work, and findings are an
answer. `roadmap next` already uses 2 for an answer of its own, which is
the convention `exits.py` names.

The scan is a pure function over a file list, so the matching rules are
tested against a fixture tree with no git involved:

```python
path_references(root, files, prefix) -> tuple[Reference, ...]
```

* `prefix` is `doc/roadmap/tasks`, derived once in `cli.py` from
  `DEFAULT_ROADMAP_ROOT` relative to `REPOSITORY_ROOT`.
* files under the prefix are skipped — they are history, and F059 rewrites
  what its move invalidates.
* `EXEMPT = ("doc/roadmap/00-RULES.md",)`, with the reason in a comment.
* a file that does not decode as UTF-8 is skipped, not an error. Eleven
  tracked files are in that state.

No `--roadmap` on this command. It is a guard over *this* repository's
convention, and a second roadmap has nothing to say about it.

## The hook

The hook script is tracked, so it is reviewable and versioned and F064 has
somewhere to add the fvm guard later. Turning it on is per clone, because
`core.hooksPath` is git config rather than repository content — and the
three worktrees share one `.git`, so one install covers all of them.

```sh
# .githooks/pre-commit
#!/bin/sh
# A task is referenced by its id, never by its path (doc/roadmap/00-RULES.md).
exec bin/cairn task check
```

`--install-hook` writes no file. It runs `git -C <root> config
core.hooksPath .githooks`, is idempotent, prints what it changed, and
refuses when the setting already points somewhere else rather than
overwriting another guard. `-C <root>` is explicit so a test against a
temporary repository cannot reach the real one.

## Shapes rejected

| Rejected | Because |
| --- | --- |
| `git grep -nE …` for the scan | Fast, but the matching rules then live in pathspec magic and are only testable inside a git repository. 49 ms of Python buys fixtures. |
| A shared `add_roadmap_option` helper | Five lines of argparse, against coupling every group's help wording to one module. Each group owns its parser. |
| `--roadmap` on `check` | The prefix it would vary is the thing being enforced. |
| `--install-hook` writing the hook file | Then the hook is machine state, not repository content, and nobody reviews it. |
| Exit 1 on findings | Conflates "found something" with "broke". |

# Files to Modify

| File | Why |
| --- | --- |
| `bin/cairn_lib/repository.py` | New. `REPOSITORY_ROOT`, `tracked_files()` |
| `bin/cairn_lib/task/__init__.py` | New. Re-exports the group's public names |
| `bin/cairn_lib/task/errors.py` | New. `TaskError(CairnError)` |
| `bin/cairn_lib/task/paths.py` | New. `task_directory()`, `path_references()`, `Reference`, the pattern and the exemption |
| `bin/cairn_lib/task/hook.py` | New. `install_hook()` |
| `bin/cairn_lib/task/cli.py` | New. `add_group()`, the two handlers, `EXIT_PATH_REFERENCES` |
| `bin/cairn_lib/cli.py` | `GROUPS` gains the task group |
| `bin/cairn_lib/roadmap/loading.py` | `DEFAULT_ROADMAP_ROOT` derives from `REPOSITORY_ROOT`; same value |
| `bin/cairn` | Docstring: the group, its two usages, exit code 2's second meaning |
| `bin/README.md` | Group table gains `task`; the planned tree gains `check`; exit-code table; the hook and how to turn it on |
| `bin/doc/task.md` | New. What the two commands answer, the rule they serve, the exemption, the hook |
| `bin/tests/test_task.py` | New. See the checklist |
| `.githooks/pre-commit` | New, mode 755 |
| `README.md` | A short "Working in this repository" section with the install line |
| `doc/roadmap/00-RULES.md` | The rule names the guard that holds it (`check:`), beside the `resolve:` it already names |
| `doc/principles/P001-tool-narrows-agent-argues.md` | `derives:` gains this task |
| `doc/principles/P003-repeated-violation-becomes-a-guard.md` | `derives:` gains this task; `binds:` gains `.githooks/**` |
| `frontend/lib/notes/presentation/note_editor/note_editor_screen.dart` | Line 552: the path becomes `` `F048` `` |
| `frontend/test/notes/note_editor_screen_test.dart` | Line 748: the same |
| `doc/roadmap/tasks/T021-…/40-log.md`, `50-result.md` | The task's own record |

Neither `bin/README.md` nor `bin/doc/task.md` may write a concrete id in
path form when showing the wrong shape — `doc/roadmap/tasks/<id>-<slug>/`
is the counter-example to use, so the exemption list stays at one entry.

# Task Checklist

1. Capture the baseline before touching anything: `bin/cairn roadmap
   status`, `next`, and `next --json` into the session scratchpad. The
   roadmap group's output must not move.
2. `bin/cairn_lib/repository.py`: `REPOSITORY_ROOT` and `tracked_files()`.
   Point `roadmap/loading.py` at it and confirm the value is unchanged.
3. `bin/cairn_lib/task/`: `errors.py`, then `paths.py` with
   `task_directory()` and `path_references()`.
4. `bin/cairn_lib/task/cli.py` with the `path` command; register the group
   in `cairn_lib/cli.py`. `bin/cairn task path F048` now answers.
5. Convert the two Dart comments. Keep the sentence; replace the path with
   `` `F048` ``, matching `note_editor_screen.dart:666`. Both files stay
   inside 80 columns.
6. Add the `check` command. It now reports exactly one finding — the
   exemption is not written yet, so this is the moment to see it fire.
7. Add `EXEMPT` with its reason. The check reports nothing and exits 0.
8. `.githooks/pre-commit`, `chmod 755`, and `hook.py` with
   `install_hook()`; wire `--install-hook` into the `check` parser.
9. `bin/tests/test_task.py`:
   * `path` prints a fixture task's directory; an unknown id fails with a
     message naming it and no traceback; a lowercase id resolves.
   * the scan reports file, line and id; ignores a `<id>-<slug>`
     placeholder, a bare `doc/roadmap/tasks/` mention, anything under the
     prefix, and the exempt file; skips a file that is not UTF-8.
   * this repository holds no path reference — the backstop.
   * `.githooks/pre-commit` exists and is executable.
   * `install_hook()` against a temporary `git init` repository sets
     `core.hooksPath`, is idempotent, and refuses a foreign value.
10. Docs: `bin/README.md`, `bin/doc/task.md`, root `README.md`,
    `doc/roadmap/00-RULES.md`, P001 and P003.
11. Run the done gate. Diff the roadmap baseline.

# Boundaries

* **Do not rewrite the references inside `doc/roadmap/tasks/`.** 23 lines
  in 19 task files name a task by path. They are history; F059 rewrites
  the ones its move invalidates. The check skips the whole prefix.
* **Do not change what the roadmap group prints.** `status`, `next`,
  `overview` — stdout, stderr and exit codes stay byte-identical. The only
  permitted edit there is where `DEFAULT_ROADMAP_ROOT` gets the repository
  root from; its value must not move.
* **Do not add the other four `task` commands, not even a stub.** `new`,
  `place`, `accept` and `archive` belong to F061, F063, F060 and F059.
  Only the planned tree in `bin/README.md` mentions them.
* **Do not tier the task directory.** That is F059. `task path` must keep
  working when it happens, which the loader's `rglob` already guarantees;
  nothing in this task may assume the flat layout.
* **Do not run `--install-hook` against this repository.** It writes
  `.git/config`, which the maintainer's three worktrees share. Verify it
  against a temporary repository; the maintainer turns it on once,
  deliberately.
* **Do not touch the two Dart files beyond the comment text.** No code, no
  test logic, no assertions. `note_editor_screen_test.dart:748` must still
  check what it checks.
* **Do not fix the two `F058` follow-ups you will walk past** — `status`
  piped into `head` raising `BrokenPipeError`, and `cairn --help` failing
  when PyYAML is absent. Both are real; neither is this task.
* **Do not edit `CLAUDE.md`.** Agents never commit, so the hook is not
  theirs to know about; the root README is where it belongs.
* **Do not rewrite `doc/design-notes/2026-08-17-agent-workflow.md`.** It is
  the dated record of the session that produced this task.

# Definition of done

Run from the repository root unless the line says otherwise.

```sh
python3 -m unittest discover -s bin/tests            # all green

bin/cairn task path F048                             # doc/roadmap/tasks/F048-editor-control-chrome
bin/cairn task path f048                             # the same line
bin/cairn task path F999 ; echo $?                   # error: no task with id 'F999' … / 1
bin/cairn task check ; echo $?                       # no path references / 0
bin/cairn task --help                                # names path and check
bin/cairn --help                                     # names roadmap and task

git grep -nE "doc/roadmap/tasks/[A-Z][0-9]+" -- . \
  ':(exclude)doc/roadmap/tasks' \
  ':(exclude)doc/roadmap/00-RULES.md'                # no output

test -x .githooks/pre-commit                         # passes

bin/cairn roadmap status  > after-status.txt         # diff against the
bin/cairn roadmap next    > after-next.txt           # step-1 baseline:
bin/cairn roadmap next --json > after-next.json      # no differences

cd frontend && fvm flutter analyze                   # no issues
cd frontend && fvm flutter test test/notes/note_editor_screen_test.dart
```

The `git grep` line was run while this plan was written and prints exactly
the two Dart sites today; after step 5 it prints nothing. Backend checks
are not in this gate — nothing here reaches either side of the wire.

# Risks

| Risk | What would show it |
| --- | --- |
| The hook inherits `cairn`'s PyYAML import, which `SystemExit`s at group registration. A clone without PyYAML cannot commit at all, with a message about the roadmap. | `pip uninstall pyyaml` then `bin/cairn task check`. It is F058's open follow-up; record it in the result rather than fixing it, and let the README's install line stand next to the hook line. |
| `core.hooksPath` is repository config, so `--install-hook` changes behaviour for every worktree at once. | Intended, and the reason the boundary forbids running it here. The result must say the maintainer still has to run it. |
| ~100 ms added to every commit, most of it interpreter start. | Measured: 49 ms of scan over 2.7 MB, 2 ms for `git ls-files`. If it ever hurts, the scan is one function and `git grep` is behind it. |
| The pattern is `[A-Z][0-9]+`, broader than the five prefixes `schema.yml` defines. | Deliberate: a sixth prefix must not need a code change. A false positive would be a path under `doc/roadmap/tasks/` naming something that is not a task, which cannot exist. |
| A future doc writes the forbidden shape as an example and trips its own guard. | It already nearly happened — `bin/doc/task.md` is the next place. The placeholder form is the answer; the exemption list stays at one entry, and growing it is a decision, not a reflex. |
| `git ls-files` makes git a dependency of a command that used to need only Python. | It is a repository tool in `bin/`, F060 needs git regardless, and `bin/README.md` says so under install. |
