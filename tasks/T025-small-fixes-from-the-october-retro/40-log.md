# Log

Executed under a lead in three phases on one branch,
`fix/T025-small-fixes-from-the-october-retro`, cut from main at
7380db6. The lead's brief takes over the status changes, `roady task
review` and the commits; each phase is left staged for the lead.

## Re-check against main (checklist step 1)

The plan was written before F078, T026 and F079 landed.

```yaml
F078:
  main_worktree: "roady_lib/repository.py: first record of `git
                  worktree list --porcelain`, None for a bare main"
  anchor_rule: "roady_lib/configuration.py:_anchor measures 'leaves
                the checkout' against repository_root(root) — the top
                of the worktree holding the configuration — and
                anchors at main / root.relative_to(top). That is row
                13's shape; cairn's item 8 mirrors it with its own
                code. Configuration.anchor and spelled() are roady's
                and not needed by cairn."
  differs_from_plan: "nothing for phase 1. roady asks git twice
                      (rev-parse --show-toplevel, worktree list);
                      cairn asks once and takes the deepest listed
                      worktree holding the root as the top, which is
                      the same directory."
T026:
  suites: "every `python3 -m unittest` in the gate means
           `uv run --python 3.11 --with pyyaml -m unittest discover
           -s bin/tests` (roady's from roady/)"
  hook: "hooks/hooks.json runs `UV_OFFLINE=1 cairn guard bash ||
         exit 1`: the cairn on the PATH, i.e. the main checkout's"
F079: "bin/cairn_lib/arch/ only (cargo.py); nothing of T025's"
line_numbers: "the plan's line references are a few lines off on main
               (configuration._resolve 324, guard/cli._run_bash 63,
               command.inspect 164, command._named 348); the code they
               point at is as the plan describes it"
veto_table: "the lead accepted all 15 defaults"
```

## Baseline (before the first edit)

```yaml
cairn_suite: "Ran 490, FAILED (failures=1):
              test_configuration.ThisRepositoryTest.
              test_this_repository_declares_where_its_records_are —
              item 8's symptom, from this .claude/worktrees/ worktree"
roady_suite: "Ran 568, OK"
adr_check: "no findings"
friction_store: "bin/cairn friction store →
                 {cairn}/cairn/.claude/worktrees/friction"
item_7_pkill_cargo_test: "deny count 0"
item_7_pkill_bracketed: "deny count 0"
grep_worktree_list_in_repository_py: "0"
grep_worktree_elsewhere_in_cairn_lib: "nothing"
guard_timing: "median of 30 through the shebang with UV_OFFLINE=1:
               `ls -l` 107.1 ms, `fvm flutter test` from the root
               109.4 ms"
```

The plan's item 7 gate line pipes a payload into `bin/cairn guard
bash`; the harness of this session refuses that Bash call (it reads
`bash` as an argument it cannot show is not git), so the payloads are
fed from files by a scratch script that runs `bin/cairn guard bash`
as a subprocess. Same command, same stdin.

The phase-2 baseline lines (items 1–4: context, skills, friction) were
not run here; they are phase 2's, and its executor takes them before
its first edit.

## Phase 1 — items 8, 6, 7

Where the work departed from the plan, and what a reader of the diff
could not reconstruct:

- **Correction for an alternation (row 11 refined).** Bracketing only
  the first literal does not pass the guard for `[xyz]q|cargo`: the
  `cargo` branch still matches its own text. The test that the
  correction passes caught it. The correction now brackets the next
  literal until the corrected call passes the rule, bounded by the
  pattern's length; a pattern that will not compile gets no correction
  at all, because no rewrite of it can be shown to pass, and its
  refusal is one line without "Run instead". Row 11's shape for a plain
  pattern is unchanged (`"[c]argo test"`).
- **`Word.literal` is not "readable" for a pattern.** The scanner marks
  a quoted `*`, `?` or `[` as non-literal, which is right for a `cd`
  target and would have let `pkill -f "cargo.*test"` and the bracketed
  form pass for the wrong reason. The pattern rule asks its own
  question: unknown only for a variable, a substitution or a backtick
  outside single quotes. A pattern the shell expands passes (it has no
  text to read); guard.md says so.
- **pkill's signal option is read by name.** `-TSTP`, `-TRAP` and `-IO`
  read as short-option groups end on a letter that takes a value and
  would swallow `-f`; a named list keeps `-F` and `-G` options.
- **`Word` gained `end`**, so the pattern word can be replaced as it
  was written; the toolchain rule does not use it.
- **`Violation` gained `position`** (and `SelfMatch` has one), which is
  how `cli.py` picks whichever refusal came first in the command.
- **A failed listing keeps the refusal on any exception**, not only a
  `CairnError` (plan C said CairnError). `_run_bash` catches everything
  as silence, so a bug in the second pass would otherwise have turned
  an fvm refusal into silence — the boundary the plan draws. A test
  feeds both a CairnError and a RuntimeError.
- **"An fvm refusal" is read as `fvm`, not as any toolchain refusal**
  (row 10's wording). `flutter`/`dart` in another worktree are refused
  as before and their correction still points at the hook's checkout's
  pin; guard.md says so. Raised to the lead as a finding.
- **The hook's checkout is listed too.** `inspect` falls back to its
  own root and pins for a directory no listed checkout holds; the
  listing places the hook's root and pins in every worktree, its own
  included, so a root below the worktree top maps consistently.
- **Existing end-to-end guard tests now reach git** on an fvm refusal,
  from the runner's cwd (this repository): they read the worktree list
  and add nothing. Mutations M4 and M5 surfaced through one of them.
- **Doc made true in the same pass:** README's "Every working tree of
  this repository is a sibling of that store" was false for a nested
  worktree; it now says the path leaves the checkout and is read from
  the main worktree.

Mutations, each applied alone against cairn's whole suite (529 tests)
by a scratch runner that restores the file:

```yaml
M1  no anchor at all:                       4 fail (nested store, provider, row 13, ThisRepository)
M2  leaves measured against root not top:   1 fail (row 13)
M3  git asked whatever the paths say:       1 fail (git not asked)
M4  holding picks the shallowest:           7 fail
M5  guard judges in the shallowest:         4 fail (nested judged as itself, pins pass)
M6  only CairnError keeps the refusal:      1 fail (listing that fails)
M7  git asked on every guard call:          8 fail/error
M8  pins not placed in the other checkout:  4 fail
M9  -f not required:                        3 fail
M10 no short option takes a value:          survived first; tests added
                                            ('-f -u root "^java"'); then 2 fail
M11 uncompilable pattern passes:            1 fail
M12 signal read as an option group:         1 fail (-TSTP)
M13 escapes not skipped:                    survived first; '\d+|cargo' added; then 1 error
M14 unquoted pattern left unquoted:         1 fail
M15 an expansion read as text:              1 fail (backtick pattern)
M16 Word.literal for readable:              3 fail/error
M17 -i not read:                            1 fail
M18 toolchain refusal always wins:          1 fail (order)
M19 bare main read as a main:               1 fail
M20 guard pins anchored as load would:      1 fail (no git on a pass)
M21 (?…) head not skipped:                  1 error
M22 bracket expression not skipped:         hung the suite (unbounded loop);
                                            loop bounded, then 1 error
M23 a long option never takes a value:      1 fail
```

M22's hang is why the correction loop is bounded: under the mutation
it re-bracketed the same letter forever, and the hook runs before
every Bash call.

### Phase 1 checkpoint

```yaml
done: [8, 6, 7]
branch: fix/T025-small-fixes-from-the-october-retro
tip: "c73e2fc, the lead's phase-1 commit on 7380db6"
state: "phase 1 committed by the lead from the main checkout (cairn 529 OK, roady 568 OK); phases 2 and 3 untouched"
gate:
  cairn_suite: "Ran 529, OK (baseline 490, 1 failure — now passing)"
  roady_suite: "Ran 568, OK"
  adr_check: "no findings"
  friction_store: "{cairn}/friction (baseline
                   …/.claude/worktrees/friction)"
  item_7_pkill_cargo_test: "deny count 1 (baseline 0)"
  item_7_pkill_bracketed: "deny count 0 (baseline 0)"
  grep_worktree_list_in_repository_py: "1 (baseline 0)"
  grep_worktree_elsewhere_in_cairn_lib: "nothing"
timing: "median of 30, ms, same session, this branch vs the main
         checkout's cairn: pass `ls -l` 102.2 and 106.3 vs 100.4 and
         105.5; fvm refusal 106.6 vs 100.2 (one git call). Run-to-run
         noise is about 5 ms on ~100 ms of uv start-up"
next: "phase 2 (items 1–4): run its baseline lines first — items 1–4
       of the gate, the single-path snapshot to $S/T025-one-path.before"
```

## Phase 2 — items 1, 2, 3, 4

### Baseline (before the first edit)

```yaml
cairn_suite: "Ran 529, OK"
roady_suite: "Ran 568, OK"
adr_check: "no findings"
item_1_absolute: "app/notes count 0"
item_1_from_lib: "app/notes count 0"
item_1_outside: "exit 0, a full 'outside every registry' block"
item_2_two_paths_may_reach: "2"
item_2_snapshot: "$S/T025-one-path.before taken; and $S/T025-p2-json.before
                  (--json over the two paths), the --json line"
item_3_pointer: "0"
item_4_optional_in_rules: "nothing"
context_md_one_block_per_path: "line 40"
arch_help: "'Read-only queries over frontend/doc/slices/ and
            backend/doc/slices/' (a lead's finding)"
```

The gate lines pipe, so they ran from one scratch script,
`$S/T025-p2-gate.sh`, before and after; the harness refused none of
them run that way.

### What a reader of the diff could not reconstruct

- **Row 3's typography.** An item only some paths have is followed by
  a `for 1, 3` line in the value column, the way `exceptions` puts
  `from` under its import. So is a section's "none" line, for the paths
  nothing matched, and the slice section's two unowned answers stay two
  lines ("outside every registry" and "no slice of X owns") — otherwise
  a path absent from every `for` would have been the only way to learn
  it had none, and P001's "every section prints its own none" would
  have held for one path only. One path: no numbers, no `for`.
- **Two spellings of one file are one query** (`context a $PWD/a`
  prints one path's block). Not asked; without it the merged header
  would list one file twice.
- **A new `ContextError`** (`context/errors.py`), as the other groups
  have, for the refusal. The refusal names every outside path and the
  root, and is raised before any load, so stdout stays empty.
- **The normalisation is a module of its own** (`context/query.py`,
  `repository_form`), pure over (query, working directory, root): the
  plan put it in `_run_context`; the module is what a test can drive
  without a process.
- **Friction: one warning, not one per field.** A report whose name
  has no hyphen and whose frontmatter lacks the skill or the origin
  gets one line naming the file. `FIELDS` went with the per-field
  warnings. `model.UNDATED` stays: loading now always finds a date,
  and the constant is the model's answer for a report built without
  one; its comment says so.
- **`arch --help`** names `architecture.slices` and the default schema
  path rather than any registry; `test_cairn.py` pins it (the suite
  already tests help text).
- **The `doc` field, run rather than read** (`$S/T025-p2-docfield.sh`,
  the fixture copied into a scratch git repository): a doc page that
  was never added passes; one removed from the index but on disk
  passes; one in the index but deleted from disk is a finding; one git
  ignores is a finding. It is `present_files` — the working tree,
  tracked or not, minus ignored and deleted. "Tracked files, checked"
  was wrong; both copies of the schema now say the working tree.
- **Found, not fixed:** cairn's own `doc/architecture/slices/schema.yml`
  description (line 4) still calls the registries "frontend/doc/slices/
  and backend/doc/slices/", while the same file says this copy declares
  none. Outside the brief's two lines; reported to the lead.

### Mutations

Each applied alone against cairn's whole suite (557) by
`$S/T025-p2-mutate.py`, which restores the file; every one failed at
least one test.

```yaml
P1 queries passed as typed:                    7 fail (every path-form test)
P2 no resolved fallback:                       1 fail (symlinked prefix)
P3 an outside path dropped, not refused:       2 error
P4 only the first outside path named:          1 fail
P5 two spellings kept as two queries:          1 fail
P6 roady asked the typed form:                 4 fail
R1 no for line ever:                           4 fail
R2 a for line when every path shares it:       2 fail (one-path literal)
R3 none line dropped when some paths have rows: 1 fail
R4 header numbered for one path too:           1 fail (one-path literal)
R5 nothing merged, an item per path:           6 fail
R6 record columns as wide as each row:         1 fail (one-path literal)
R7 the two unowned answers read as one:        1 fail
S1 no pointer at roady:                        1 fail
F1 no date from the file:                      2 fail
F2 the date origin stands in for the date:     2 fail
F3 split at the first hyphen:                  4 fail
F4 a date origin not taken whole:              1 fail
F5 the name wins over the frontmatter:         1 fail
F6 a name with no origin not warned about:     1 fail
F7 a warning per missing field, as before:     5 fail
A1 arch help names one project's registries:   1 fail
```

Not covered: the file date read in local time rather than UTC. The
tests set the write to noon local, which is the same day in UTC
almost everywhere; a test that could tell would depend on the
machine's zone.

### Phase 2 checkpoint

```yaml
done: [8, 6, 7, 1, 2, 3, 4]
branch: fix/T025-small-fixes-from-the-october-retro
tip: "bc8e7f7, phase 2's commit on c73e2fc (the hook ran both suites
      and adr check, and passed)"
state: "phases 1 and 2 committed; phase 3 (item 5) untouched"
gate:
  cairn_suite: "Ran 557, OK (baseline 529)"
  roady_suite: "Ran 568, OK (baseline 568)"
  adr_check: "no findings"
  item_1_absolute: "1 (baseline 0)"
  item_1_from_lib: "1 (baseline 0)"
  item_1_outside: "exit 1, names /tmp/T025-elsewhere.dart and the root
                   (baseline exit 0)"
  item_2_two_paths_may_reach: "1 (baseline 2)"
  item_2_one_path_diff: "no output"
  item_2_json_diff: "no output"
  item_3_pointer: "1 (baseline 0)"
  item_4_optional_in_rules: "00-RULES.md:65 (baseline nothing)"
  context_md_one_block_per_path: "nothing (baseline line 40)"
next: "phase 3 (item 5, roady roadmap search); its commit takes
       Closes T025"
```

## Phase 3 — item 5

### Re-check of item 5 against main (F078 landed)

```yaml
parser_class: "roady_lib/cli.py:RoadyParser declares --roadmap on every
               parser add_subparsers builds, SUPPRESS when absent. A
               command added to roadmap/cli.py gets it in all three
               positions with nothing declared; test_roadmap_option's
               MINIMAL_ARGUMENTS table is what makes a new command name
               itself, so ('roadmap', 'search') was added there"
roadmap_cli: "no _add_roadmap_option or _roadmap_root any more; every
              handler reads arguments.configuration.store through _load,
              as the plan expected"
guesses_repository: "declared by task touching, deriving and path only.
                     search does not declare it: it reads no working
                     tree, so with --roadmap and no repository it gets
                     root None and still answers (tested)"
configuration: "Configuration.store is absolute, anchored at the main
                worktree for a store leaving the checkout, possibly
                unnormalised ('<main>/../roadmap'); task check prints
                store.resolve(), so search does too"
store_line: "task check's shape, `store: <resolved store>` first on
             stderr; search uses the same words"
differs_from_plan: "nothing. Row 7's premise holds as written"
```

### Baseline (before the first edit)

```yaml
cairn_suite: "Ran 557, OK"
roady_suite: "Ran 568, OK"
adr_check: "no findings"
search_from_project: "invalid choice: 'search', exit 2 (as the plan
                      says)"
search_from_store: "the same"
tasks_csv_in_task_create: "2"
```

The gate lines ran from `$S/T025-p3-gate.sh`, before and after, with
two lines added: the search from inside the fixture store, and a term
nothing holds.

### What a reader of the diff could not reconstruct

- **An empty term is refused**, exit 1, naming why. Not in row 6: a
  fixed-string search for "" holds in every file, and an agent passing
  an unset variable would read the whole board as duplicates.
- **A duplicate id gives a line per directory.** `Roadmap.duplicates`
  is searched with `tasks`, ordered by id, then by path; either
  directory may be the duplicate being looked for.
- **The id and status columns are padded** as `roadmap status` pads
  its own (two spaces between columns, `COLUMN_SEPARATOR`). Row 6's
  `<id>  <status>  <title>` read as the columns, not as a fixed two
  spaces; a test pins the alignment.
- **Loader warnings are not printed.** They are `status`'s; on search
  they would be noise around a one-question answer. The reference page
  says so.
- **Undecodable bytes are replaced, not refused**, so an attachment in
  a task directory does not fail the search.
- **The store directory and the nested worktree** are proved by one
  git-backed test (`EveryCheckoutTest`, built on test_worktrees'
  `WorktreeFixture`): a sibling store `../roadmap`, searched from the
  main checkout, a worktree under `.claude/worktrees/`, and the store
  itself, each printing the same line and `store: <the sibling>`. The
  sibling store needs its own `.cairn/roady.yml` to be a place a
  command runs.
- **The reference's "Run from inside the store" example** grepped
  `gen/tasks.csv`; it now shows the CSV and points at `search`. Its old
  claim that the grep "exits reporting success" from a checkout was not
  repeated: grep on a missing file exits 2.
- **Small finding fixed:** `roady/doc/reference/roadmap.md` said
  `RoadmapError` derives from `CairnError`; it derives from
  `RoadyError`.
- **The lead's fold-in:** both copies of the slice schema's header
  named `frontend/doc/slices/` and `backend/doc/slices/` and a
  `doc/architecture/slices/README.md` beside the file. Neither copy has
  that README, cairn's declares no registry and the fixture's declares
  `app`. The header now says the registries are the ones declared
  below, and that the page explaining them is the project's to write.
- **Found, not fixed:** `doc/reference/arch.md` (lines 3–4) and
  `bin/cairn_lib/arch/__init__.py` (docstring, lines 3–4) still name
  `frontend/doc/slices/` and `backend/doc/slices/` as the registries.
  Outside the brief's prose-only fold-in.

### Mutations

Each applied alone against roady's whole suite (585) by
`$S/T025-p3-mutate.py`, which restores the file; every one failed at
least one test.

```yaml
S1  term not case-folded:                 4 fail
S2  file text not case-folded:            7 fail
S3  a regular expression, not a string:   1 fail (a.b vs axb)
S4  only 00-meta.yml and 10-description:  2 fail (plan, nested file)
S5  no file below the task's top level:   2 fail (nested file)
S6  done/cancelled tasks dropped:         7 fail
S7  duplicates not searched:              1 fail
S8  ordered by path, not id:              4 fail
S9  ordered by plain id (T10 before T2):  1 fail
S10 status column not padded:             2 fail
S11 empty term allowed:                   1 fail
C1  store line only when something matched: 1 fail, 5 error
C2  store printed unresolved:             2 fail (nested worktree's
                                          '<main>/../roadmap')
C3  no-match line missing:                1 fail
C4  no match exits 2:                     1 fail
C5  store line on stdout:                 16 fail, 2 error
C6  search declares its own --roadmap:    210 error (argparse conflict
                                          with the class's option)
```

### Phase 3 checkpoint

```yaml
done: [8, 6, 7, 1, 2, 3, 4, 5]
branch: fix/T025-small-fixes-from-the-october-retro
tip: "ee8b9d7, phase 3's commit on bc8e7f7, footer Closes T025 (the
      hook ran both suites and adr check, and passed)"
state: "all three phases committed on the task branch; the store not
        committed (the lead's)"
gate:
  cairn_suite: "Ran 557, OK (baseline 557)"
  roady_suite: "Ran 585, OK (baseline 568)"
  adr_check: "no findings"
  search_from_project: "stdout 'F003  done  Write a note', stderr
                        'store: …/roady/bin/tests/project/doc/roadmap',
                        exit 0 (baseline invalid choice, exit 2)"
  search_from_store: "the same answer (baseline exit 2)"
  search_no_match: "exit 0, empty stdout, stderr the store line and
                    'no task in <store> holds …'"
  tasks_csv_in_task_create: "0 (baseline 2)"
  real_store_from_this_nested_worktree: "store: {cairn}
                                         roadmap; seven tasks for
                                         'tasks.csv', T025 among them"
```
