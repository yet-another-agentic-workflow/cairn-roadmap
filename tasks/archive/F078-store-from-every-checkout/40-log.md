# Log

Executed under a lead, in a worktree at
`<repo>/.claude/worktrees/<agent>/`, branch
`feat/F078-store-from-every-checkout` cut from `main` at `a9c0ad2`.

## Final state of the branch

**Task commit `d082b2d` (tip now `12a5c7b`, see Rework round 1), committed by the lead from the main checkout**, where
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

## Rework round 1

A fresh review under the lead. Executed in another nested worktree on
the same branch; the rework is left staged on `d082b2d` and the lead
commits it from the main checkout (the tracked hook fails in any
`.claude/worktrees/` worktree on cairn's `ThisRepositoryTest`, T025 item
8). Tip: `12a5c7b`, the lead's rework commit on `d082b2d`.

### Baseline (before the first edit)

```text
roady suite   548 tests, OK
cairn suite   442 tests, FAILED (failures=1) — ThisRepositoryTest, T025's
new tests written first, against the unfixed code: 12 failures —
  the flag in 3 positions x main, sibling and nested worktree: 9
    (exit 0, "no findings": the reference was not scanned for)
  no-roady.yml fallback: check scanned the guessed tree (exit 2),
    accept reasoned about its branch (exit 2, not 1), --install-hook
    set core.hooksPath in the guessed repository (exit 0)
```

### What was wrong, and the shape of each fix

- **1, `--roadmap` skipped the scan.** `cli._configuration` built the
  configuration without the anchor, so `spelled()` fell back to the
  root, `relative_to` refused the absolute named store and the prefix
  went absolute. The anchor is now passed through, and `spelled()` uses
  `relpath`. **Deviation from the reviewer's fix:** applied as given,
  it also changed a store *declared* absolute from an absolute prefix
  (main's behaviour) to `../../…` — because `of_store` defaulted the
  anchor to the root. Now `anchor` is None exactly when the store was
  not declared relative, and `spelled()` keeps the absolute form there
  (the `anchor is None` branch as before). `DeclaredAbsoluteStoreTest`
  pins it; the reviewer's exact variant fails it (R3).
- **2, the fallback guessed a repository for everyone.** Lead's
  decision applied: `cli._named_store_alone` gives `store.parent` as
  root only to a command whose parser sets `guesses_repository=True` —
  `task path`, `touching`, `deriving`; every other command gets
  `root=None`. `roady/CLAUDE.md`'s "replaces nothing else" stays true:
  the new paragraph says that in no repository there is no working
  directory's repository to keep, and who gets the guess.
- **3, the dotfiles layout.** Not changed, by the lead's decision.
  Documented in `roady/CLAUDE.md`'s hook bullet and as its own heading
  in `task.md` under `task check`, with the reason (a flag through
  `transition.py`/`landing.py`, F077's and F080's). Written as a
  heading, not a `trap:` block: the trap schema scans `doc/` only and
  reports a block anywhere else as misplaced, and no roady page carries
  one.
- **4, surviving mutations.** One test each; MU7 turned out killable,
  so there is no near-equivalence note: `present_files` without the
  hook's index differs for a file git ignores but the hook's index
  holds (`git add -f` into a `commit -- <paths>` index).
  `HookIndexTest` builds that index and sets `GIT_INDEX_FILE`.
  The `GIT_INDEX_FILE` test for MU8 first asserted only that a store
  write lands, and survived: with the worked index inherited, `git add`
  stages the task file *into the worked repository's index* and the
  pathspec commit still lands in the store. It now asserts the worked
  index holds no task file and the store's status is clean.
- **5, nits.** `task.md`'s hook paragraph now says what git exports in
  the main and in a linked worktree. `working_tree()` takes what the
  command does to the tree; `--install-hook`'s refusal reads
  `'task check --install-hook' configures a working tree's git`, as the
  docs say; `accept`'s message is byte for byte unchanged.
  `task check F001 --roadmap X F002` left as argparse answers it.

### Mutations

Each run against the whole roady suite unless named, then restored.

```text
MU1  cli: store_configuration(store) -> None under --roadmap
     -> FAIL named_store_s_declared_overview_is_where_it_lands,
        a_write_to_the_named_store_commits_as_its_identity
MU8  HOOK_VARIABLES = ("GIT_DIR",)
     -> FAIL a_work_tree_the_hook_names_does_not_answer_for_the_store,
        an_index_the_hook_names_is_not_where_the_store_stages
        (each test sets one variable alone)
MU16 relative() without normpath
     -> FAIL a_write_from_the_nested_worktree_names_the_store_plainly
        (printed /…/work/../roadmap)
MU7  present_files without inherit_hook
     -> FAIL a_file_only_the_hook_s_index_holds_is_scanned
R1   cli passes anchor None under --roadmap
     -> FAIL the_flag_naming_the_store_finds_the_same_reference x9
R2   cli passes found.root instead of found.anchor
     -> FAIL the same test, the 3 nested-worktree subtests; and the
        flagged subtests of DeclaredAbsoluteStoreTest
R3   _located anchors a store declared absolute at the root (the
     reviewer's variant)
     -> FAIL a_reference_by_the_absolute_path_is_found x4
R4   spelled() with relative_to and the absolute fallback (the defect)
     -> FAIL the_flag_naming_the_store_finds_the_same_reference x9
R5   the fallback always guesses
     -> FAIL check_skips_the_scan..., accept_refuses...,
        install_hook_refuses...
R6   the fallback never guesses
     -> FAIL path_prints_relative_to_the_store_s_parent
     touching and deriving never read the root, so removing their
     guesses_repository is equivalent; they carry it as cairn's seam
R7   --install-hook refusal with the default wording
     -> FAIL installing_the_hook_still_refuses_in_the_store,
        install_hook_refuses_rather_than_configure_a_guessed_clone
```

### Final gate

```text
roady suite   560 tests, OK (from the worktree root and from roady/)
cairn suite   442 tests, FAILED (failures=1) — the baseline failure
bin/cairn adr check                        no findings, exit 0
grep _add_roadmap_option|_roadmap_root     nothing
grep '"--roadmap"'                         1 line, roady_lib/cli.py:66
grep 'takes? no .--roadmap' (docs)         nothing
grep 'writing commands take' adr.md        nothing
grep 'No command here takes'               nothing
grep 'def main_worktree'                   1 line, repository.py:427
roady --roadmap doc/roadmap task check F001
              stderr "store: …/project/doc/roadmap", no findings, 0
roady task --roadmap doc/roadmap path F001
              F001's directory under doc/roadmap/tasks/, exit 0
by hand, from this nested worktree:
  roady task check                         store …/roadmap, no findings
  roady --roadmap <abs store> task check   the same
from a directory in no repository, --roadmap <fixture store>:
  task accept F001 --dry-run    "'task accept' reads a working tree",
                                exit 1
  task path F001                F001's directory, relative to the
                                store's parent as before, exit 0
```
