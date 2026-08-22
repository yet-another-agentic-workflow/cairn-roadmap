# Result — F074

# Commit

Two repositories, two commits. The worked repository carries the footer;
the store names the id in its body without a keyword.

**This repository:**

```text
feat(roadmap): let a store answer its own board questions

`roady task path` prints a directory in the store, the skills send
an agent there to edit it, and every command then refused —
because discovery insisted on finding a checkout first. F073 gave
the store a pointer at one and was reverted the same day: a
project is worked by several worktrees at once, and a pointer
names one of them.

Discovery now answers what the working directory is *in*. A
roady.yml declaring a store marks a repository; one declaring none
is a store's own configuration, and the walk ends there when
nothing above it is a repository. A repository found above always
wins, so a store nested in its checkout is unchanged.

Configuration.root becomes optional, and None is the answer "there
is no working tree here" rather than a value waiting for a
default. `task check` and `task accept` read it as their refusal —
they are the only two commands that read a working tree at all.
Every other command reads the store, which is right there.

Nothing is written per clone and nothing points anywhere: a store
is a store because it says so, and the refusal never names a
checkout to borrow, which is the property F073 spent.

Closes F074
```

**The store:**

```text
doc(roadmap): say what answers from in here, and what does not

The board's own questions answer from the store now — the status,
the next task, the overview, and the transitions a task skill ends
in. `task check` and `task accept` read a working tree and refuse,
without naming a checkout on your behalf.

Part of F074.
```

# Summary

A command run with the working directory inside a store answers the
board's questions, identically to the same command run from any worktree
of the project. The two commands that read a working tree refuse and say
so, and neither names a checkout to use instead.

Where a reviewer should look first:

```yaml
roady_lib/configuration.py:  `discover` and `Origin`. Load-bearing for
    every command in the tool, and the precedence rule — a repository
    above a store wins — is what keeps a nested store working
roady_lib/task/cli.py:       `working_tree`, twelve lines, and the whole
    of the difference between a command that works from a store and one
    that does not
```

The property that makes this cheap was already true: `relative` and
`repository_relative` return an absolute path for anything outside the
root, and a store is outside every worktree. So every command that
prints a task path already printed the same string from all of a
project's worktrees, and prints that same string with no root at all.
"Identical answers" is a consequence, not something arranged.

# Changes

```yaml
roady/bin/roady_lib/configuration.py
    `Origin` (frozen; exactly one of repository/store set) and
    `discover` replacing `discover_root`: the walk remembers the first
    store it passes and keeps going, so a repository above wins.
    `for_store` reads a store's own file for identity and overview.
    `Configuration.root` is `Path | None`, and `relative` returns the
    absolute form when there is none. `_resolve` refuses a relative
    path when there is no root to hang it off, by name.

roady/bin/roady_lib/task/cli.py
    `working_tree(configuration, command)` returns the checkout or
    raises `TaskError` naming the store, the tree the command needed
    and where to run it. Called first by `_run_check` and `_run_accept`;
    nothing else in either command changed.

roady/bin/roady_lib/task/paths.py
    `repository_relative` takes `Path | None` and returns the absolute
    form when there is none — the sixth call site, which the plan's
    Analysis placed one level too high. See the log.

roady/bin/tests/test_configuration.py
    `StoreTest` and `PrecedenceTest`: a sibling store resolving to
    itself, found from a task directory inside it, its identity and
    overview, every path printing absolute, a directory that only looks
    like a store, and the three precedence cases.

roady/bin/tests/test_task.py
    `FromInsideTheStoreTest`: a checkout and a store side by side, both
    git repositories, driven at the real entry point. Every board
    command from both directories compared, the overview landing where
    B023 needs it, a transition committing under the store's identity,
    the two refusals, and that neither names a checkout.
```

## The store

```yaml
<store>/ROADMAP.md   what answers from in here and what does not, and
                     why the two refusals do not name a checkout
```

## cairn

Nothing. `git diff --quiet main -- bin/ README.md` is a line of the gate
and it passes.

# Tests

```text
(cd roady && python3 -m unittest discover -s bin/tests)  455 tests, OK
python3 -m unittest discover -s bin/tests                413 tests, OK
bin/cairn adr check                                      no findings
roady/bin/roady task check                               no findings
```

Baseline before the first edit was 455 → 435 for roady and 413 for
cairn, both OK, with `adr check` and `task check` clean. So cairn's
suite is untouched, and 20 tests are new.

Every line of the plan's behavioural gate exits zero: the three
checkout-versus-store diffs, B023 run as the skill writes it, the two
refusals naming a working tree, `task check` still passing from the
checkout, the nested fixture store still resolving to its repository,
no pointer file and no `--link` reference anywhere, cairn unmoved, and
cairn still refusing in a store.

Checked by hand beyond the gate, against a scratch checkout-and-store
pair: `roadmap status|next|store|overview` and `task
path|touching|deriving|organize|new|place|ready` all run from inside the
store, `task new` allocating and writing, `place` and `ready` committing
as `board` — the identity that store's own file declares.

# Documentation

```yaml
roady/README.md:                "Running from inside the store" — what
    answers, the precedence rule, the refusal in full, and that nothing
    is written per clone
roady/doc/reference/roadmap.md: the group answers from a store, with
    B023 as the worked example of why it matters
roady/doc/reference/task.md:    the two refusals, and why neither names
    a checkout
roady/doc/toolbox.md:           the `roadmap store` row: a place
    commands run, not only a path they print
roady/CLAUDE.md:                the working-directory rule's second half
<store>/ROADMAP.md:             the same, for a reader standing in it
```

Left alone deliberately:

- **cairn's README and `doc/`.** cairn is not touched by this task, and
  its refusal in a store already names what it looked for.
- **No ADR.** The decision was settled with the maintainer during
  preparation and is recorded in the task's own description with the
  alternatives and their reasons. It is a decision about roady's
  discovery, not one that reaches across the project.
- **The root `CLAUDE.md`.** Nothing in it became false.

# Follow-up

```yaml
the overview prints an unresolved path from a checkout:
  `roadmap overview` run from the checkout still reports
  `…/cairn/../roadmap/gen/tasks.csv`, because `Configuration.store` is
  the declared path joined to the root. From a store it now prints
  resolved, since the declared value is already absolute. Predates this
  task and F073; resolving it in `Configuration.of` would touch every
  path the tool prints

the skills still tell an agent to change directory:
  the four friction reports are answerable as written now, but whether
  any skill text still says "run this from the checkout first" has not
  been audited. A pass over `roady/skills/` would say

accept from a store, with the worktree resolved from the branch:
  `worktree_holding(root, branch)` would find the checkout holding a
  task's branch. Deterministic rather than a guess, and still a tool
  choosing a checkout — ruled out of this task by decision, and worth a
  task of its own only if the refusal turns out to cost re-runs
