# Log

Executed under a lead, in a worktree at
`<repo>/.claude/worktrees/<agent>/`, branch
`feat/F078-store-from-every-checkout` cut from `main` at `a9c0ad2`.

## Final state of the branch

**Tip `d082b2d`, committed by the lead from the main checkout**, where
the hook ran both suites green (cairn 442 OK, roady 548 OK). The tracked pre-commit hook refused the
commit: it runs cairn's suite, and
`test_configuration.ThisRepositoryTest.test_this_repository_declares_where_its_records_are`
fails from a worktree under `.claude/worktrees/` — at baseline as well,
before any edit — because cairn resolves its own `roadmap.store` against
the nested worktree. That is the cairn half (open-to-veto 8/8a, T025's),
which this task may not touch. The commit was not forced with
`--no-verify`; escalated, and the lead committed it as above.

## Baseline (before the first edit)

```text
roady suite   515 tests, FAILED (failures=1)
              test_configuration.ThisRepositoryTest
              .test_this_repository_declares_where_its_store_is
              — this task's defect: the store resolved to
              .claude/worktrees/roadmap
cairn suite   442 tests, FAILED (failures=1)
              test_configuration.ThisRepositoryTest
              .test_this_repository_declares_where_its_records_are
              — cairn's half, T025
grep _add_roadmap_option|_roadmap_root     16 lines (both cli.py)
grep '"--roadmap"'                         2 lines (roadmap/cli.py, task/cli.py)
grep 'takes? no .--roadmap' (docs)         7 lines
grep 'writing commands take' adr.md        1 line (25)
grep 'No command here takes' task/cli.py   1 line (18)
grep 'def main_worktree'                   nothing
roady --roadmap doc/roadmap task check F001
              "argument group: invalid choice", exit 2
roady task --roadmap doc/roadmap path F001
              "argument command: invalid choice", exit 2
```

The two grep lines without `--include` also match `__pycache__/*.pyc`
binaries; after the suites regenerate them from the new source they
match nothing.

`cairn context <path>` exits 1 in this repository ("doc/architecture/
slices/schema.yml declares no registries"), as F076 recorded; the code
was read directly.

## Row 9 (folded in by the lead): reproduced first

`roady/bin/tests/test_worktrees.py` `HookEnvironmentTest`: a sibling
store with `F001-first` on `main` and `F001-other` on branch `second`;
`task check` from a linked worktree of the worked repository. Probed
first what git exports to a pre-commit hook (git 2.34):

```text
main worktree     GIT_INDEX_FILE=.git/index (relative), no GIT_DIR
linked worktree   GIT_DIR=<main>/.git/worktrees/<name> (absolute)
                  GIT_INDEX_FILE=<that>/index, or next-index-*.lock
                  for `commit -- <paths>`
```

Before the fix: from a shell, exit 2 with `F001: claimed as ...`; with
`GIT_DIR` and `GIT_INDEX_FILE` patched in as the hook has them,
`no findings`, exit 0. After: both exit 2.

Shape of the fix, and why: the store-facing callers are spread over
`ids.py`, `holders.py`, `aging.py`, `tiers.py`, `transition.py` and
`landing.py`; threading a flag through them would touch two files the
Boundaries reserve for F077/F080. Instead `repository.py` drops
`GIT_DIR`, `GIT_WORK_TREE` and `GIT_INDEX_FILE` from every git call by
default, and the one reader that asks about the tree being committed,
`present_files`, keeps them (`inherit_hook=True`). Outside a hook the
variables are not set, so nothing changes there; inside one, the only
worked-repository call `task check` makes is `present_files`, which is
unchanged. Every store call — sweep, aging, holders, the transition
writers — now names its tree by `-C` alone. The lead should know this
is "every call but one" rather than "store calls only": the difference
is the worked-repository calls `accept` makes, which never run in a
hook.

## Corrections to the plan

- **The lead's refinement (mid-task):** "leaves the checkout" is
  measured against the top of the worktree holding `.cairn/` (`git
  rev-parse --show-toplevel`), and the anchor is the same relative
  position in the main worktree. With `.cairn/` at the top this is the
  plan's rule. Tested: `.cairn/` under `tools/` with `../roadmap` keeps
  each worktree's own `<worktree>/roadmap`, from the main checkout and
  from a nested one; `../../roadmap` from there anchors at the main
  checkout's sibling. git is still asked only when the store leaves the
  directory holding `.cairn/`; then twice (toplevel, worktree list).
- **The scan prefix (a fact the plan missed).** `tasks_prefix` spells
  the store relative to the root, lexically, so in the main checkout
  `../roadmap` scans for `../roadmap/tasks/...`. In a nested worktree
  the anchored store is outside the root, and the prefix became an
  absolute, unnormalised path no file spells: the plan's own claim "from
  the nested worktree, `task check` finds a path reference written only
  there" failed. The files are one repository's, so the prefix has to be
  the same in every worktree. `Configuration` gained `anchor` (where a
  relative store was read from: the root, or its place in the main
  worktree) and `spelled()`; `tasks_prefix` uses it. `relative()` now
  normalises a path it leaves absolute, so a nested worktree prints
  `/…/roadmap/…` rather than `/…/work/../roadmap/…`.
- `Configuration.of_store` was added so `load` resolves the store once
  (the anchor costs git calls) and so `--roadmap` can build a
  configuration from a store and the discovered root.
- `check --install-hook` passes `"check --install-hook"` to
  `working_tree`, so its refusal names the flag.
- Files outside the forecast: `roady/bin/tests/test_worktrees.py` and
  `roady/bin/tests/test_roadmap_option.py` (new modules — `test_task.py`
  is 3,600 lines), and `roady/bin/tests/test_task.py`'s `run_command`
  docstring, which repeated "the writing commands take no --roadmap".
- `roady/README.md` named this repository's store `../cairn-roadmap`;
  `.cairn/roady.yml` says `../roadmap`. Fixed in the passage being
  rewritten.

## Mutations

Each run against the test module(s) named, then restored and re-run
green.

```text
M1  repository._environment always inherits the hook variables
    -> FAIL test_the_same_duplicate_is_found_under_the_hook_s_environment
M2  store_of never anchors
    -> FAIL nested_worktree_names_the_main_checkout_s_store,
       worktree_far_from_the_main_checkout_names_its_store,
       lower_cairn_leaving_the_checkout_anchors_at_the_same_place,
       ThisRepositoryTest
M3  _anchor measures against root, not the worktree top
    -> FAIL a_store_leaving_a_lower_cairn_but_not_the_checkout_stays
M4  main_worktree ignores `bare`
    -> SURVIVED at first: the bare repository and its linked worktree
       were siblings, so both anchors gave the same path. The test now
       puts the worktree in another directory; then
       FAIL a_worktree_of_a_bare_repository_is_its_own_anchor
M5  check ignores the ids when filtering
    -> FAIL another_task_s_finding_alone_exits_zero
M6  check prints no `store:` line
    -> FAIL/ERROR check_names_the_store_it_read_from_both_places (2 subtests)
M7  tasks_prefix spelled with relative() instead of spelled()
    -> FAIL check_scans_the_nested_worktree_and_not_the_main_one,
       the_same_reference_is_caught_from_both_checkouts (agent1)
M8  _anchor never anchors, against test_worktrees
    -> ERROR a_commit_through_a_hook_running_check_lands (the hook
       refused the commit), FAIL roadmap_store_prints_the_main_
       checkout_s_store, check_scans_the_nested_worktree,
       same_reference_is_caught_from_both_checkouts (agent1)
M9  --roadmap default=None instead of SUPPRESS
    -> 38 failures: every command before-group and between subtest,
       the no-value test, three TwoStoresTest cases
M10 cli._configuration ignores --roadmap when a configuration is found
    -> FAIL all four TwoStoresTest store cases
```

## Final gate

```text
roady suite   548 tests, OK
cairn suite   442 tests, FAILED (failures=1) — the baseline failure,
              identical traceback (cairn's half, T025)
bin/cairn adr check                        no findings, exit 0
grep _add_roadmap_option|_roadmap_root     nothing
grep '"--roadmap"'                         1 line, roady_lib/cli.py:64
grep 'takes? no .--roadmap' (docs)         nothing
grep 'writing commands take' adr.md        nothing
grep 'No command here takes'               nothing
grep 'def main_worktree'                   1 line, repository.py:427
roady --roadmap doc/roadmap task check F001
              stderr "store: …/roady/bin/tests/project/doc/roadmap",
              "no findings", exit 0
roady task --roadmap doc/roadmap path F001
              F001's directory under doc/roadmap/tasks/, exit 0
from this nested worktree, no flag:
  roady roadmap store   {cairn}/roadmap
  roady task check      store: {cairn}/roadmap
                        no findings, exit 0
```
