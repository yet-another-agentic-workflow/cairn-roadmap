# Result

## State

Tip `d082b2d` on `feat/F078-store-from-every-checkout`, one commit on
`a9c0ad2`. The tracked pre-commit hook refused the commit in the
executor's worktree on cairn's
`ThisRepositoryTest.test_this_repository_declares_where_its_records_are`,
which fails from a worktree under `.claude/worktrees/` at baseline too —
cairn's half of this defect (T025). The lead made the commit from the
main checkout, where the hook ran both suites green; not forced.

## Steps the lead's brief took over

- the status changes (`in-progress`, `review`): not set by hand
- `roady task review`: not run; the lead commits this log and result
- `roady task accept`: not run
- the commit: the brief gave permission to commit on the task branch;
  the hook refused it in the worktree, so the lead committed the staged
  change from the main checkout
- the store: nothing committed there

## Commit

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

## Summary

Three changes, one per acceptance theme, plus row 9:

```yaml
store finding:   a relative store leaving the checkout (measured
                 against the worktree top) is resolved from the same
                 place in the main worktree; in-checkout and absolute
                 stores unchanged, git asked only in the leaving case;
                 Configuration.root untouched
one --roadmap:   RoadyParser declares it; add_subparsers inherits the
                 class, SUPPRESS keeps an early value; it replaces the
                 store only, the store's own roady.yml supplies
                 identity and overview
task check:      ids filter findings and the exit code; `store: <abs>`
                 first on stderr; runs in a store without the path scan;
                 --install-hook still refuses there and with an id
row 9:           every git call drops the hook's GIT_DIR, GIT_WORK_TREE,
                 GIT_INDEX_FILE except present_files, which reads the
                 tree and index being committed
```

Where a reviewer should look: `configuration.py` `_located`/`_anchor`
and the new `anchor`/`spelled()`; `repository.py` `_environment`.

## Changes

```yaml
roady/bin/roady_lib/repository.py:     main_worktree(); HOOK_VARIABLES;
                                       _environment(); present_files
                                       keeps the hook's index
roady/bin/roady_lib/configuration.py:  anchor at the main worktree;
                                       Configuration.anchor, spelled(),
                                       of_store(); relative() normalises
                                       a path it leaves absolute
roady/bin/roady_lib/cli.py:            RoadyParser; _configuration
                                       honours --roadmap everywhere
roady/bin/roady_lib/roadmap/cli.py:    per-group option, _roadmap_root
                                       and _overview_file gone
roady/bin/roady_lib/task/cli.py:       same; check takes ids, prints
                                       its store, runs in a store;
                                       tasks_prefix uses spelled()
roady/bin/roady:                       usage block
roady/bin/tests/test_worktrees.py:     new — hook environment, nested
                                       worktree (store, scan, real hook)
roady/bin/tests/test_roadmap_option.py: new — every command x three
                                       positions, two stores
roady/bin/tests/test_configuration.py: AnchorTest (10 cases)
roady/bin/tests/test_task.py:          FromInsideTheStoreTest's check
                                       tests rewritten; CheckByIdTest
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
roady suite   548 tests, OK            (baseline 515, 1 failure — this
                                        task's defect, now passing)
cairn suite   442 tests, 1 failure     (baseline: the same one, T025's)
adr check     no findings
gate lines    all as expected; see 40-log.md
mutations     M1–M10, each killed; M4 survived once and its test was
              strengthened; see 40-log.md
by hand       from this nested worktree with no flag: `roadmap store`
              prints {cairn}/roadmap, `task check`
              names it and exits 0
```

## Documentation

Rewritten where each sentence stood: the "takes no --roadmap" sentences
(roady/CLAUDE.md, roady/README.md, task.md x5, adr.md), the "check
refuses in a store" passages (README, task.md, toolbox.md, configuration
and task/cli docstrings), the store section of roadmap.md (every
worktree prints one store). New: task.md "One task, or a few" and "From
inside the store" under `task check`; the hook-environment rule in
roady/CLAUDE.md, repository.py's docstring and task.md. No new page.

## Follow-up

- cairn's half (T025 item 8): `cairn context`, `cairn friction store`
  and cairn's own `ThisRepositoryTest` still resolve against a nested
  worktree. Until it lands, the tracked hook refuses every commit made
  from `.claude/worktrees/`, which is what blocked this one.
- `cairn context` passes `--roadmap` after the subcommand; that still
  works byte for byte, and still carries cairn's wrong store from a
  nested worktree until T025.
