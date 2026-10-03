# Result

Phase 1 of 3 (items 8, 6, 7). Phases 2 (items 1–4) and 3 (item 5)
are not done; this file describes the branch as phase 1 leaves it, and
the later phases update it in place.

## Commit

Proposed for phase 1; no footer, because the last phase's commit takes
`Closes T025`:

```text
fix(guard): let fvm run in every worktree, and stop a pkill -f at its shell

A worktree under .claude/worktrees/<name>/ resolved ../friction and
../roadmap against itself: friction store printed a directory nobody
created, and context handed roady a store that was not there. A path
leaving the checkout is now read from the main worktree, as roady's
store already is; one inside stays the worktree's own.

The guard compared fvm against its own checkout's pins only, so fvm
was refused in every other worktree and the correction sent it back
to the session's tree. An fvm refusal now asks git for the worktrees
and judges the call in the one that holds it; nothing else asks git,
and a failed listing keeps the refusal.

pkill -f matched the shell running it, whose command line holds the
pattern, and B109 lost its edits. A pkill or pgrep -f whose pattern
matches the call's text is refused, with the pattern bracketed.

T025, phase 1 of 3 (items 8, 6 and 7).
```

## Summary

- **Item 8.** cairn reads a relative configured path that leaves the
  checkout from the main worktree — F078's rule for roady, with
  cairn's own code. "Leaves" is measured against the top of the
  worktree holding the configuration, and the anchor is the root's
  place in the main worktree. A path inside stays the worktree's own,
  an absolute one is untouched, and no git, no repository or a bare
  main resolve as before. git is asked only when a declared relative
  path leaves the root. From this nested worktree `cairn friction
  store` now prints `{cairn}/friction`, and
  `ThisRepositoryTest` passes here.
- **Item 6.** `guard bash` lets `fvm` run in a pin of any worktree `git
  worktree list` names — the hook's pins placed in that worktree. A
  directory is judged in the deepest worktree holding it, and a refusal
  there is named and corrected as that worktree names things. git is
  asked only for an `fvm` call the hook's own checkout refuses; any
  failure of that second pass keeps the refusal.
- **Item 7.** A new rule refuses `pkill`/`pgrep` with `-f` (alone, in a
  group, `--full`) whose pattern, as a Python regular expression,
  matches the call's own text, or will not compile. The correction
  brackets literals until the corrected call passes: one for a plain
  pattern (`"[c]argo test"`), one per branch for an alternation.
- The refusal is whichever rule fired first in the command, by segment.

Where to look first: `guard/cli.py:_toolchain` (when git is asked, and
what a failure keeps) and `configuration.py:_anchor`/`_resolve`.

## Changes

```yaml
bin/cairn_lib/repository.py: "worktrees(root) → Worktrees(checkouts,
    main): the one `git worktree list --porcelain` call, parsing only
    the worktree and bare lines; holding() the deepest checkout of a
    directory, counterpart() its place in another; docstring: two
    questions"
bin/cairn_lib/configuration.py: "load = read_document + _anchor +
    Configuration.of(root, document, anchor); Anchor(checkout, root);
    _resolve anchors a relative path leaving the checkout; of() stays
    pure; docstrings"
bin/cairn_lib/guard/command.py: "Checkout(worktree, root, pins);
    inspect() takes the checkouts (default: root alone) and judges,
    names and corrects in the deepest holding the directory;
    Violation.position; Word.end"
bin/cairn_lib/guard/process_pattern.py: "new: SelfMatch,
    self_matching() — the pkill/pgrep -f rule; pure over the command"
bin/cairn_lib/guard/cli.py: "both rules, the earliest refusal; the
    worktree listing only after an fvm refusal; pins read with no
    anchor; the reason text for the new rule; help text"
bin/cairn_lib/guard/__init__.py: "docstring for two rules; exports"
bin/tests/test_repository.py: "WorktreesTest, git-backed in a temp dir"
bin/tests/test_configuration.py: "AnchorTest, AnchorEdgeTest,
    git-backed; a fake provider shows the store context hands roady"
bin/tests/test_guard.py: "AnyCheckoutTest and SelfMatchingPatternTest
    (pure tables); WorktreeHookTest, NoGitHookTest,
    SelfMatchingHookTest end to end in temp repositories"
doc/reference/guard.md: "two rules; 'A pin of any worktree counts';
    'A pkill -f that matches its own shell'; what it cannot see;
    structure; tests"
doc/toolbox.md: "the guard row names both rules and any worktree"
README.md: "the configuration: the anchor rule; the work records: the
    nested-worktree sentence was false; the tool hook; structure"
```

## Tests

```yaml
cairn_suite: "uv run --python 3.11 --with pyyaml -m unittest discover
              -s bin/tests → Ran 529, OK (baseline 490 with 1 failure,
              test_this_repository_declares_where_its_records_are,
              which now passes from this nested worktree)"
roady_suite: "from roady/ → Ran 568, OK"
adr_check: "no findings"
gate_phase_1:
  item_7_pkill_cargo_test: "deny 1 (baseline 0)"
  item_7_pkill_bracketed: "deny 0"
  worktree_list_in_repository_py: "1 (baseline 0)"
  worktree_elsewhere_in_cairn_lib: "nothing"
  friction_store_here: "{cairn}/friction"
mutations: "23 applied one at a time against the whole suite; every
            one now fails at least one test (see 40-log.md). Two
            survived at first (option values, escapes) and got tests;
            one hung the suite, which is why the correction loop is
            bounded"
timing: "median of 30 through the shebang, this branch vs the main
         checkout's cairn in the same session: a passing call 102–106
         vs 100–106 ms (noise ~5 ms); an fvm refusal 106.6 vs 100.2 ms,
         the one git call. A passing call asks git nothing — a test
         patches the git runner and asserts it is not called"
by_hand: "the item 7 gate payloads were fed from files through a
          scratch script running `bin/cairn guard bash`: the harness
          refused the plan's pipe into it (see the friction report)"
```

## Documentation

Updated: `doc/reference/guard.md`, `doc/toolbox.md`, `README.md`, and
the docstrings of `repository.py`, `configuration.py` and the guard's
modules. Left alone: `bin/cairn`'s usage block (no line changed);
`doc/reference/context.md` and the friction pages, which are phase 2's.

## Steps the lead's brief took over

- The status changes and `roady task review`: not run; the task is left
  `ready` in `00-meta.yml` for the lead.
- The commit: phase 1 is staged on the task branch, the message is in
  the session scratchpad as `T025-phase1-commit-message.txt`, and the
  lead commits it from the main checkout.
- The store: this file and `40-log.md` are written, not committed.

## Follow-up

- `flutter`/`dart` refused in another worktree still get a correction
  pointing at the hook's checkout's pin: row 10 limits the git call to
  an `fvm` refusal. Reported to the lead.
- Phases 2 and 3.
