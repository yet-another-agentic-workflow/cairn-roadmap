# Result — Give cairn its paths as configuration

# Commit

```text
refactor(meta): read the records of the repository cairn is run in

REPOSITORY_ROOT meant "the repository this file is installed in", so the
tool could only ever read the checkout it shipped inside. It now finds
the worked repository by walking up from the working directory for
.cairn/cairn.yml, the way git finds .git, and takes every record
location from that file: the decision corpus and its areas vocabulary,
the principles, the two architecture schemas, the roadmap store and
where the overview is written.

The roadmap is declared as an integration point — roadmap.provider,
accepting roady and nothing else — rather than as a provider
abstraction. There is one implementation, and a second one is what would
say what the interface should be.

Nothing moved. The four commands print byte-identical output.

Closes T022
```

# Summary

The tool stops answering "which repository?" from its own location on
disk. `bin/cairn_lib/configuration.py` answers it from the working
directory instead, and hands every command one frozen `Configuration` of
absolute paths. This is the precondition for T023 and T024: while the
tool computed the repository from `__file__`, it could not be moved out
of the one it reads.

A reviewer deciding where to look: `configuration.py` is the whole new
idea, `cli.py` is where it enters, and every other change is the
substitution that follows.

# Changes

```yaml
bin/cairn_lib/configuration.py:
  new. discover_root walks up for .cairn/cairn.yml and names what it
  looked for when there is none; load reads the file, refuses an
  unknown section, an unknown key and an unknown provider by name, and
  falls back to today's layout key by key; Configuration is a frozen
  dataclass of absolute paths with `relative` and `adr_schema` derived

bin/cairn_lib/cli.py:
  builds the configuration once, before the command runs, and only for
  a command that reads records

bin/cairn_lib/repository.py:
  REPOSITORY_ROOT is gone. tracked_files takes the root it is asked
  about; the module is now only "what does git say", never "where"

bin/cairn_lib/adr/loading.py:
  load_corpus and load_vocabulary take a Configuration. The record
  directories come from it rather than from the schema's repository:
  block, so there is one source for where a corpus starts

bin/cairn_lib/arch/loading.py:
  load_architecture, load_vocabulary and load_trap_format take a
  Configuration; the two schema constants stay as the names a finding
  uses, not as locations

bin/cairn_lib/roadmap/loading.py:
  DEFAULT_ROADMAP_ROOT is gone; load_roadmap already took the store

bin/cairn_lib/roadmap/cli.py:
  --roadmap defaults to None and falls back to the configured store;
  the overview lands beside whichever store was read

bin/cairn_lib/task/cli.py:
  TASKS_PREFIX becomes tasks_prefix(configuration); the report
  functions take the configuration they name paths against

bin/cairn_lib/task/paths.py, task/new.py:
  repository_relative takes the root; task_directory and create take
  the repository a path or a refusal is named against

bin/cairn_lib/{adr,arch,context}/cli.py:
  every handler reads arguments.configuration

bin/cairn_lib/guard/cli.py:
  reads_records=False, and discovers the root inside its own silence

.cairn/cairn.yml:
  new, complete, every key at today's value so the file documents the
  format by showing it

bin/tests/test_configuration.py:
  new: discovery from a root, from a directory below it, from a file,
  the nearest repository winning, and the refusal outside one; the
  defaults; relative, absolute and ~ paths; five refusals by name

bin/tests/test_{adr,arch,cairn,guard,task,toolbox}.py:
  fixtures build Configuration.defaults(temporary root), and the
  backstops that read this repository find it by discovery

bin/README.md, bin/doc/guard.md, doc/adr/schema.yml:
  the file, where it is looked for, what an absent and an unknown key
  mean, and how the guard behaves outside a repository
```

# Tests

```text
python3 -m unittest discover -s bin/tests      638 tests, OK
                                               (616 before, 22 new)
```

The done gate, run from a clean tree before and after:

```text
diff before-adr.txt       after-adr.txt         identical
diff before-arch.txt      after-arch.txt        identical
diff before-status.txt    after-status.txt      identical
diff before-taskcheck.txt after-taskcheck.txt   identical
```

By hand:

```text
cd frontend && ../bin/cairn roadmap status     works from a subdirectory
cd /tmp && <checkout>/bin/cairn adr check      refuses, names
                                               .cairn/cairn.yml, exit 1
guard bash, payload with cwd=bin/              refuses as before
guard bash, run from outside a repository      silent, exit 0
grep -rn "parents\[2\]" bin/cairn_lib          nothing
grep -rn "parents\[2\]" bin/tests              nothing
git status --short | grep "^R"                 no renames
```

The gate's `keepclone-agent1` path was rewritten to this checkout: that
worktree no longer exists.

# Documentation

```yaml
updated:
  bin/README.md:      a "The configuration" section — discovery, the
                      whole file with every default, the resolution
                      rule, why an unknown key is refused, and why
                      roadmap.provider is a seam rather than a plugin;
                      the structure tree gains configuration.py
  bin/doc/guard.md:   the guard finds the root by walking up, and stays
                      silent outside a repository
  doc/adr/schema.yml: a comment saying the tool reads the record
                      directories from .cairn/cairn.yml, and that this
                      block records the same layout for a reader
left alone:
  doc/toolbox.md:     no command's invocation changed, and the toolbox
                      is a map of questions to commands
  the six bin/doc pages: what each group refuses to take a --roadmap
                      for is unchanged; "this repository" now means the
                      worked one, which is the point of the task
  no ADR:             the decision this implements is the design note
                      of 2026-08-18 and this task's own plan. Nothing
                      was settled with the maintainer during execution
                      that those two do not already carry
```

# Follow-up

```yaml
the schema's repository: block is no longer read:
  it records the layout and cairn.yml declares it. They can drift and
  nothing notices. A check that compares them is cheap, and it belongs
  to whichever tool ends up owning the ADR format after T024

roady.yml does not exist yet:
  T023 gives the roadmap half its own configuration file. Until then
  roadmap.store is cairn's key, read by commands that will move

the overview default is derived, not declared:
  <store>/gen/tasks.csv. If a project ever wants the overview outside
  its roadmap store, it writes the key. Nothing needs that today
```

# Friction

```yaml
the plan's file format was written from the key names, not from the code:
  two of nine keys said something the code did not do — the overview
  path and the principles directory. Both were caught by the
  byte-identical gate, which is the check that earned its place here

the test suite has a working directory:
  running it from bin/ fails a guard test that builds its fixture from
  Path.cwd(). Pre-existing, and newly worth naming: discovery makes the
  working directory matter to the tool as well as to the suite

observed while preparing this task, and still unfiled:
  `bin/cairn task organize` fails with "fatal: source directory is
  empty" when the task directory is untracked — git mv has nothing to
  move. Third instance of "a tool cannot see a file until git can"
  (F059, F068)

  28 of 33 relative links in task descriptions are broken. A link is
  written at working-set depth and the task then changes tier, which
  changes its depth. Nothing rewrites it
```
