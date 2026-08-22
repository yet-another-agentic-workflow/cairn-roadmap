# Plan — F073

# Analysis

## What discovery does today

Both tools walk up from the working directory for their own file, and
the two implementations are deliberately separate copies:

```yaml
roady/bin/roady_lib/configuration.py:115  discover_root -> first dir with
                                          .cairn/roady.yml, else raise
bin/cairn_lib/configuration.py:191        the same, for .cairn/cairn.yml
```

`Configuration` (frozen) carries `root`, `store`, `overview`,
`identity`; `cli.py:38` builds it once per process from `Path.cwd()`
and hands it to the command as an argument. The store has no `.cairn/`,
so the walk reaches `/` and raises.

## What `root` is actually used for

Read before deciding whether the store may stand in for a checkout.
Every call site was checked:

```yaml
needs a real working tree:
  task check    tracked_files(root), path_references(root, ...),
                install_hook(root)          task/cli.py:313-327
  task accept   branch_state(root), landing.read(root, ...),
                repository_name(root)       task/cli.py:402-449
formats a path only:
  task new      create(store, allocation, root) — root names a refusal
                                                  new.py:162
  task path     task_directory(id, store, root)  paths.py:49
  organize, place, ready, review, touching, deriving, all of roadmap/*
                Configuration.relative / repository_relative
never consulted:
  store_sweep   repository_root(store) — ids are the store's git's
                                                  task/cli.py:151
```

`repository_relative` returns an absolute path when the target is
outside `root`, so every command that prints a task path prints the
same string whichever checkout `root` names — the store is outside all
of them. That is what makes one pointer enough for a project with
several worktrees, and it is also why `store: .` in the store would be
wrong: `root` would become the store, `check` would scan the board and
`accept` would read the board's branch, both silently.

## Where the configuration is read

`load(root)` reads `<root>/.cairn/roady.yml`; `Configuration.of` fills
absent keys from `DEFAULTS` and refuses an unknown key by name
(`_refuse_unknown`, configuration.py:161). `overview` defaults to
`<store>/gen/tasks.csv` (`OVERVIEW_UNDER_STORE`). Existing test
fixtures write `store: ...` and nothing else (test_task.py:315, 334,
1259, 1415, 1573, 2151), so they already have the new repository-marker
shape and keep passing untouched.

`cli.py:51 _configuration` falls back to `--roadmap` when discovery
raises `ConfigurationError`. That is how cairn reaches roady in a
project with no `roady.yml`. It must not swallow a *broken pointer*,
which is a different failure and has to reach the user.

## cairn's side

`bin/cairn_lib/cli.py:58` and `guard/cli.py:74` are the only callers of
discovery. Path arguments are repo-relative **strings** matched against
globs and `tracked_files` (`arch/model.py:88,199,326`,
`provider.py:86`) — never resolved against the working directory — so
cairn answers identically from anywhere once discovery lands. cairn's
own configuration does not move: `records`, `architecture`, `roadmap`
and `friction` are the project's, not the board's.

# Implementation Strategy

Discovery stops looking for one file and looks for a **repository
marker**, of which there are two:

```yaml
.cairn/roady.yml with a `store:` key   this directory is the repository
.cairn/repository.local.yml            the repository is the path it names
```

The walk takes whichever it meets first. A `roady.yml` with no `store:`
key is a store's configuration and does not stop the walk — which is
what makes a store nested inside its repository keep working with no
pointer: the walk passes it and reaches the repository's own marker one
or more levels up.

Once the repository is known, `store:` resolves the store and the
store's `.cairn/roady.yml` supplies `identity` and `overview`. That file
is optional; absent, the defaults apply, which keeps `--roadmap
<store>` working for a store that declares nothing.

`Configuration` gains one field, `linked: bool` — true when the
repository was reached through a pointer rather than from the working
directory. `task accept` reads it to print the checkout and branch it is
about to act on. Nothing else branches on it.

Two shapes rejected on the way, both recorded in the description: the
store pointing at itself (`root` becomes the board; `check` and
`accept` answer wrongly rather than failing), and keeping the
configuration in the project with only a back-pointer added (same
result, one more file to write, repair and ignore).

The pointer file is neither tool's configuration — it names a fact about
the directory — so both read it and neither owns it. roady writes it;
cairn reads it and writes none. No import crosses between the tools;
each gets its own small module, as `configuration.py` already is twice.

# Files to Modify

## roady

```yaml
roady/bin/roady_lib/link.py                  new. The pointer file: its
    name, its one key, reading it, writing it, and ensuring the store
    ignores it. Takes every path as an argument; nothing here prints
roady/bin/roady_lib/configuration.py         the two marker shapes, the
    walk, `linked`, `NoConfiguration` for "nothing found at all", and a
    docstring saying where the configuration lives and why
roady/bin/roady_lib/cli.py                   `_configuration` catches
    `NoConfiguration` only, so a broken pointer reaches the user
roady/bin/roady_lib/roadmap/cli.py           `roadmap store --link`
roady/bin/roady_lib/task/cli.py              `_run_accept` names the
    checkout and branch when `configuration.linked`
roady/bin/tests/project/.cairn/roady.yml     down to `store: doc/roadmap`
roady/bin/tests/project/doc/roadmap/.cairn/roady.yml   new: identity,
    overview — the fixture store's own configuration
roady/bin/tests/test_configuration.py        the shapes and the walk
roady/bin/tests/test_link.py                 new: --link, refusal in a
    nested store, the ignore line, rewriting a stale pointer
roady/bin/tests/test_task.py                 accept's new line; a task
    command answering identically from the store
roady/README.md                              the configuration section
roady/doc/reference/roadmap.md               `roadmap store`, and --link
roady/doc/toolbox.md                         the `roadmap store` row
roady/CLAUDE.md                              "the store is in this
    repository" and where the configuration lives
```

## cairn

```yaml
bin/cairn_lib/link.py                        new. Reads the pointer.
    Says in its docstring that cairn never writes one, and why
bin/cairn_lib/configuration.py               `discover_root` honours the
    pointer and cross-checks `roadmap.store` against the directory the
    pointer was found in
bin/tests/test_configuration.py              discovery through a
    pointer, a stale one, a wrong one
README.md                                    the discovery paragraph
```

## Configuration this repository and its store carry

```yaml
.cairn/roady.yml                             down to `store: ../roadmap`
<store>/.cairn/roady.yml                     new, tracked: identity,
                                             overview
<store>/.gitignore                           `*.local.yml`
<store>/ROADMAP.md                           `.cairn/` in the structure
```

The store is a second repository: one commit there, one here
(`CLAUDE.md`, Roadmap). The store's commit names F073 in its body
without a keyword; this repository's carries `Closes F073`.

# Task Checklist

1. `roady_lib/link.py`: `POINTER_FILE`, `read(store) -> Path | None`,
   `write(store, repository)`, `ensure_ignored(store)`. Every path an
   argument; raises `ConfigurationError` for a malformed file.
2. `roady_lib/configuration.py`: `NoConfiguration(ConfigurationError)`;
   the walk over the two markers; `linked`; the store's configuration
   read from `<store>/.cairn/roady.yml` when present; the cross-check
   that a pointer's repository names this store, with the repair line in
   the message. Split the key schema so a marker file declaring
   `identity` is refused by key.
3. `roady_lib/cli.py`: narrow the `--roadmap` fallback to
   `NoConfiguration`.
4. Tests for 1-3 first at the entry point (`test_configuration.py`,
   `test_link.py`), including a store nested in its repository, which
   must resolve with no pointer at all.
5. `roadmap store --link`: writes the pointer for the repository the
   command was run in, ensures the ignore, prints both lines; refuses
   when the store is inside the repository, naming the marker that
   already answers. Idempotent — re-running says so.
6. `task accept`: one line naming checkout and branch when `linked`.
   `accept.refusals` and `landing` are untouched.
7. Move the fixture store's configuration; run roady's suite.
8. `bin/cairn_lib/link.py` and cairn's `discover_root`; cairn's tests;
   run cairn's suite.
9. This repository's `.cairn/roady.yml`, then the store's
   `.cairn/roady.yml`, `.gitignore` and `ROADMAP.md`; run
   `roady roadmap store --link` and check the gate below.
10. Documentation: roady's README, reference, toolbox and CLAUDE;
    cairn's README. Behaviour and doc in the same pass.

# Boundaries

- **`Configuration.relative` and `repository_relative` keep their rule.**
  A path outside `root` stays absolute. `task path` from a checkout must
  print exactly what it prints today; the gate diffs the two.
- **`accept.refusals`, `accept.plan`, `landing.*` are not touched.** The
  only change to accepting is one printed line, gated on `linked`.
- **`accept` does not learn to find a worktree from a task's branch.**
  The pointer names a repository. With several worktrees, accepting from
  the store acts on the one it names and refuses loudly when the work is
  elsewhere (`commits_ahead == 0`). Making it resolve the worktree is a
  separate task; do not start it here.
- **No `--repo`, `--project-root` or environment variable.** A flag on
  every invocation is what the four reports are made of.
- **Neither tool writes the other's files, and no import crosses.**
  roady writes the pointer; cairn reads it. `roady_lib` must not learn
  the string `cairn.yml`, and `cairn_lib` must not learn `roady.yml`.
- **No migration or compatibility code.** The two shapes are the format,
  as if it had always been so: no warning path, no "this key moved"
  fallback, no reading `identity` from a marker file. A file mixing the
  shapes is refused by the ordinary unknown-key rule.
- **The JSON of `task touching` and `task deriving` does not change.**
  `roady/CLAUDE.md` pins both as a contract cairn degrades on silently.
- **`--roadmap` keeps working for a repository with no `roady.yml`.**
  That is cairn's route into roady. Narrowing the fallback must not
  close it.
- **No `repository.local.yml` is ever tracked**, in this repository, in
  the store, or in either fixture project. Tests build one in a
  temporary directory.
- **`roady/bin/tests/project/` and `bin/tests/project/` change only
  where the configuration moves.** They are read as complete
  repositories by many tests.

# Definition of done

```sh
python3 -m unittest discover -s bin/tests              # cairn's suite, green
(cd roady && python3 -m unittest discover -s bin/tests)  # roady's suite
bin/cairn adr check                                    # cairn's own records
```

The behaviour, from the repository root. Every line exits zero:

```sh
C=$PWD/bin/cairn; R=$PWD/roady/bin/roady; S=$("$R" roadmap store)

# the same question, the same answer, from both directories
diff <("$R" task path F073) <(cd "$S" && "$R" task path F073)

# the duplicate search that started this, run as it is written
(cd "$S" && "$R" roadmap overview && grep -qi "from inside the store" gen/tasks.csv)

# cairn answers from the store too. `adr for` rather than `context`,
# which exits 1 in this repository: it declares no slice registries
(cd "$S" && "$C" adr for CLAUDE.md >/dev/null)

# the configuration has one home each, and the pointer never ships
! grep -q "^identity:" .cairn/roady.yml
grep -q "^identity:" "$S/.cairn/roady.yml"
git -C "$S" check-ignore -q .cairn/repository.local.yml

# a pointer naming nowhere fails, and the message says what to run
P="$S/.cairn/repository.local.yml"
cp "$P" "$S/.cairn/saved.local.yml"
printf 'repository: /nowhere/at/all\n' > "$P"
(cd "$S" && "$R" task path F073 2>&1 | grep -q "roadmap store --link")
mv "$S/.cairn/saved.local.yml" "$P"
```

# Risks

```yaml
discovery is load-bearing everywhere:
  a wrong walk breaks every command in both tools at once.
  shown by: both suites, which drive real entry points against fixture
  repositories, plus the nested-store case added in step 4

the store's commit is forgotten:
  identity silently falls back to the default and commits land under a
  name the maintainer did not choose.
  shown by: `grep -q "^identity:" "$S/.cairn/roady.yml"`

the --roadmap fallback swallows a broken pointer:
  cairn's call would keep working while handing back a guessed root.
  shown by: a test that a stale pointer plus --roadmap still fails, and
  the `/nowhere/at/all` line in the gate

a pointer gets committed:
  a machine path reaches gitlab, and another clone reads it as truth.
  shown by: `git -C "$S" check-ignore -q`

several worktrees, one pointer:
  accepting from the store acts on the checkout the pointer names. It
  refuses loudly rather than landing the wrong branch, but the refusal
  will read as puzzling until the printed checkout line is seen.
  shown by: step 6's line, and the boundary that keeps this out of scope
```
