# Result — Split the tool into cairn and roady

# Commit

```text
refactor(meta): split the tool into cairn and roady

Two tools with different jobs shared one entry point, one library and
one test suite. The work records — what is planned, what is being
worked on, what is done — are roady's now; the project's own records —
decisions, principles, slice registries, traps, and what governs a
path — stay cairn's.

Neither imports the other. The conventions both need are duplicated
rather than shared, each copy holding only what its own tool uses: a
library between two products that ship separately is a third thing to
version.

Where they meet is a command line. cairn asks roady which tasks are
already in a path, and which tasks derive from a record, through
roady task touching and roady task deriving. A provider that is
missing, fails or answers unreadably costs the section it would have
filled and warns on stderr.

Nothing moved outside bin/. Every command prints what it printed
before, under its new entry point.

Closes T023
```

# Summary

`bin/cairn_lib` was 10,600 lines answering two unrelated questions.
`roadmap` and `task` are now `bin/roady_lib`, behind `bin/roady`; `adr`,
`arch`, `context` and `guard` stay behind `bin/cairn`. The two share no
module, no error type and no test suite, and each suite passes with the
other tool's tree deleted.

For a reviewer: `bin/cairn_lib/provider.py` is the whole new idea — the
seam, in one module. `bin/roady_lib/task/cli.py` is the other end of it.
Everything else is a move, an import fix, or a page that had to say
which tool a command belongs to.

# Changes

```yaml
bin/roady, bin/roady_lib/:
  new tool. cli.py registering roadmap and task; its own errors.py
  (RoadyError), exits.py, configuration.py (.cairn/roady.yml: store,
  identity, overview) and globs.py; repository.py copied whole, because
  roady moves tracked files, reads branches and worktrees, stages and
  amends. roadmap/ and task/ moved from cairn_lib unchanged but for
  their imports

bin/roady_lib/roadmap/deriving.py:
  new. deriving_tasks, moved out of cairn's adr/graph.py — the field it
  reads is a task's

bin/roady_lib/task/cli.py:
  gains `touching` and `deriving`, both text and --json, and the
  --roadmap option the three read-only commands share

bin/cairn_lib/provider.py:
  new. The seam: two questions, one subprocess each, JSON in, dataclasses
  out. Every failure is a warning and an empty answer — not installed,
  non-zero exit, unparsable output, output that is not an object

bin/cairn_lib/repository.py:
  down to tracked_files and _git_output. Nothing in cairn asks about a
  branch, a worktree or a commit

bin/cairn_lib/cli.py, bin/cairn:
  four groups, and a docstring that says where the work records went

bin/cairn_lib/context/{answer,cli,rendering}.py:
  the tasks section comes from the provider, keyed by the queried path;
  the renderer reads a Touch rather than a Task inside one

bin/cairn_lib/adr/{cli,graph}.py:
  graph asks the provider for the far end of derives_from; TaskLink is
  the provider's type now

.cairn/cairn.yml, .cairn/roady.yml:
  one file per tool in one directory. output.overview moved to roady
  with the command that writes it; roadmap.store stayed and is what
  cairn passes to the provider

bin/tests/, bin/roady_tests/:
  the roadmap and task suites moved with their code; test_cairn and
  test_toolbox are one per tool; new test_provider (cairn) and
  test_touching, test_deriving, test_configuration, test_roady (roady)

doc/toolbox.md, bin/README.md, bin/doc/*.md:
  which tool ships which group, the seam, and rows for the two new
  commands. Every bin/cairn roadmap|task invocation became bin/roady

.githooks/pre-commit, CLAUDE.md, README.md, doc/roadmap/**:
  the same rename, outside the archive
```

# Tests

```text
python3 -m unittest discover -s bin/tests         331 tests, OK
python3 -m unittest discover -s bin/roady_tests   363 tests, OK
                                                  (638 before, 694 now)
```

Each suite alone, in a copy of the tracked tree with the other tool's
files deleted:

```text
rm -rf bin/roady_lib bin/roady bin/roady_tests → bin/tests        OK
rm -rf bin/cairn_lib bin/cairn bin/tests       → bin/roady_tests  OK
```

No cross imports, either direction:

```text
grep -rn "roady_lib" bin/cairn_lib     nothing
grep -rn "cairn_lib" bin/roady_lib     nothing
grep -rn "cairn_lib" bin/roady_tests   nothing
grep -rn "roady_lib" bin/tests         nothing
```

Ten commands, before the split and after, stdout and stderr:

```text
cairn: adr check · arch check · adr for · adr graph P001 ·
       context frontend/lib/notes · context <two paths>
roady: roadmap status -d · roadmap next · task check · task path F072
                                                   all ten identical
```

The seam, by hand:

```text
bin/roady task touching frontend/lib/notes --json    the document
bin/roady task deriving P001                         5 tasks
bin/cairn context frontend/lib/notes                 tasks section, as before
provider unreachable (argv[0] elsewhere, PATH stripped):
  stderr: warning: roady was not found; the tasks it answers for are
          missing from this answer
  stdout: the other four sections
time bin/cairn context frontend/lib/notes   0.68s (0.71s before)
```

The parser trees:

```text
bin/cairn --help    names no roadmap and no task group
bin/roady --help    names both, and touching and deriving under task
```

# Documentation

```yaml
updated:
  doc/toolbox.md:     two tools named at the top; every roadmap and task
                      row is bin/roady; new rows for task touching and
                      task deriving; the backstop is two suites now
  bin/README.md:      "cairn and roady", the group table by tool, a "The
                      seam" section, the configuration section covering
                      both files, the command tree by tool, the
                      structure with both packages, and why four things
                      appear twice
  bin/doc/task.md:    task touching and task deriving, with the JSON
                      each prints and who reads it
  bin/doc/context.md: the tasks section is a roady call, and what an
                      absent provider costs
  bin/doc/adr.md:     the same for the tasks at the end of derives_from
  bin/doc/roadmap.md: roady, not cairn
  .githooks/pre-commit, CLAUDE.md, README.md,
  doc/roadmap/{instructions,ROADMAP,00-RULES}.md, skills/*.md:
                      bin/cairn task|roadmap -> bin/roady
left alone:
  36 archived task files naming bin/cairn task:
                      a finished task records what was true when it was
                      written, which is why path_references does not
                      scan the archive either
  no ADR:             the two-tool split is the design note of
                      2026-08-18 and this task's plan. Nothing was
                      settled with the maintainer during execution
```

# Follow-up

```yaml
T024's plan names bin/{cairn,cairn_lib,tests} in its target tree:
  roady_lib, roady and roady_tests exist now and belong in the same
  extraction. Correcting another task's plan is not this task's to do;
  T024 reads the tree it finds

F072's plan puts the friction group in bin/cairn_lib/friction/:
  still cairn's, and still correct — the reports come from any skill,
  not only from task execution. Named here because the path moved
  under it for the roadmap half and did not for this one

an absent provider prints "no task names this path":
  true of what cairn knows and misleading about what happened. The
  warning on stderr is the plan's chosen signal and the section stays
  as the plan drew it; a `tasks_answered` flag through Answer and the
  payload would say it on stdout

roady.identity is read and applied by nothing:
  T024 gives the store a repository of its own, and that is where roady
  starts committing as itself
```

# Friction

```yaml
the plan measured one coupling and there were three:
  adr graph reads the roadmap, and roadmap/touching.py reads adr's glob
  matcher. Both were invisible to a grep for "context", which is what
  the plan's analysis grepped for. Measuring the seam by asking one
  module what it imports finds the edges that module has, not the ones
  the package has

a rename across a repository stops at the archive:
  36 files that must not change, 19 that must, and nothing marks the
  boundary except knowing the rule. The scan that enforces it
  (path_references) already knows where the archive is; a rename tool
  that reused that knowledge would not need a person to remember it

the gate counted lines and meant groups:
  `--help | grep -cE "adr|arch"` was written as if help printed one
  line per group. It passed for the wrong reason before the split and
  fails for the wrong reason after it. A gate line that reads the
  parser tree is a test, not a shell count
```
