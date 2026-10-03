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

## Context rework

After the phase-2 review, under the lead, on `fix/T025-context-rework`
cut from ee8b9d7. The guard's rework is a separate section.

```yaml
commit: "7e2b828, fix(context): read a relative path from here and
         from the root (the hook ran both suites and adr check)"
baseline: {cairn: "Ran 557, OK", roady: "Ran 585, OK"}
final: {cairn: "Ran 581, OK", roady: "Ran 585, OK", adr_check: "no
        findings"}
```

### What a reader of the diff could not reconstruct

- **Two readings of a relative path (the lead's decision).** From here
  and from the root; the one on disk is meant; both on disk as
  different files is refused naming both; neither, read from here. Two
  refinements: both on disk as **one** file (a link) is that file, not
  a refusal; and the root's reading counts only while it stays inside
  the root — from `lib/`, `../sibling/x` is the root's `sibling/`, not
  a directory beside the root that happens to hold `x`.
- **The refusal cannot ask for a root-relative spelling from a
  subdirectory**: there it is the same string. It asks for an absolute
  path, or for the query from the root. In keepclone, `cd backend &&
  cairn context README.md` (or `CLAUDE.md`, or `doc`) is now refused;
  main answered `backend/README.md`.
- **Another worktree** is judged on the placed path (`root / form`),
  not the typed one, so a symlinked prefix is not mistaken for another
  checkout; the deepest listed worktree holding it must be the root's.
  `git worktree list` is asked on every `context` call (one process;
  `present_files` already requires git).
- **`root.resolve()` dropped from the fallback**: `Configuration.of`
  always resolves the root, so it was a no-op (the reviewer's Q8 has
  nothing left to mutate). The docstring says so.
- **`repository_form` became `place`**, returning the form and the
  rivals; nothing outside the tests used the old name.
- **`for` lines**: a run of three or more is `a–b`, a run of two stays
  two numbers; the list wraps at 68 columns, continuing under its first
  number.
- **`--json`** gets one entry per path given (main's shape); the block
  still prints two spellings of one file once.
- **context.md's section table** named `frontend/doc/slices/` and
  `backend/doc/slices/` as the slice source too; fixed with arch.md and
  `arch/__init__.py`.

### Mutations

Each alone against cairn's whole suite (581) by
`$S/T025-cr-mutate.py`, which restores the file; every one killed.

```yaml
C1 root's reading never taken:            4 fail
C2 neither exists → root's reading:       3 fail
C3 rivals not detected:                   2 fail
C4 one file through a link → rivals:      1 fail
C5 root's reading kept when it climbs:    1 fail
C6 cli does not refuse rivals:            1 fail
W1 no other-worktree refusal:             2 fail
W2 own checkout taken as git's main:      8 fail, 4 error
W3 only absolute paths checked:           1 fail (../ from lib/)
Q2 traps keyed by page:                   1 fail
Q3 tasks keyed by status:                 1 fail
Q4 records keyed by area:                 1 fail
Q6 slices keyed by id:                    1 fail
J1 json deduplicated:                     1 fail
N1 no ranges / N2 a run of two a range:   1 fail each
N3 not wrapped / N4 no hanging indent:    1 fail each
Q5 header numbers left-aligned:           1 fail
Q7 resolve first, lexical second:         2 fail
F8 skill alone silences the warning:      1 fail
F9 warn on every unsplittable name:       1 fail
F10 file date in UTC:                     1 fail (TZ=UTC-14, tzset)
F12 date pattern \d+-\d+-\d+:             1 fail
re-run, the reviewer's others: Q1 1 fail 22 error; Q9 1 error; X1 1;
  X2 5; X3 7; X4 6; X5 4; F11 3
```

### Gate

```yaml
item_1_absolute / from_lib / from_lib_repo_relative: "1 / 1 / 1"
item_1_outside: "exit 1, names the path and the root"
item_2_two_paths_may_reach: "1"
item_2_one_path_vs_snapshot: "same"
item_2_json_vs_main: "same, and `lib lib --json` same as main (2)"
item_3_pointer: "1"
item_4_optional_in_rules: "00-RULES.md:65"
one_path_vs_main: "17 repo-relative fixture paths, all same"
nested_worktree_scratch_repo: "absolute, relative and ../ from lib/:
                               refused, exit 1; the nested worktree's
                               own path answers"
keepclone_from_backend: "backend/src/…/SyncService.kt typed both ways
                         answers backend/sync (was 'outside every
                         registry' typed root-relative)"
thirty_paths_widest_line: "69 (was 120); `for 1–29`"
```

## Search rework

After the phase-3 review, under the lead, on `fix/T025-search-rework`
cut from ee8b9d7. Only `roadmap search`, its docs and `task-create`.

```yaml
commit: "882ff86, fix(roadmap): find a phrase its file wraps, and say
         what search cannot read (the hook ran both suites and adr
         check)"
baseline: {cairn: "Ran 557, OK", roady: "Ran 585, OK"}
final: {cairn: "Ran 557, OK", roady: "Ran 599, OK", adr_check: "no
        findings"}
```

### What a reader of the diff could not reconstruct

- **Whitespace (the lead's decision).** `" ".join(text.split())` on both
  sides, after `lower()`; still a fixed string — `synccursor` does not
  find `sync cursor`, and a test says so.
- **`lower()`, not `casefold()` (the lead's decision).** keepclone's `ß`
  now 42 tasks (was 508), `ﬁ` 5 (was 536), `strasse` 7 (was 8): each
  equal to `grep -rilF` per task directory.
- **Every file of a task is read before any is judged.** `any()` over a
  generator stopped at the first matching file, so an unreadable file
  sorted after it was never read and the search answered; the reference
  now says an unreadable file stops the search, and that is only true
  without the short-circuit. Cost is the no-match search's, which read
  everything already.
- **`os.walk(onerror=…)` keeps rglob's file set**: symlinked
  directories are not descended, and `is_file()` still filters names,
  so a dangling link or a FIFO is passed over, not an error.
- **`.rstrip()` is load-bearing**: the loader turns a missing title
  into `""`, and the line would end in the status padding; kept, with a
  test, as `listing.py` does.
- **Run-from-the-store example** now `roady roadmap overview` on the
  PATH; verified from a copy of the fixture project
  (`$S/T025-sr-store-example.sh`): the old second line exits 127, the
  new one writes `gen/tasks.csv` and prints its header.
- **Skill version stays 2.2**: ee8b9d7 is not on main, so 2.2 has not
  shipped.

### Mutations

Each alone against roady's whole suite (599) by `$S/T025-sr-mutate.py`,
which restores the file; every one killed.

```yaml
1 text not collapsed:                 2 fail
1 term not collapsed:                 1 fail
1 whitespace dropped, not one space:  1 fail
2 walk without onerror:               1 fail
2 back to rglob:                      1 fail
3 lower -> casefold:                  2 fail
3 case not lowered:                   5 fail
4 strict decoding:                    1 error
4 unreadable file skipped:            2 fail
4 reading stops at the first match:   1 fail
4 id not padded:                      1 fail
4 no rstrip:                          1 fail
5 whitespace-only term allowed:       3 fail (subtests)
```

### Gate

```yaml
real_store_misses (read-only --roadmap, $S/T025-sr-misses.py):
  keepclone "resets the sync cursor": "B006 found (grep -i: 0 tasks)"
  keepclone "the sync cursor": "B006 found"
  keepclone "label list": "T011 found, 7 tasks (grep -i: 6)"
  cairn "pre-commit hook": "F069 found, 18 tasks (grep -i: 17)"
dash_term_three_positions: "test, `--` before the term, all exit 0"
reference_example: "`bin/roady roadmap search -- --roadmap` from roady/:
                    14 tasks, exit 0"
help: "`roadmap search --help` names whitespace and `--`"
```

## Guard rework

After the phase-1 review, under the lead, on `fix/T025-guard-rework`
cut from ee8b9d7. Only the guard, `repository.inside` and one line of
`configuration._relative_values`.

```yaml
commit: "51d02a4, fix(guard): judge pkill -f by the shell's own line,
         correct in each worktree (the hook ran both suites and adr
         check)"
baseline: {cairn: "Ran 557, OK", roady: "Ran 585, OK"}
final: {cairn: "Ran 584, OK", roady: "Ran 585, OK", adr_check: "no
        findings"}
timing: "median of 30, ms, through the shebang with UV_OFFLINE=1, from
         this worktree; before / after / after again: pass `ls -l`
         111.0 / 119.7 / 111.7; fvm refusal 112.9 / 124.9 / 114.7;
         pkill refusal 110.9 / 113.2 / 109.6. Minimums 107–111 on every
         run: noise, not cost"
```

### What a reader of the diff could not reconstruct

- **The wrapper read here has a `< /dev/null`** after the quoted call,
  which the brief's shape lacked; a call that redirected its own input
  (`tr … < /proc/$$/cmdline`) went without it. `guard/shell.py` builds
  the line with and without, and with the shell named `/bin/bash`,
  `/usr/bin/bash` and `bash` (six lines; a match on any is a match). A
  real call's `/proc/$$/cmdline`, its session ids replaced, equals one
  of them (`$S/T025-gr-model-check.py`).
- **The wrapper's directories come from the hook's environment**:
  `CLAUDE_CONFIG_DIR` or `$HOME/.claude`, `TMPDIR` or `/tmp`, read in
  `cli.py` and handed in; the snapshot and cwd-file ids are stand-ins of
  the same shape.
- **The bound is per search, 0.2 s**, in `guard/deadline.py` (setitimer
  + SIGALRM, previous handler and remaining timer put back; off the main
  thread it does not bound). A call is searched at most twice — verdict,
  then the correction's check — so the worst case is about 0.4 s per
  pkill. A timeout in the correction's check keeps the proven match and
  drops the correction. The 28-x case: 314 ms end to end (was 18 965).
- **Foreign is wider than the brief's list**, each a reading glibc does
  not share: `(?…)` (`grep -E '(?i)cargo'` matches nothing), a lazy or
  possessive quantifier, and inside a bracket expression a leading `[`,
  a backslash, `[:` `[.` `[=`, or `--` `&&` `~~` `||` — the last two
  sets being every FutureWarning 3.11's `re` raises for a class. The
  warning filter is gone: a foreign pattern is never compiled, and a
  test records warnings across the whole foreign table and finds none.
  `(?i)cargo` and `\d+|cargo` moved from the correctable table to it.
- **`re.DOTALL`**: glibc's `.` matches a newline and a call spans lines.
- **`SelfMatch.compiles` became `verdict`** (`MATCHES`, `UNCOMPILED`,
  `FOREIGN`, `SLOW`); `cli.py` words each doubt. A proven match with no
  correction says "No bracketing of the pattern's letters frees it from
  that line", so the missing "Run instead" has a reason.
- **pkill's signal word**: pkill only, the first word anywhere, any
  case — procps's `signal_option` runs before getopt over all of argv.
- **Long options**: procps-ng 3.3.17's, plus the value-taking ones 4.x
  added (`--cgroup`, `--env`); exact match first, else a unique prefix;
  an ambiguous or unknown one names nothing and takes no value (pkill
  stops with a usage error there).
- **One bracket per top-level branch, then the check; no loop.** An
  alternation inside a group is part of its branch: `cargo (run|test)`
  gets `[c]argo (run|test)`, and `(vite|esbuild)` alone gets no
  correction. guard.md says so.
- **The scanner also drops a backslash-newline** inside double quotes
  (POSIX's fifth). `pkill -f "a\"b"`, refused before for the pattern
  `a\b`, now reads `a"b` and passes: the shell's line holds `a\"b`.
- **`repository._inside` is `inside`**, imported by configuration.py;
  context's rework (7e2b828) touches neither file.
- **Docs**: guard.md's worktree section (renamed, anchor updated), the
  pkill section (the wrapper, its model's edges, the reading, the
  foreign table, the bound, the correction), "What it cannot see"
  (command wrappers such as `timeout 5 pkill -f x`, a harness whose
  wrapper differs, other processes holding the call); toolbox.md and
  README no longer say every refusal carries a command.

### Probes (`$S/T025-gr-probes.json`, before → after)

```yaml
"echo x*28; pkill -f '(x+x+)+y'":   "pass after 18965 ms → deny, slow, 314 ms"
"pkill -f bash":                    "deny, Run instead '[b]ash' → deny, no correction"
"pkill -f '[b]ash' / '[c]laude' / '[e]val' / '^/bin/bash -c source' / '^bash'":
                                    "pass → deny, no correction"
"cargo test && pkill -f \"^cargo\"": "deny → pass"
"pkill -int -f cargo / -cont":      "pass → deny, '[c]argo'"
"pkill -f 'build|test'":            "'[b][u][i][l][d]|[t]est' → '[b]uild|[t]est'"
"pkill -f '\\d+cargo'":             "pass → deny, foreign"
"pkill -f '[[:alpha:]]+'":          "deny as a match → deny, foreign"
"pkill --fu cargo":                 "pass → deny, '[c]argo'"
"pkill --sig KILL -f cargo":        "pattern KILL → pattern cargo"
"pkill -f \"a\\\"b\"":              "deny for 'a\\b' → pass"
"pkill -f '(?i)cargo'":             "deny, '(?i)[c]argo' → deny, foreign"
"flutter test from this nested worktree's frontend/, hook in main":
                                    "Run instead: fvm flutter test"
```

### Mutations

Each alone against cairn's whole suite (584) by `$S/T025-gr-mutate.py`,
which restores the file; every one killed.

```yaml
A1 flutter refusal asks no git (old gating):  1 fail
A2 git asked on every call:                   3 fail
B1 a timeout read as clear:                   2 error
B2 bound five seconds, not 0.2:               1 fail
B3 previous handler not restored:             1 fail
B4 previous timer not restored:               1 fail
C1 judged against the call alone:             6 fail, 7 error
C2 correction checked against the call alone: 9 fail
C3 call not quoted as eval quotes it:         6 fail
C4 one spelling of the shell:                 1 error
C5 no < /dev/null variant:                    1 error
C6 environment not read:                      3 fail
D1 signal names case-sensitive:               5 error
E1 only the first branch bracketed:           1 fail, 2 error
E2 branches split inside groups:              1 fail
F1 nothing foreign:                           11 fail, 6 error
F2 bracket expressions never foreign:         4 fail, 2 error
G1 long options exact only:                   1 fail
G2 an attached value ignored (--signal=KILL): 1 fail
H1 no escapes in double quotes:               2 fail
I1 provider read as a path:                   1 fail
K1 ] first in a class not a member:           1 error
K2 {m,n} not skipped:                         2 fail
K4 -- does not end the options:               1 error
K5 last operand is the pattern:               1 error
K6 single quotes not readable as written:     1 error
K7 -i dropped from the correction check:      1 fail
K8 pgrep worded as pkill:                     1 fail
```

## Context rework, round 2

The maintainer's option C, on `fix/T025-context-rework` after 7e2b828.

```yaml
commit: "052d035, fix(context): read a relative path from here first,
         the root after (the hook ran both suites and adr check)"
rule: "from here when it exists; else the root's (inside the root
       only) when it exists; else from here. Both existing as
       different files: answered from here, with an `also:` note
       under the path in the block (stdout), naming the root's file
       absolute; no refusal, exit 0. One file through a link: no
       note. --json unchanged, no key; context.md says so"
suites: {cairn: "Ran 583, OK", roady: "Ran 585, OK", adr_check: "no
         findings"}
gate: "the phase-2 lines and main comparisons as in the first round,
       all unchanged; nested worktree still refused 3 of 3 ways"
keepclone_from_backend: "`context README.md` answers backend/README.md,
                         with 'also: README.md from the root is
                         …/keepclone/README.md; give an absolute path
                         for that one' (read-only)"
mutations: "11, every one killed ($S/T025-cr2-mutations.txt): root wins
            when both exist; note dropped; note on stderr; one file
            through a link noted; note keyed by the typed path; note
            not wrapped; note not under its number; the answered file
            noted as passed over; and C1, C2, C5 re-run"
not_kept: "`Placed.rivals` and the rivals refusal are gone;
           `Placed.passed_over` holds the root's file; `lines` takes
           the placed queries for the notes"
```

## Context rework, round 3

On `fix/T025-context-rework` after 052d035, under the lead.

```yaml
commit: "07a6d59, fix(context): place a new file by the directory it
         would be written in (the hook ran both suites and adr check)"
rule: "a file existing in either reading: round 2's rule. Neither: the
       same rule asked of each reading's parent directory — from here
       when it exists, else the root's (inside the root), else from
       here. Both there (files, or for a new file their directories)
       and different: from here, with the `also:` note. No note when
       the root's reading holds this one (`.` from lib/); the other
       way round cannot happen with folded paths. Notes deduplicated
       on (form, passed_over), first spelling kept"
suites: {cairn: "583 -> Ran 590, OK", roady: "Ran 585, OK", adr_check:
         "no findings"}
gate: "phase-2 lines unchanged; 17 repo-relative fixture paths, text
       and --json, same as main; lib/notes/ and ./lib differ from main
       only by phase 2's normalised spelling (main: ./lib outside every
       registry). Against 052d035, from lib/: . and ./ lose the note;
       lib/new.dart lib/lib/new.dart -> lib/new.dart; doc/new.md
       lib/doc/new.md -> doc/new.md; new.dart gains a note; every other
       probe same ($S/T025-cr3-vsr2.txt)"
keepclone_from_backend: "backend/src/…/sync/NewThing.kt answers
                         backend/sync (was backend/backend/…, outside
                         every registry); read-only"
mutations: "16, every one killed ($S/T025-cr3-mutations.txt): new file
            judged by itself; root's directory wins; new file never
            noted; no containment check; containment reversed; link
            compared on the readings; judged by the grandparent; N9
            dedupe dropped; dedupe on the typed spelling; R1 R2 R4 R8
            C1 C2 C5 re-run"
open: "a bare new name from a subdirectory (`new.dart` from lib/,
       `NewThing.kt` from keepclone's backend/) is always noted: the
       root's reading's directory is the root, which always exists.
       The choice is unaffected — here's directory is the working
       directory. Left as specified; for the lead"
```

## Context rework, round 4

The lead meant "deepest existing ancestor"; on `fix/T025-context-rework`
after 07a6d59. It replaces round 3's parent-directory rule and settles
round 3's open point.

```yaml
commit: "aa7f913, fix(context): mean the reading more of the path
         exists under (the hook ran both suites and adr check)"
rule: "for a relative path with two readings: under each base, count
       the leading components of the folded path that exist (all =
       the file exists). The larger count is meant; a tie is from
       here. The `also:` note only at a tie >= 1, and not when as far
       as both got is one place (samefile) or when the root's reading
       holds this one; dedupe kept"
suites: {cairn: "590 -> Ran 596, OK", roady: "Ran 585, OK", adr_check:
         "no findings"}
gate: "phase-2 lines unchanged; 37 same against main (one path, json,
       json repeat; 17 paths text and --json); lib/notes/ and ./lib
       differ only by phase 2's normalised spelling, as in round 3"
probes:
  keepclone_backend_read_only:
    README.md: "backend/README.md + note naming the root's README.md"
    backend/src/…/sync/NewThing.kt: "root's; backend/sync"
    backend/src/…/sync/newpkg/NewThing.kt: "root's; backend/sync"
    NewThing.kt: "backend/NewThing.kt, no note"
    src/…/sync/SyncService.kt: "backend/src/…; backend/sync"
  fixture_from_lib:
    lib/new.dart: "lib/new.dart (root's)"
    lib/newdir/x.dart: "lib/newdir/x.dart (root's)"
    new.dart: "lib/new.dart, no note"
    ".": "lib, no note"
mutations: "11 ($S/T025-cr4-mutations.txt, -2.txt): killed — tie to
            the root; count by parent only; note at a tie at nothing;
            only the whole file counts; noted whenever both got
            somewhere; containment dropped (needed a new test: `lib`
            from lib/ beside lib/lib/ — `.` is now a tie at nothing);
            link noted; N9; C1; C5. Survived, equivalent: counting past
            the first gap — a missing component has nothing below it,
            and the folded path has `..` only in front"
```

## Guard rework, round 2

On `fix/T025-guard-rework` after 51d02a4, under the lead; the review's
six points. Only `guard/process_pattern.py`, `cli.py`, `shell.py`, the
guard's tests and guard.md.

```yaml
commit: "f2b88b6, fix(guard): doubt glibc's anchors and limits, and keep
         each rule's refusal (the hook ran both suites and adr check)"
suites: {cairn: "584 -> Ran 597, OK", roady: "Ran 585, OK", adr_check:
         "no findings"}
fixed:
  anchors: "a backslash before < > ` ' is foreign (_GNU_ANCHORS);
            guard.md's foreign table has the row. `pgrep -f '\\<claude'`
            and `pkill -f 'bash\\>'`: deny, foreign, no correction"
  crash: "re.compile's OverflowError and RecursionError read as
          UNCOMPILED; cli._first_refusal runs each rule under its own
          catch (_refusal_by), so `fvm flutter test; pkill -f
          'x{99999999999}'` and the 1200-paren one answer with fvm's"
  stderr: "an unclosed bracket expression is read to the pattern's end:
           `[[`, `x[=--`, `[a--` are foreign, never compiled. Also, not
           in the brief: `_past` skipped a `{` to the next `}` whatever
           it opened, so `x{[[a]` and `x{\\d}` reached re.compile
           (warnings in the fuzz). A `{` is a bound only in a form re
           takes as one, else one character, and `?` after such a `{`
           is not lazy"
  stand_ins: "snapshot id `qqqq0q`, cwd file `e00e`: letters and digits
              both. The cwd id is new on every call (`c65a`, then
              `9615` in this session); guard.md's model edges say a
              pattern aimed at the ids' exact values cannot be judged"
  repeat_limit: "a {m,n} count above 32767 (RE_DUP_MAX) is UNCOMPILED
                 before compiling; the reason now reads 'does not
                 compile here, or pkill and pgrep would reject it (a
                 repeat count above 32767)'"
  pinned: "R1 a dot across a newline of the call; R2 a correction whose
           check times out is dropped (it already was; now tested); R3
           `--ns 1234` is --ns, not ambiguous with --nslist"
fuzz: "$S/T025-r1b-fuzz.py, 20000 per seed, seeds 1 and 2: no crash,
       no warning, slowest 41 / 38 ms. Corrections still killing the
       shell: 1, `a\\-|server` -> `[a]\\-|[s]erver`, matching only the
       real cwd id `c65a-`. Matching only via the wrapper: 3 and 3, all
       aimed at that id (`a\\-`, `claude\\-{,2}[c]`, `()a.[c]`)"
not_fixed: "9 and 5 of the fuzz's FALSE-NEG-CALLTEXT also match the real
            shell ($S/T025-gr2-classify.py): a ^ after, or a $ before,
            something that matched a newline (`claude\\n^`, `$\\n`,
            `a.^b`). glibc holds the anchor at a newline inside a match,
            re without MULTILINE never. Outside the brief; for the lead"
model_check: "this shell's /proc cmdline, ids replaced, equals a model
              line ($S/T025-gr2-model.py)"
timing: "median of 30, ms, through the shebang with UV_OFFLINE=1: pass
         `ls -l` 105.5; fvm refusal 108.5; pkill refusal 105.7 (round 1
         after: 111.7 / 114.7 / 109.6)"
mutations: "18, every one killed ($S/T025-gr2-mutations.txt): N1
            anchors not foreign; N2a re.error only; N2b rules not
            isolated; N3 body cut short; N4 stand-ins all digits (both,
            each) or all letters; N5 no limit, limit + 1, lower count
            only; N6 reason not naming pkill; N7 brace to the next };
            N8 every brace a quantifier; R1; R2 (timed out, and any
            non-match); R3. The review's own set re-run: R4 (signal word
            out for pgrep too) and R8 (unbracketable branch skipped)
            survive, as in the review; not in the brief"
```

## Guard rework, round 3

Round 2's "not fixed", at the lead's word; on `fix/T025-guard-rework`
after f2b88b6.

```yaml
commit: "ef4e08a, fix(guard): doubt a ^ or $ inside its branch, which
         glibc holds at a newline (the hook ran both suites and adr
         check)"
rule: "a ^ after anything that may match a character in its branch, or
       a $ before one, is foreign. A branch inside a group starts where
       the group did; a closed group counts as a character crossed
       (`(.|)^b`), so `()^a` is doubt too. `$` is the same walk over the
       constructs reversed. guard.md's foreign table has the row, the
       FOREIGN reason names it"
suites: {cairn: "597 -> Ran 599, OK", roady: "Ran 585, OK", adr_check:
         "no findings"}
still_judged: "`^bash`, `cwd$`, `^bash|^npm$`, `(^a|^/bin/bash)`,
               `(cwd$|zz$)` match; `^cargo|^npm$`, `^^cargo$$` pass"
fuzz: "seeds 1 and 2, 20000 each: matching the real shell and not
       refused, 2 and 3 (were 11 and 8), every one aimed at the real cwd
       id (`a\\-`, `claude\\-{,2}[c]`, `()a.[c]`); the 5 call-text
       findings left on seed 1 match the real shell nowhere (`^pkill`,
       `'$`); correction still killing the shell: the same one,
       `[a]\\-|[s]erver` on `c65a-`. No crash, no warning; slowest 43 /
       35 ms"
mutations: "8, every one killed ($S/T025-gr3-mutations.txt): ^ rule off;
            $ rule off; rule never asked; | in a group a fresh edge; |
            not restarting the edge; a character not ending the edge; an
            anchor ending it; a closed group keeping it (killed after a
            test for `(.|)^b` and `a$(|.)` was added)"
```

## Final round

The final review's four points, under the lead, on the task branch
after 505285b. Scratch files `$S/T025-z-*`.

```yaml
commit: "b8db7a2, fix(guard): refuse pkill -f ')' and 'x{', and outside
         a repository too (the hook ran both suites and adr check)"
suites: {cairn: "638 -> Ran 645, OK", roady: "Ran 599, OK", adr_check:
         "no findings"}
fixed:
  root_outside: "discover_root runs inside the toolchain rule's own
                 catch (cli._first_refusal). Hook process in /tmp:
                 `pkill -f cargo` and `pkill -f ')'` refused, `fvm
                 flutter test` silent; discover_root raising keeps the
                 pkill refusal ($S/T025-z-isolate.txt). guard.md: silent
                 for the toolchain rule only"
  quoted_paren: "Segment._is_bare compares the word's source span: only
                 a bare ( or ) opens, closes, is dropped from the
                 operands or stands in front. `pkill -f ')'`, `\")\"`,
                 `\\)` read `)` as the pattern (UNCOMPILED: re rejects
                 it, glibc takes it). Not in the brief: _is_prefix too,
                 so `')' cd frontend; fvm flutter test` is refused at the
                 root — bash runs a command named `)`, no cd (found by
                 the differential below); guard.md says so"
  stray_brace: "_glibc_rejects_a_brace (was _past_repeat_limit): a { outside
                a bracket expression that is no _BOUND, or one past
                32767, is UNCOMPILED. The UNCOMPILED reason names it.
                `cargo{?` is now UNCOMPILED (its test renamed: not lazy,
                not foreign)"
  link_tie: "a tie whose reach is one place (samefile) answers the
             root's reading; `test/notes/note_test.dart` from lib/ with
             lib/test -> ../test is that path, app/notes, no note (in a
             temporary git copy of the fixture). Two PlaceTest cases
             that pinned the link's spelling now pin the root's;
             context.md has the row"
oracle: "glibc oracle on 50 brace forms ($S/T025-z-brace.txt): every one
         glibc rejects is UNCOMPILED; x{,} x{,1} x{01} x{0} [{] \\{
         still MATCHES"
fuzz: "reviewer's fuzz, seeds 5/6/7 x 3000 ($S/T025-z-fuzz.txt): `)`
       false negatives 12/16/10 -> 0; MATCHES-but-glibc-rejects
       90/90/74 -> 0; CORRECTION-REJECTED 59/71/54 -> 0; no crash, no
       warning; slowest 4.2 ms. Left: `-0`, `-3` after `--` (one each
       on seeds 6, 7), read as pkill's signal — not in the brief"
differential: "20000 random commands, HEAD vs new, both rules
               ($S/T025-z-differ.txt): 1211 differ, every one holding a
               quoted or escaped parenthesis or an `x{`; the 632 the
               toolchain rule refused and now passes all have a quoted
               or escaped parenthesis as the program ($S/T025-z-passnow.txt)"
mutations: "12, every one killed ($S/T025-z-mutations.txt): root found
            outside the catch; operands, opens, closes, in-front each by
            text; _is_bare by text; stray brace compiled; repeat limit
            dropped; brace check never asked; link tie answered from
            here; samefile on the whole path (errors on a new file);
            link tie noted"
```
