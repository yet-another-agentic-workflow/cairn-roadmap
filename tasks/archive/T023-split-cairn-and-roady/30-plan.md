# Plan — Split the tool into cairn and roady

# Analysis

The coupling is one file. `bin/cairn_lib/context/cli.py` imports:

```python
from ..roadmap.loading import DEFAULT_ROADMAP_ROOT, load_roadmap
from ..roadmap.touching import mentions
```

Everything else already sits behind group boundaries — `adr`, `arch`,
`guard` import nothing from `roadmap` or `task`, and `roadmap` and `task`
import nothing from them. The two tools are already there; only the
entry point and four shared modules are common.

What each side actually uses of `repository.py`, measured:

```yaml
cairn: tracked_files                     (adr, arch, context)
roady: tracked_files, move_tracked, current_branch, commits_ahead,
       commits_behind, uncommitted, branches, tree_directories,
       worktrees, worktree_holding, branch_checkouts, stage, amend_head
```

So the git plumbing is not really shared: cairn uses one function of the
thirteen. `errors.py`, `exits.py` and `cli.py` are conventions, tens of
lines each. `configuration.py` (T022) is discovery, and roady needs its
own because a project may adopt roady without cairn.

`touching.py` (128 lines) decides whether a task mentions a path. That is
a statement about task content, so it belongs to roady, and it is exactly
what cairn will stop importing.

# Implementation Strategy

**Duplicate the conventions, do not share them.** Two products that are
meant to be separately adoptable cannot share a library; a shared package
is a third thing to version and the moment it exists both tools acquire a
dependency neither wanted. The duplication is bounded and each copy holds
only what its tool uses:

```yaml
cairn keeps: _git_output + tracked_files  (~40 lines of repository.py)
roady keeps: repository.py entire
both get:    their own errors.py, exits.py, cli.py, configuration.py
```

**Make the one edge a command call.** Cairn stops importing the roadmap
and starts running the provider declared in `cairn.yml`:

```sh
roady task touching frontend/lib/notes --json
```

```json
{"tasks": [{"id": "F055", "status": "backlog",
            "title": "Persist the notes order in the account settings"}]}
```

That is the integration point being real rather than named. A provider
that is not roady is a different command producing the same JSON — which
is why no adapter class is needed, now or later.

Failure is the shape `holders` already established: when the command is
missing, exits non-zero or prints something unparsable, `context` prints
its other four sections and warns on stderr. A tool that dies because an
optional neighbour is absent is worse than one that says so.

Three shapes rejected:

* **A shared `cairn_common` package.** Versioning a library between two
  products that ship separately is the cost this split exists to avoid,
  and the shared surface is ~120 lines of conventions.
* **Cairn reading the roadmap store directly.** It would re-implement
  roady's loader against a format roady owns, and the two would drift on
  the first schema change.
* **Keeping `context` inside roady.** Context joins four loaders of which
  the roadmap is one; filing it under the roadmap tool would put the
  question "what governs this path" in the tool a Jira project would not
  install.

Files stay where they are. `doc/roadmap/skills/`, `doc/principles/`,
`bin/doc/` and the roadmap store are moved by T024; a rename here would
put a mechanical sweep inside the diff that carries the design.

# Files to Modify

```yaml
bin/roady:
  new entry point, mirroring bin/cairn

bin/roady_lib/:
  new. cli.py registering the roadmap and task groups; roadmap/ and
  task/ moved from cairn_lib unchanged except their imports; its own
  errors.py, exits.py, repository.py, configuration.py

bin/cairn_lib/:
  loses roadmap/ and task/; repository.py shrinks to _git_output and
  tracked_files; cli.py registers four groups

bin/cairn_lib/context/cli.py:
  the two roadmap imports become one subprocess call through the
  configured provider, with the tasks section degrading to a warning

bin/roady_lib/task/cli.py:
  gains `touching`, printing text or --json, reusing touching.py

.cairn/roady.yml:
  new: store, and the git identity roady commits under (T024 uses it)

bin/tests/:
  test_task, test_holders, test_listing, test_ordering, test_overview,
  test_ranking move to roady's suite; test_adr, test_arch, test_guard,
  test_context stay; test_cli and test_cairn are duplicated per entry
  point; test_toolbox walks both parser trees

doc/toolbox.md:
  the roady rows say roady; one new row for `roady task touching`

bin/README.md, bin/doc/*.md:
  which tool ships which group, and the one edge between them
```

# Task Checklist

1. Create `bin/roady_lib/` with its own `cli.py`, `errors.py`, `exits.py`
   and `configuration.py`; move `roadmap/` and `task/` into it and fix
   their imports.
2. Copy `repository.py` to roady; reduce cairn's to the two functions it
   uses.
3. Add `bin/roady` and drop the two groups from `bin/cairn_lib/cli.py`.
4. Add `roady task touching <path> [--json]`.
5. Rewrite `context/cli.py`'s tasks section onto the provider call, with
   the degrade-and-warn path and a test for each failure mode.
6. Split the test suites; make `test_toolbox` walk both trees.
7. Update `doc/toolbox.md`, `bin/README.md` and the reference pages.
8. Run both suites and the output comparison in the gate.

# Boundaries

* **No file moves outside `bin/`.** `doc/roadmap/skills/`,
  `doc/principles/`, the roadmap store and the reference pages move in
  T024. This diff is the code split.
* **No shared package.** If a third module appears that both tools
  import, the split has not happened.
* **No provider abstraction.** One configured command, called as a
  subprocess. No class, no registry, no second provider stubbed.
* **No behaviour change.** Same output, same exit codes, same warnings —
  only the entry point differs. Refactoring a command "while we are in
  there" is out of scope, including anything the friction reports named.
* **Do not fold `guard` into roady** because it mentions tasks. It
  answers the harness, reads only its stdin payload, and belongs to
  cairn.
* **Do not change `cairn.yml`'s format** beyond what T022 defined; the
  provider keys already exist.
* **Do not create the friction group.** F072 owns it and runs after T024.

# Definition of done

Python only; no Flutter, no Gradle.

```sh
python3 -m unittest discover -s bin/tests            # cairn's suite green
python3 -m unittest discover -s bin/roady_tests      # roady's suite green

# no cross imports, either direction
grep -rn "roady_lib" bin/cairn_lib                   # nothing
grep -rn "cairn_lib" bin/roady_lib                   # nothing

bin/cairn --help | grep -cE "adr|arch|context|guard" # 4 groups
bin/cairn --help | grep -cE "roadmap|task"           # 0
bin/roady --help | grep -cE "roadmap|task"           # 2 groups

# the edge, and its degrade path
bin/roady task touching frontend/lib/notes --json | head -3
PATH=/usr/bin:/bin bin/cairn context frontend/lib/notes 2>&1 \
  | grep -c "tasks"                                  # section present or
                                                     # a warning, never a
                                                     # traceback

# output unchanged under the new entry points
bin/roady roadmap status -d > /tmp/after-status.txt
diff /tmp/before-status.txt /tmp/after-status.txt     # empty
bin/cairn adr check && bin/cairn arch check           # as before
```

Judgement, with no command: that each duplicated module holds only what
its own tool uses, rather than being a copy of the original.

# Risks

| Risk | What shows it |
| --- | --- |
| The duplication is a copy, not a reduction | Cairn's `repository.py` still carries worktree and commit helpers nothing in cairn calls |
| Context grows a second code path that silently returns nothing | The degrade test asserts a warning on stderr, not just a missing section |
| A shared module reappears under a new name | `grep -rn "cairn_lib" bin/roady_lib` and its inverse; both must stay empty |
| The subprocess boundary makes context slow | `time bin/cairn context <path>` against the previous number; one call per invocation, not per path |
| Test fixtures cross the boundary | Each suite is run alone in the gate; a suite that needs the other tool's tree fails there |
| The split drifts into refactoring | The output diff is non-empty |
