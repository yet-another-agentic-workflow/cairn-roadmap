# Result

All three phases: 1 (items 8, 6, 7), 2 (items 1–4) and 3 (item 5),
one commit each on `fix/T025-small-fixes-from-the-october-retro`, cut
from main at 7380db6, then the review rounds on top. Tip: `b8db7a2`.

## Review rounds (under the lead)

Each phase had a fresh review; the findings were reworked on three
branches from ee8b9d7 and brought onto the task branch by the lead:
guard rounds 1–3 (51d02a4, f2b88b6, ef4e08a: the pattern rule judged
against Claude Code's wrapper, a time bound, foreign syntax refused,
getopt prefixes, POSIX double-quote escapes, and the maintainer's
widening of item 6 — a bare flutter/dart corrected into the calling
worktree's pin), context rounds 1–4 (7e2b828, 052d035, 07a6d59,
aa7f913: the maintainer's rule that a relative path is read from here
with the root as fallback, decided by how much of the path exists under
each, with a note on a tie), the search rework (882ff86), the lead's
doc fix (505285b), and a final round after a review of the combined
tree (b8db7a2). Every round's log is in 40-log.md. Combined tree:
cairn 645 OK, roady 599 OK, adr check no findings.

Left, cosmetic, from the last review: a correction ending in an escaped
`\)` loses the `)` (`command.py:112`); the UNCOMPILED reason's examples
do not fit a lone `)`; `pgrep -f -- -0` gets no correction against the
stand-in timestamp; an absolute path through an in-repo link keeps the
link's spelling while a relative one answers the root's.

## Commit

One commit per phase on the task branch; the first two without a
footer, the last with `Closes T025`.

Phase 1, c73e2fc (committed by the lead):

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

Phase 2, bc8e7f7 (committed by the phase-2 executor; the hook passed):

```text
fix(context): read any spelling of a path, and print what paths share once

context matched an absolute path, or one typed from a component
directory, against nothing and answered "outside every registry". A
path is now read as the repository names it, and one outside the
checkout is refused by name. Several paths printed the same slice,
records and pages once per path; they are one block now, an item only
some paths have naming them, and one path prints as it did.

skills path for a task skill failed with no hint that it is roady's;
the error now names roady skills path <name>. friction list warned
three times per report without frontmatter, though its name and file
carry the fields; it reads them there, and 00-RULES.md says the
frontmatter is optional.

arch's help named one project's registries, and the slice schema
called doc: paths tracked files where the working tree is checked.

T025, phase 2 of 3 (items 1 to 4).
```

Phase 3, ee8b9d7 (committed by the phase-3 executor; the hook passed):

```text
feat(roadmap): search every task's files for a term, and say which store

task-create's duplicate search grepped gen/tasks.csv, whose multi-line
descriptions put most matches on a line with no id, and which holds no
plan, log or result. roady roadmap search reads every file of every
task in all three tiers for one fixed string, case ignored, and prints
id, status and title per task; the store it read is the first stderr
line, also when nothing matched. task-create now searches with it.

The slice schema's header named two registries neither copy declares,
and a README beside it that is not there.

T025, phase 3 of 3 (item 5).

Closes T025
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
- **Item 1.** `context` reads every path as the repository names it —
  absolute, relative to the working directory, or repo-relative — and
  refuses, exit 1, every path outside the checkout by name with the
  root, before loading anything. `..` is folded lexically; only a path
  that then lands outside is resolved (a symlinked prefix). The
  repo-relative form is the block header, the JSON `path` and what
  roady is asked. Two spellings of one file are one query.
- **Item 2.** Several paths are one block: a numbered header, each
  slice (with reach and exceptions), record, trap, task and page once,
  and `for 1, 3` under an item only some paths have — and under the
  "none" line of the paths nothing matched, so every path gets an
  answer in every section. One path prints byte for byte as before;
  `--json` is unchanged.
- **Item 3.** `skills path <unknown>` adds that the work-record skills
  ship with roady, and `roady skills path <name>`; exit 1 as before.
- **Item 4.** `friction list` reads a field the frontmatter leaves out
  from the name (a trailing date whole, else after the last hyphen) and
  the file's last-write day; the frontmatter wins where it speaks. The
  only warnings left are frontmatter that will not parse or is not a
  mapping, and a hyphenless name the frontmatter does not cover.
- **Item 5.** `roady roadmap search <term>` reads every file of every
  task, in all three tiers and below each task's top level, for one
  fixed string with case ignored, and prints `<id>  <status>  <title>`
  per task, by id, columns aligned as `status` aligns them; a duplicate
  id gives a line per directory. stderr's first line is `store:
  <resolved store>`, also on no match, which exits 0 with empty stdout
  and a line saying no task in that store holds the term. An empty
  term is refused, exit 1. It declares no `--roadmap` — F078's parser
  class gives it the flag in every position — and writes nothing. It
  answers the same from a checkout, from a worktree nested under
  `.claude/worktrees/`, from the store itself, and with `--roadmap` in
  no repository. `task-create` § 1 searches with it (version 2.2); no
  skill greps `gen/tasks.csv` any more.
- **Lead's findings.** `arch --help` says registries are declared in
  the slice schema at `architecture.slices`; the schema's `doc` field
  says the working tree is checked (run, see the log). Both copies of
  the slice schema's header now say the registries are the ones
  declared below it, rather than naming `frontend/` and `backend/`
  registries and a README neither copy has.

Where to look first: `guard/cli.py:_toolchain` (when git is asked, and
what a failure keeps), `configuration.py:_anchor`/`_resolve`,
`context/rendering.py:_section`/`_slice_lines` (the merged block), and
`roady_lib/roadmap/search.py:holding`.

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
bin/cairn_lib/context/query.py: "new: repository_form(query, working
    directory, root) — lexical, then resolved; None outside"
bin/cairn_lib/context/errors.py: "new: ContextError"
bin/cairn_lib/context/cli.py: "_queries normalises, de-duplicates and
    refuses before any load; help text; docstring"
bin/cairn_lib/context/rendering.py: "lines() is one block: _header,
    _gathered (items once, with path numbers), _section (rows, the
    none line, for lines), _slice_lines; payload unchanged"
bin/cairn_lib/skills/catalog.py: "find's message points at roady"
bin/cairn_lib/friction/loading.py: "_named (name → skill, origin),
    _modified (last-write day); one warning for a hyphenless name;
    docstrings"
bin/cairn_lib/friction/model.py: "Report and UNDATED docstrings"
bin/cairn_lib/arch/cli.py: "the group's help says where registries are
    declared"
doc/architecture/slices/schema.yml, bin/tests/project/doc/architecture/
    slices/schema.yml: "doc: the working tree, not tracked files"
bin/tests/test_context.py: "OnePathIsUnchangedTest (literal from the
    pre-change renderer), SeveralPathsTest rewritten, PathFormsTest
    (fixture: absolute, from lib/, via a symlink, outside, roady's
    query), RepositoryFormTest; CommandTest's several-paths tests"
bin/tests/test_friction.py: "bare reports (task and date origins, a
    commit origin), frontmatter wins, hyphenless name warns, unparsable
    frontmatter warns, sorting by last write"
bin/tests/test_skills.py: "the roady pointer through the command"
bin/tests/test_cairn.py: "arch help names architecture.slices"
doc/reference/context.md: "any form of a path; several paths are one
    block (example); structure; exit 1; tests"
doc/reference/skills.md: "skills path's error and why it names roady"
doc/reference/friction.md: "a report needs no frontmatter; warnings"
doc/friction/00-RULES.md: "the frontmatter is optional; the name is
    not"
doc/toolbox.md: "context: any path form, one answer; skills path: the
    task skills are roady's"
roady/bin/roady_lib/roadmap/search.py: "new: holding(roadmap, term) —
    the tasks whose files hold a fixed string, case-folded, duplicates
    included, by id; search_lines() renders them; nothing printed"
roady/bin/roady_lib/roadmap/cli.py: "the search command and _run_search:
    store line first on stderr, the lines, the no-match line; no
    --roadmap of its own"
roady/bin/roady: "usage block names roadmap search"
roady/bin/tests/test_search.py: "new: the fixture project (an archived
    task, case, no match, every tier by id, the store directory), temp
    boards (description, plan, nested file, status column, alignment,
    fixed string, empty term, T2 before T10, duplicates, --roadmap from
    a project and from nowhere), and a git-backed main / nested
    worktree / store test"
roady/bin/tests/test_roadmap_option.py: "MINIMAL_ARGUMENTS names
    ('roadmap', 'search'), so the flag is checked in every position"
roady/doc/reference/roadmap.md: "the command table; a roadmap search
    section; 'Run from inside the store' no longer greps the CSV;
    structure; RoadmapError derives from RoadyError"
roady/doc/toolbox.md: "a roadmap search row"
roady/README.md: "the command tree names search"
roady/skills/task-create.md: "§ 1 searches with roadmap search; 2.2"
doc/architecture/slices/schema.yml, bin/tests/project/doc/architecture/
    slices/schema.yml: "the header names no project's registries and no
    README that is not there"
```

## Tests

```yaml
cairn_suite: "uv run --python 3.11 --with pyyaml -m unittest discover
              -s bin/tests → Ran 557, OK (phase 1's baseline 490 with 1
              failure, test_this_repository_declares_where_its_records_are,
              which passes from a nested worktree since phase 1; 529
              after phase 1)"
roady_suite: "from roady/ → Ran 585, OK (568 before phase 3)"
adr_check: "no findings"
hook: "each phase's commit ran both suites and adr check, and passed"
gate_phase_3:
  search_from_project: "stdout 'F003  done  Write a note', stderr first
                        'store: …/roady/bin/tests/project/doc/roadmap',
                        exit 0 (baseline invalid choice, exit 2)"
  search_from_the_fixture_store: "the same (baseline exit 2)"
  search_no_match: "exit 0, empty stdout; stderr the store line and
                    'no task in <store> holds …'"
  tasks_csv_in_task_create: "0 (baseline 2)"
mutations_phase_3: "17 applied one at a time against roady's whole
                    suite; every one fails at least one test
                    (40-log.md)"
gate_phase_2:
  item_1_absolute: "app/notes 1 (baseline 0)"
  item_1_from_lib: "app/notes 1 (baseline 0)"
  item_1_outside: "exit 1, names the path and the root (baseline 0)"
  item_2_two_paths_may_reach: "1 (baseline 2)"
  item_2_one_path_vs_snapshot: "no diff"
  item_2_json_vs_baseline: "no diff"
  item_3_pointer: "1 (baseline 0)"
  item_4_optional_in_rules: "a line (baseline nothing)"
  context_md_one_block_per_path: "nothing (baseline line 40)"
mutations_phase_2: "22 applied one at a time against the whole suite;
                    every one fails at least one test (40-log.md)"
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

Updated: `doc/reference/guard.md`, `context.md`, `skills.md`,
`friction.md`, `doc/friction/00-RULES.md`, `doc/toolbox.md`,
`README.md`, both copies of the slice schema's `doc` field and header,
and the docstrings of the modules changed. roady: `doc/reference/
roadmap.md`, `doc/toolbox.md`, `README.md`, `bin/roady`'s usage block,
and the `task-create` skill. Left alone: `bin/cairn`'s usage block (no
line changed); `doc/reference/adr.md`'s "one section per queried path"
(`adr for`, which the plan's boundaries exclude); `doc/reference/
arch.md` and `arch/__init__.py`, which still name `frontend/` and
`backend/` registries (see Follow-up).

## Steps the lead's brief took over

- The status changes and `roady task review`: not run; the task is left
  `ready` in `00-meta.yml` for the lead.
- The commit: phase 1's was made by the lead from the main checkout;
  phases 2 and 3 by their executors on the task branch, with the
  brief's leave; phase 3's carries `Closes T025`.
- The store: this file and `40-log.md` are written, not committed.

## Follow-up

- `flutter`/`dart` refused in another worktree still get a correction
  pointing at the hook's checkout's pin: row 10 limits the git call to
  an `fvm` refusal, while the maintainer's widened acceptance criterion
  asks for it. The lead has a further round on the guard planned.
- `doc/reference/arch.md` (lines 3–4) and the `arch/__init__.py`
  docstring still call `frontend/doc/slices/` and `backend/doc/slices/`
  the registries; the schema header no longer does.
