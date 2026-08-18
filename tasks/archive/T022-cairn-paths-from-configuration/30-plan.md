# Plan — Give cairn its paths as configuration

# Analysis

One assumption is load-bearing and everything else follows from it:

```python
# bin/cairn_lib/repository.py:36
REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
```

It means *the repository this file is installed in*. Imported by
`arch/cli.py`, `arch/loading.py`, `adr/cli.py`, `adr/loading.py`,
`roadmap/loading.py`, `task/cli.py`, `task/paths.py`, `guard/cli.py`,
`context/cli.py`, and by `test_adr`, `test_arch`, `test_task`,
`test_guard`, `test_toolbox`.

The record locations built on it:

```python
roadmap/loading.py:26  DEFAULT_ROADMAP_ROOT = REPOSITORY_ROOT/"doc"/"roadmap"
roadmap/cli.py:38      DEFAULT_OVERVIEW_FILE = Path("gen")/"tasks.csv"
adr/loading.py:43      SCHEMA_FILE  = Path("doc")/"adr"/"schema.yml"
adr/loading.py:44      AREAS_FILE   = Path("doc")/"areas.yml"
arch/loading.py:49     SCHEMA_FILE  = doc/architecture/slices/schema.yml
arch/loading.py:54     TRAP_SCHEMA_FILE = doc/architecture/traps/schema.yml
```

Two things are already data and must stay that way. The slice registries
name their own directories inside `doc/architecture/slices/schema.yml`'s
`registries:` block, and the ADR and principle file patterns are globs in
`adr/loading.py`. Neither becomes a configuration key: `cairn.yml` says
where a corpus *starts*, not what it contains.

The loaders are already shaped for this. Every one takes
`root: Path = REPOSITORY_ROOT`, which is why the test suites can build
fixtures in temporary directories. So the change is to stop defaulting
that argument from the module's own location and start passing a resolved
configuration — not to restructure the loaders.

`arch/cli.py`'s docstring argues that no command takes a registry
directory because "the registries are this repository's own". That
reasoning survives; what changes is that *this repository* stops meaning
the tool's and starts meaning the worked one.

# Implementation Strategy

One new module, one new file format, and a mechanical substitution.

```yaml
discovery:  walk up from the working directory for .cairn/cairn.yml, the
            way git finds .git. Not an environment variable and not a
            flag: a flag on every command is the thing a config file
            exists to avoid, and an environment variable is invisible
            state that differs between two terminals on one machine
loading:    one frozen Configuration built once per process, holding
            absolute resolved paths, handed to the loaders
defaults:   an absent key falls back to today's value, so this repository
            works with an almost empty cairn.yml and the diff stays a
            substitution rather than a migration
unknown:    a key the schema does not declare is an error naming the key
```

The file, in full, with every key at its default:

```yaml
# .cairn/cairn.yml
records:
  adr:        doc/adr
  areas:      doc/areas.yml
  principles: doc/principles
architecture:
  slices: doc/architecture/slices/schema.yml
  traps:  doc/architecture/traps/schema.yml
roadmap:
  provider: roady
  store:    doc/roadmap
output:
  overview: gen/tasks.csv
```

Relative paths resolve against the repository root; `~` expands. Absolute
paths are allowed, which is what the friction store will need in F072.

Three shapes rejected:

* **A flag per command** (`--roadmap` everywhere). It already exists on
  `roadmap` and is already an inconsistency — `arch` and `adr` refuse to
  take one, with a documented reason. Extending the flag would spread the
  inconsistency instead of removing it.
* **An environment variable**. Invisible, differs per terminal, and this
  repository already runs four working trees where "which one am I in" is
  answered by the filesystem.
* **A provider abstraction now.** `roadmap.provider` is a declared value
  with one accepted setting. The code reads it, refuses anything else,
  and contains no dispatch table. What that key buys today is that the
  integration point is *named* where a reader will look for it.

# Files to Modify

```yaml
bin/cairn_lib/configuration.py:
  new. discover_root(start) walking up for .cairn/cairn.yml;
  load_configuration(root) -> Configuration, a frozen dataclass of
  absolute paths; validation of unknown keys and of provider values

bin/cairn_lib/repository.py:
  REPOSITORY_ROOT stops being the module's own location. It becomes the
  discovered root, or is removed in favour of an explicit parameter
  wherever the call site already has one

bin/cairn_lib/{adr,arch,roadmap,task,guard,context}/loading.py, cli.py:
  take the configuration's paths instead of module constants. The
  constants stay as the defaults the configuration falls back to, in one
  place rather than six

bin/cairn_lib/cli.py:
  discovers the root once and builds the configuration once, before any
  group runs; a group that needs no records must still not pay for one

.cairn/cairn.yml:
  new, this repository's own, every key at today's value so the file
  documents the format by being complete

bin/tests/test_configuration.py:
  new: discovery from a subdirectory, discovery failing outside a
  repository, defaults, an unknown key, an unknown provider, ~ expansion

bin/tests/test_{adr,arch,task,guard,toolbox}.py:
  fixtures build a configuration instead of importing REPOSITORY_ROOT

bin/doc/README.md, bin/README.md, doc/toolbox.md:
  the file, where it is looked for, and what happens when it is missing
```

# Task Checklist

1. Write `configuration.py`: discovery, the dataclass, validation.
   Discovery stops at the filesystem root and reports what it looked for.
2. Write `.cairn/cairn.yml` for this repository with every key present at
   its current value.
3. Thread the configuration through `cli.py` into each group. One group
   at a time, running the suite between groups.
4. Remove `REPOSITORY_ROOT`'s meaning as an install location; keep the
   name only if it still denotes the worked repository.
5. Move the test fixtures onto configurations.
6. Record the format: one section in `bin/README.md`, one row in
   `doc/toolbox.md` if a command's invocation changes (it should not).
7. Capture the before/after output comparison in the done gate below.

# Boundaries

* **Nothing moves.** No directory is renamed, no file changes location,
  no skill and no document is relocated. T023 and T024 own every move;
  a rename in this diff makes the behaviour change unreviewable.
* **No provider dispatch.** `roadmap.provider` accepts `roady` and
  refuses everything else. No adapter module, no plugin registry, no
  second implementation stubbed "for later".
* **Do not touch the slice registry format** or the ADR file globs.
  `cairn.yml` says where a corpus starts; what a corpus contains is
  already data and stays where it is.
* **Do not change any command's output**, including warning text and
  column order. The gate below is a byte comparison and it is the point.
* **Do not add a `--config` flag.** Discovery from the working directory
  is the interface; a flag reintroduces the per-command path this task
  removes.
* **Do not create `.cairn/friction/` or `.cairn/roady.yml`.** F072 owns
  the friction store and T023 owns roady's configuration.
* **Do not change the pre-commit hook's behaviour.** It may learn the new
  discovery, but what it refuses and what it allows stays identical.

# Definition of done

Python only. No Flutter and no Gradle gate applies; do not run them.

```sh
# capture before, on a clean tree, then compare after
for c in "adr check" "arch check" "roadmap status -d" "task check"; do
  bin/cairn $c > /tmp/before-$(echo $c | tr ' /' '--').txt 2>&1
done
# ... after the change, the same loop into /tmp/after-*, then:
diff -r /tmp/before-adr-check.txt /tmp/after-adr-check.txt   # empty
diff -r /tmp/before-arch-check.txt /tmp/after-arch-check.txt # empty
diff -r /tmp/before-roadmap-status--d.txt \
        /tmp/after-roadmap-status--d.txt                     # empty
diff -r /tmp/before-task-check.txt /tmp/after-task-check.txt # empty

python3 -m unittest discover -s bin/tests          # all green

cd frontend && ../bin/cairn roadmap status | head -1
                                    # works from a subdirectory
cd /tmp && {keepclone}/agent1/bin/cairn adr check; echo $?
                                    # refuses, names .cairn/cairn.yml, exit 1

grep -rn "parents\[2\]" bin/cairn_lib               # nothing outside
                                                    # configuration.py
grep -c "" .cairn/cairn.yml                         # the file exists
git status --short | grep -c "^R"                   # 0 renames
```

Two checks are judgement: that no group loads a configuration it does not
need, and that `cairn.yml`'s keys read as locations rather than as
settings.

# Risks

| Risk | What shows it |
| --- | --- |
| Discovery changes behaviour inside a worktree or a subdirectory | The `cd frontend` line of the gate, and a test that discovers from a nested path |
| A test fixture keeps importing the install location and passes for the wrong reason | `grep -rn "parents\[2\]" bin/tests` finds anything |
| A silently ignored key makes a misconfiguration look like a default | The unknown-key test; the failure names the key and the file |
| `provider:` grows a dispatch table during execution | Any module importing something named after a provider other than roady |
| The configuration is threaded as a global instead of a parameter | A loader that reads a module-level configuration rather than taking one; the temp-directory fixtures stop being possible |
| Output drifts by a warning or a column | The four `diff` lines of the gate |
