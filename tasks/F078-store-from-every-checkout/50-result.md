# Result

## State

Two commits on `feat/F078-store-from-every-checkout`, cut from
`a9c0ad2`: the task commit `d082b2d`, and tip `12a5c7b`, the lead's rework commit
on `d082b2d`, made from the staged rework after review round 1. The
tracked pre-commit hook refuses any commit made in a worktree under
`.claude/worktrees/`, on cairn's
`ThisRepositoryTest.test_this_repository_declares_where_its_records_are`
— failing at baseline too, cairn's half of this defect (T025). Both
commits are the lead's, from the main checkout, where the hook runs both
suites green; neither forced.

## Steps the lead's brief took over

- the status changes (`in-progress`, `review`): not set by hand
- `roady task review`: not run; the lead commits this log and result
- `roady task accept`: not run
- the commit: the task round had permission and the hook refused it in
  the worktree; the rework round was told to leave the change staged.
  Both times the lead committed from the main checkout
- the store: nothing committed there

## Commit

The task commit, `d082b2d`:

```text
feat(roadmap): find the store from every worktree, with one --roadmap

A worktree inside the checkout (.claude/worktrees/<name>) resolved
store: ../roadmap against itself and found nothing, so every command
and a hook running task check failed there. A relative store leaving
the checkout is now read from the same place in the main worktree.

--roadmap was taken by nine commands, after the subcommand only. It is
now declared once by the parser class, so every command takes it before
the group, between group and command, or after the command.

task check runs from the store, names the store it read on stderr, and
takes ids. Git calls about the store drop the hook's GIT_DIR,
GIT_WORK_TREE and GIT_INDEX_FILE, which made a duplicate id on a store
branch invisible under a hook.

Closes F078
```

The rework commit, proposed (no footer; the task commit carries it):

```text
fix(roadmap): let --roadmap keep the scan, and guess no repository

Rework of F078 after review. task check --roadmap skipped every path
reference: the named store was spelled from the root with relative_to,
which fails for a store outside the checkout, so the prefix became an
absolute path no file spells. It is now spelled from the configuration's
anchor with relpath; a store declared absolute is still looked for as
declared.

In no repository, the store's parent was handed to every command as a
guessed repository, so accept and check --install-hook acted on it and
check scanned it. Only task touching, deriving and path, which cairn
asks, still get it; the rest get no root and refuse or skip as in a
store.

Tests now kill the surviving mutations: the named store's own
roady.yml under the flag, GIT_WORK_TREE and GIT_INDEX_FILE dropped, a
normalised store in a write's output, and the scan reading the hook's
index. The install-hook refusal says "configures a working tree's git"
as the docs do; the hook-variable docs say what git exports, and that
a repository git finds only through them is not supported.
```

## Summary

```yaml
store finding:   a relative store leaving the checkout (measured
                 against the worktree top) is resolved from the same
                 place in the main worktree; in-checkout and absolute
                 stores unchanged, git asked only in the leaving case;
                 Configuration.root untouched
one --roadmap:   RoadyParser declares it; add_subparsers inherits the
                 class, SUPPRESS keeps an early value; it replaces the
                 store only — root and anchor stay the configuration's,
                 the store's own roady.yml supplies identity and
                 overview
no roady.yml:    --roadmap is the fallback; the store's parent is the
                 root only for task path, touching and deriving
                 (guesses_repository); every other command gets none
task check:      ids filter findings and the exit code; `store: <abs>`
                 first on stderr; runs in a store without the path scan;
                 the prefix is spelled from the anchor (relpath), or
                 absolute for a store declared absolute; --install-hook
                 still refuses there and with an id
row 9:           every git call drops the hook's GIT_DIR, GIT_WORK_TREE,
                 GIT_INDEX_FILE except present_files, which reads the
                 tree and index being committed
```

Where a reviewer should look: `configuration.py` `_located`/`_anchor`,
`anchor` and `spelled()`; `cli.py` `_configuration` and
`_named_store_alone`; `repository.py` `_environment`.

**Deviation in the rework, from the reviewer's fix for item 1:** as
given (`relpath` against `anchor or root`), it turned the prefix of a
store *declared* absolute from its absolute path into `../../…`, so a
file naming that store as declared stopped being caught. `anchor` is
now None exactly when the store was not declared relative, and
`spelled()` keeps the absolute form there. Pinned by
`DeclaredAbsoluteStoreTest`, which the reviewer's variant fails.

## Changes

```yaml
roady/bin/roady_lib/repository.py:     main_worktree(); HOOK_VARIABLES;
                                       _environment(); present_files
                                       keeps the hook's index
roady/bin/roady_lib/configuration.py:  anchor at the main worktree;
                                       Configuration.anchor (None for a
                                       store declared absolute),
                                       spelled() via relpath, of_store();
                                       relative() normalises a path it
                                       leaves absolute
roady/bin/roady_lib/cli.py:            RoadyParser; _configuration
                                       honours --roadmap everywhere and
                                       keeps the anchor;
                                       _named_store_alone gives the
                                       guessed root only on request
roady/bin/roady_lib/roadmap/cli.py:    per-group option, _roadmap_root
                                       and _overview_file gone
roady/bin/roady_lib/task/cli.py:       same; check takes ids, prints
                                       its store, runs in a store;
                                       tasks_prefix uses spelled();
                                       path/touching/deriving set
                                       guesses_repository; working_tree
                                       says what the command does
roady/bin/roady:                       usage block
roady/bin/tests/test_worktrees.py:     hook environment (each variable
                                       alone, the hook's index), nested
                                       worktree (store, scan, the flag x
                                       3 positions x 3 trees, a write's
                                       output, real hook), a store
                                       declared absolute
roady/bin/tests/test_roadmap_option.py: every command x three
                                       positions; two stores, with the
                                       named store's own overview and
                                       identity; no roady.yml
roady/bin/tests/test_configuration.py: AnchorTest (10 cases)
roady/bin/tests/test_task.py:          FromInsideTheStoreTest's check
                                       tests rewritten; the install-hook
                                       refusal's wording; CheckByIdTest
docs:                                  roady/CLAUDE.md, roady/README.md,
                                       roady/doc/reference/task.md,
                                       roady/doc/reference/roadmap.md,
                                       roady/doc/toolbox.md,
                                       doc/reference/adr.md
```

One small fix on the way: `roady/README.md` named this repository's
store `../cairn-roadmap`; `.cairn/roady.yml` says `../roadmap`.

## Tests

```text
roady suite   560 tests, OK            (baseline 515, 1 failure — this
                                        task's defect, now passing)
cairn suite   442 tests, 1 failure     (baseline: the same one, T025's)
adr check     no findings
gate lines    all as expected; see 40-log.md
mutations     task round M1–M10, each killed (M4 after strengthening);
              rework round MU1, MU7, MU8, MU16 and R1–R7, each killed
              but one: dropping guesses_repository from touching and
              deriving is equivalent — neither reads the root. MU8's
              index test survived once and was strengthened. See
              40-log.md
by hand       from a nested worktree with no flag and with
              --roadmap <abs store>: `task check` names
              {cairn}/roadmap and exits 0; from a
              directory in no repository, `task accept --dry-run
              --roadmap <store>` refuses, exit 1
```

## Documentation

Rewritten where each sentence stood: the "takes no --roadmap" sentences
(roady/CLAUDE.md, roady/README.md, task.md x5, adr.md), the "check
refuses in a store" passages (README, task.md, toolbox.md, configuration
and task/cli docstrings), the store section of roadmap.md (every
worktree prints one store). New: task.md "One task, or a few" and "From
inside the store" under `task check`; the hook-environment rule in
roady/CLAUDE.md, repository.py's docstring and task.md, which now says
what git exports in the main and in a linked worktree; the prefix under
`--roadmap`; who gets the guessed root without a `roady.yml` (README,
roady/CLAUDE.md, task.md, cli.py); and the unsupported "dotfiles"
layout with its reason (roady/CLAUDE.md, a heading in task.md — not a
`trap:` block, which the trap schema scans for under `doc/` only).
No new page.

## Follow-up

- cairn's half (T025 item 8): `cairn context`, `cairn friction store`
  and cairn's own `ThisRepositoryTest` still resolve against a nested
  worktree. Until it lands, the tracked hook refuses every commit made
  from `.claude/worktrees/`, which is what blocked both commits here.
- `cairn context` passes `--roadmap` after the subcommand; that still
  works byte for byte, and still carries cairn's wrong store from a
  nested worktree until T025.
- A repository git finds only through `GIT_DIR`/`GIT_WORK_TREE` (bare
  git directory plus work tree) fails, from a shell or a hook, because
  every git call but the scan drops them. Documented and kept; dropping
  them for store calls alone reaches `transition.py` and `landing.py`
  (F077, F080).
