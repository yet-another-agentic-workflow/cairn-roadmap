# Result — F073

# Commit

Two repositories, two commits. The worked repository carries the footer;
the store names the id in its body without a keyword, so a footer scan
finds exactly one.

**This repository:**

```text
feat(roadmap): let the tools run from inside the store

The store is where every file the task skills write lives, and
`roady task path` printed the one directory every other command
then refused: neither tool could walk up to a repository from
there. Four friction reports, four activities, and one of them
silently wrong — the duplicate search grepped a relative
gen/tasks.csv that resolved against the checkout, found nothing
and exited zero.

Discovery now stops at either of two markers. A .cairn/roady.yml
naming a store marks a repository; one naming none is a store's
own configuration and does not stop the walk, so a store nested
in its repository keeps working untouched. Beside it, a
machine-local pointer names the checkout a sibling store belongs
to, written once per clone by `roadmap store --link` and never
committed. A pointer that no longer resolves fails naming the
file, what it holds, what was missing and the command that
repairs it — only "nothing found at all" still falls back to
--roadmap.

identity and overview move to the store's own file, because they
are about the board rather than about the project. One filename,
two shapes, nothing declared twice, and a file mixing them
refused by key.

Closes F073
```

**The store:**

```text
chore(roadmap): give the store its own configuration

identity and overview are about this board rather than about any
checkout, so they live here now; the project keeps the one line
naming this directory. .gitignore covers the machine-local
pointer `roady roadmap store --link` writes, and ROADMAP.md says
what both files are.

Part of F073.
```

# Summary

A command run with the working directory inside the store now resolves
the same repository, and prints the same answer, as the same command run
from the checkout — for both tools.

Two things had to change together:

```yaml
discovery:      one marker became two. A repository is a directory whose
                .cairn/roady.yml names a `store`; a store is one whose
                file names none. A sibling store carries a machine-local
                pointer at its checkout, and the walk takes that too
configuration:  identity and overview moved into the store's own
                .cairn/roady.yml, because they are facts about the board
```

The pointer is neither tool's configuration: it states a fact about a
directory. roady writes and repairs it; cairn reads it and writes none.
No import crosses between the tools — each has its own `link.py`, as
each already has its own `configuration.py` and `documents.py`.

Where a reviewer should look first: `roady_lib/configuration.py`, which
is load-bearing for every command in the tool, and the `_verified`
cross-check that keeps a stale pointer from answering for the wrong
project.

# Changes

## roady

```yaml
bin/roady_lib/link.py:          new. The pointer file — its name, its one
    key, reading it, writing it, and making sure the store ignores it.
    Every path an argument; nothing prints. Owns CONFIGURATION_DIRECTORY,
    because configuration.py is built on this module
bin/roady_lib/configuration.py: the two marker shapes and the walk
    (`discover` -> `Repository`, carrying `linked`); the store's own file
    read by `store_configuration`; `NoConfiguration` for "nothing found
    at all"; the key schema split in two, so a marker file declaring
    `identity` is refused by name
bin/roady_lib/errors.py:        `ConfigurationError` moved here from
    configuration.py, so link.py can raise it without an import cycle.
    configuration.py still exports it; no call site moved
bin/roady_lib/cli.py:           the --roadmap fallback catches
    NoConfiguration only, and reads the store's own configuration
bin/roady_lib/roadmap/cli.py:   `roadmap store --link`
bin/roady_lib/task/cli.py:      `report_checkout`, one line naming the
    checkout and its branch when accept was run from the store
```

## cairn

```yaml
bin/cairn_lib/link.py:          new, and the reading half only. Says in
    its docstring that cairn never writes one, and why
bin/cairn_lib/configuration.py: `discover_root` honours the pointer and
    cross-checks it against `roadmap.store`
bin/cairn_lib/errors.py:        `ConfigurationError`, for the same reason
```

## Configuration and fixtures

```yaml
.cairn/roady.yml:                            down to `store: ../roadmap`
<store>/.cairn/roady.yml:                    new, tracked: identity,
                                             overview
<store>/.cairn/repository.local.yml:         written by --link, ignored
<store>/.gitignore:                          `*.local.yml`
<store>/ROADMAP.md:                          `.cairn/` in the structure,
                                             and what each file is
bin/tests/project/.cairn/roady.yml:          down to `store: doc/roadmap`
bin/tests/project/doc/roadmap/.cairn/roady.yml:  new. A store nested in
    its own repository, which is the case that needs no pointer
```

# Tests

Both suites green, run from the repository root:

```text
python3 -m unittest discover -s bin/tests              420 tests, OK
(cd roady && python3 -m unittest discover -s bin/tests) 474 tests, OK
bin/cairn adr check                                    no findings
```

Baseline before the first edit was 413 and 430, both OK, and `adr check`
clean — so nothing here was failing before the branch, and 51 tests are
new.

New coverage:

```yaml
roady/bin/tests/test_link.py:           new, 24 tests. The file's shape
    and every refusal; --link at the entry point — what it writes, the
    ignore line, idempotency, repairing a stale pointer, refusing a
    nested store and a store the repository does not name; and the two
    fallback cases, including a stale pointer that --roadmap must not
    cover up
roady/bin/tests/test_configuration.py:  rewritten for two markers. The
    nested store that needs no pointer, a pointer to nowhere, a pointer
    to a repository whose store is elsewhere, the shapes refused by key,
    and that a broken pointer is not the failure that falls back
roady/bin/tests/test_task.py:           `task path` answering identically
    from the checkout and the store; `report_checkout`; a real
    `task accept` driven from inside a sibling store, its refusal path,
    and the checkout line's absence when run from the checkout
bin/tests/test_configuration.py:        discovery through a pointer, a
    stale one, a wrong one, a nested store, and that a repository's own
    file beats a pointer in the same directory
```

Every behavioural line of the plan's gate exits zero, run from the
repository root — the `task path` diff, the duplicate search that
started this, cairn from the store, the two configuration homes, the
ignore rule, and the `/nowhere/at/all` pointer naming its repair.

Checked by hand beyond the gate: `roadmap status`, `roadmap next --json`,
`roadmap store`, `task path`, `task touching --json`, `task deriving
--json`, `cairn adr for`, `cairn adr check` and `cairn context` all
produce byte-identical output from the checkout and from the store, and
`task check` reports no findings from either.

# Documentation

```yaml
roady/README.md:               the configuration section rewritten for
    two shapes, plus a new "Running from inside the store" section
roady/doc/reference/roadmap.md: `roadmap store --link` — what it writes,
    per clone, the two refusals, and why a stale pointer is not guessed
    around
roady/doc/reference/task.md:   accept's checkout line, and the worktree
    case that makes it worth printing
roady/doc/toolbox.md:          the `roadmap store` row names --link
roady/CLAUDE.md:               the working directory may be the store,
    and the configuration is in one of two files
README.md:                     cairn's discovery paragraph, and link.py
    in the structure block
<store>/ROADMAP.md:            `.cairn/` and what each file in it is
```

Left alone deliberately:

- **The root `CLAUDE.md`.** Nothing in it became false: it names
  `.cairn/roady.yml` as the file carrying `store:`, and tells a reader to
  ask `roady roadmap store` rather than write the path down. Both hold.
- **No ADR.** The decision is recorded in the task's own description with
  the four options weighed, and it is a decision about roady's
  configuration format rather than one that reaches across the project.

# Follow-up

```yaml
overview prints an unresolved path:
  `roadmap overview` reports `…/cairn/../roadmap/gen/tasks.csv`.
  `Configuration.store` is the declared path joined to the root and only
  `roadmap store` resolves it for printing. Predates this branch;
  resolving it in `Configuration.of` would touch every path the tool
  prints, which is a task of its own

accepting from the store with several worktrees:
  the pointer names one checkout. Accepting from the store acts on it and
  refuses loudly when the work is elsewhere (`0 commits ahead of main`),
  which the new checkout line now makes readable. Teaching `accept` to
  find the worktree holding a task's branch is out of scope here and was
  a boundary of this plan

the four skills that hit this:
  task-create's duplicate search, and the three reports about re-running
  from the other directory, are now answerable as written. Whether any
  skill text still tells a reader to change directory first has not been
  audited
