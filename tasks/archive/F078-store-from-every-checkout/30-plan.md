# Plan

## Open to veto

Prepared under a lead with the maintainer away. Each question was closed
with the best-grounded default; veto any of them before `task ready`.

| # | Question | Default taken | Grounds |
| - | -------- | ------------- | ------- |
| 1 | How does a worktree find the main checkout's store? | A **relative** `store` whose path **leaves the checkout** resolves against the **main worktree** — the first record of `git worktree list --porcelain`. One that stays inside the checkout (`doc/roadmap`) stays each worktree's own. Absolute paths are untouched. No git, no repository, or a bare main: resolve against the checkout as today. | Probe: nested worktree printed `<repo>/.claude/worktrees/roadmap`. Every worktree of one repository names the same main first, so the answer is one store for all of them; an in-repo store is a per-branch copy and must not be redirected. Rejected shapes are under Implementation Strategy. |
| 2 | Do the writing commands (`new`, `organize`, `place`, `ready`, `review`, `accept`) honour `--roadmap`? | Yes, as AC 3 says. The flag replaces **only the store**; which repository is worked stays the working directory's. | Overturns `roady/CLAUDE.md` "Writing to a store" and the "takes no `--roadmap`" sentences listed under Files to Modify. The description names the change as intended. |
| 3 | What does `--roadmap` mean, now that there is one? | One meaning everywhere: **the store**. It overrides a configured store and is the fallback where no `roady.yml` is found (that fallback's `root = store.parent` is kept unchanged). The named store's own `.cairn/roady.yml` supplies `identity` and `overview`. | Today it is an override in nine handlers and a fallback in `cli._configuration`, and `roadmap overview` ignored a named store's declared `overview`. One meaning is what makes "every command names the store the same way" true. |
| 4 | Do `skills list/path/install` take it? | Accepted and ignored: they read no records (`reads_records=False`). | AC 3 says every subcommand; a flag refused by three commands is the unevenness being removed. |
| 5 | What does `task check` do inside a store? | Runs the three board rules (tier, duplicate id, milestone) and **skips the path-reference scan**, saying so on stderr. `--install-hook` and `accept` still refuse there. | A store is not a working tree, and scanning the store's own files for path references would be a new rule over a tree nobody has checked yet (plans quote paths). `roady/CLAUDE.md`'s "never name a checkout on your behalf" survives: nothing borrows a checkout. |
| 6 | Where does `task check` print the store it read? | **stderr**, first, as `store: <absolute path>`. stdout is unchanged; a clean board still prints exactly `no findings`. | `doc/reference/task.md`: "stdout stays one finding per line"; two existing tests pin `no findings` exactly. stderr is what an agent's shell and a hook both show. |
| 7 | One optional id, or several? | Zero or more ids, as `task organize` takes them; an id the store does not hold is an error (exit 1), as for `task path`. | Same shape as the one other command filtering by task; costs nothing over one. |
| 8 | cairn has the same defect. In scope? | **No — a follow-up task.** | See "cairn's half" under Analysis. Widening would put cairn's configuration, guard and friction modules into a roady task. |
| 9 | A hook in a linked worktree makes the store sweep ask the **worked** repository's git. In scope? | **Yes — folded in by the lead**, overriding the preparer's follow-up. A git call aimed at the store runs without the hook's `GIT_DIR`, `GIT_WORK_TREE` and `GIT_INDEX_FILE`, and a test reproduces the duplicate id a hook's environment hid. Where this row and Risks or Boundaries disagree, this row wins. | AC 5 asks the hook to pass from a worktree; passing because the wrong repository answered is the "no findings that reads as success" this task ends (F114, F120). The preparer reproduced it. |
| 8a | Where does cairn's half go? | **T025, as an eighth item** (the lead's call). | T025 already works `cairn context` from worktrees (item 1) and touches cairn's configuration. |

## Analysis

### Where the store comes from today

```yaml
roady/bin/roady_lib/configuration.py:
  discover (202):  walks up from the cwd; the nearest roady.yml
                   declaring `store` is the repository. A worktree under
                   .claude/worktrees/<name>/ has its own tracked copy, so
                   the walk stops there — correctly: that worktree is
                   the repository being worked.
  load (238) -> store_of (189) -> _resolve (379):
                   `root / value` — the worktree's own root. Nothing
                   knows about other worktrees.
  for_store (302): standing in a store: absolute, root None.
roady/bin/roady_lib/cli.py:
  _configuration (56): for_directory(cwd); on NoConfiguration only,
                   falls back to --roadmap with root = store.parent
                   (cairn's seam in a repository without roady.yml).
roady/bin/roady_lib/repository.py:
  _worktree_records (585): parses `git worktree list --porcelain`
                   already; worktrees (388) drops the `bare` marker.
```

Probe (scratch repo, store `../roadmap` beside it, worktree `work-sib`
beside it, worktree `.claude/worktrees/x` inside it):

```text
work                     store -> <p>/roadmap     check: no findings, 0
work-sib                 store -> <p>/roadmap     check: no findings, 0
work/.claude/worktrees/x store -> <p>/work/.claude/worktrees/roadmap
                         task path F001 -> No roadmap directory, exit 1
                         commit through a hook running task check -> exit 1
roadmap (the store)      check -> "a store rather than a working tree", exit 1
```

**git's behaviour this rests on.** `git worktree list --porcelain` lists
the main worktree first (documented), from any linked worktree, nested
or sibling, and also under a hook's environment: inside a hook git
exports `GIT_DIR=<main>/.git/worktrees/<name>`, and the listing is still
the same repository's. `git rev-parse --git-common-dir`'s parent was the
other candidate; it is wrong under `--separate-git-dir` and for a bare
repository, and its absolute form needs git 2.31.

**The store itself** is unaffected: standing in it, `discover` returns
it as a store and `for_store` takes it as an absolute path, so there is
nothing relative to anchor. A store nested inside its own repository
(the shipped fixture) resolves to the repository and is inside the
checkout, so rule 1 leaves it per-worktree as today.

**Sibling worktrees** beside the main checkout get the same answer as
today (`<parent>/roadmap` from either). A worktree placed somewhere
unrelated now gets the main checkout's store instead of a directory
beside itself — which is the one-store-per-project rule `README.md`
states.

### `--roadmap`, command by command

Parsed with `build_parser()` for every command, flag in each position:

```text
                       before group  between  after command
roadmap next/status/
  overview/store       ERR           ERR      ok
task path/touching/
  deriving             ERR           ERR      ok
task new/organize/place/check/ready/review/accept
                       ERR           ERR      ERR
skills list/path/install
                       ERR           ERR      ERR
task check F001        "unrecognized arguments: F001", exit 2
```

The description's old table said `task path` "prints the path and still
exits 2 when the flag comes first"; it prints nothing — argparse's
`invalid choice`, exit 2. The description now carries the measured
table. `task ready` and `task review` were missing from it.

The option is declared three times: `roadmap/cli.py:_add_roadmap_option`
(250), `task/cli.py:_add_roadmap_option` (900), and read through two
`_roadmap_root` helpers (`roadmap/cli.py:74`, `task/cli.py:251`) that
bypass `configuration.store`. `roadmap/cli.py:_overview_file` (150)
exists only to reconcile the two.

### `task check` today

`task/cli.py:_run_check` (370): `working_tree()` refuses when `root` is
None; `--install-hook` needs the root; `path_references(root,
present_files(root), tasks_prefix)`; `misplaced`, `store_sweep`
+`conflicts`, `disagreements` read only the store. All four finding
types carry `task_id` (`paths.Reference`, `tiers.Misplacement`,
`ids.Conflict`, `placement.Disagreement`), so filtering by id needs no
new data. `report_findings` (754) prints `no findings` or one line per
finding on stdout, advice on stderr.

From the main checkout, the scan does not descend into a nested
worktree: `git ls-files --others` lists `.claude/worktrees/x/` as one
directory entry, which `present_files` drops. Probed with a path
reference written only inside the nested worktree: main reported
nothing.

### cairn's half (follow-up, not this task)

cairn resolves `roadmap.store` and `friction.store` against the
worktree root the same way (`bin/cairn_lib/configuration.py`, `of`
→ `_resolve`). Probe: from the nested worktree `cairn friction store`
printed `<repo>/.claude/worktrees/friction`. And `cairn context` passes
its own resolution to roady as `--roadmap` (`bin/cairn_lib/provider.py`
134), which overrides roady's — so **the `tasks` section of `cairn
context` stays wrong from a nested worktree after this task lands**,
until the follow-up does. T025 item 6 (`toolchain.pins` against the
session's checkout) is the same family and already owned there.

### The neighbours in the same code

```yaml
T025: adds `roady roadmap search` in roadmap/cli.py — gets --roadmap
      from the parser class; must not declare its own.
F080: adds `roady task start`, changes `_run_accept`/accept.py — gets
      --roadmap for free; F078 does not touch accept's logic.
F077: changes the report_* functions of the writing commands — F078
      touches none of them; `report_findings` is check's, not a write.
```

## Implementation Strategy

### A. One anchor for a store outside the checkout

- `repository.py`: `main_worktree(root) -> Path | None` — the first
  record of `_worktree_records(root)`; `None` when that record is
  `bare`. Raises `RoadyError` like every reader there.
- `configuration.py`: `store_of` resolves a relative value against
  `root`; when the lexically normalised result is **not under `root`**,
  it resolves the value against `main_worktree(root)` instead. git is
  asked **only** in that case, so in-repo stores and absolute paths need
  no git, and the configuration tests that run without git are
  untouched. A `RoadyError` there (no git, not a repository) or a bare
  main means "this checkout is its own anchor": resolve against `root`,
  as today. Not a silent failure — there is no other checkout to point
  at.
- `Configuration.root` is never derived from the main worktree.
- Docstrings: `configuration.py`'s opening (the "working directory is
  the only thing that says which repository" paragraph gains: the store
  is not a repository, and one outside the checkout is anchored at the
  main worktree so every worktree names one store).

Rejected:

```yaml
every relative store against main:  redirects an in-repo store to main's
                                    branch copy — wrong for every worktree
                                    on another branch
keep walking up past the worktree:  only works when nested; makes the main
                                    checkout the repository; breaks
                                    "nearest wins"
use it if it exists, else main:     inference from what happens to exist;
                                    wrong for a store not yet created
git rev-parse --git-common-dir/..:  wrong for --separate-git-dir and bare;
                                    --path-format needs git 2.31
absolute path, symlink, env var:    machine-specific state in a tracked
                                    file — the workaround being removed
```

### B. One `--roadmap`, declared once, inherited by every parser

- `cli.py`: a small `argparse.ArgumentParser` subclass that declares
  `--roadmap` (`type=Path`, `default=argparse.SUPPRESS`, one help text)
  in its constructor; `build_parser` builds the top-level parser from
  it. `add_subparsers` defaults `parser_class` to the parent's type, so
  every group parser and every command parser — including T025's and
  F080's — is the same class and declares it, in all three positions.
  `SUPPRESS` is what stops a command parser's default from overwriting a
  value given before the group (probed on Python 3.10: before, between,
  after and twice all parse; the last one given wins).
- `cli._configuration`: discover as today. When `--roadmap` is present,
  rebuild the configuration with the named store (absolute, resolved
  from the cwd), its own `store_configuration`, and the **discovered
  root** — `None` when standing in a store. The `NoConfiguration`
  fallback is kept as it is.
- Delete both `_add_roadmap_option` and both `_roadmap_root`; every
  handler reads `arguments.configuration.store`. `_overview_file`
  collapses to `configuration.overview`; `_run_store` prints
  `configuration.store.resolve()`.
- Module docstrings of `roadmap/cli.py` (the "sharing ... the
  `--roadmap` option" sentence) and `task/cli.py` ("No command here
  takes `--roadmap` ...") are rewritten to say the flag is the entry
  point's.

Rejected: an `_add_roadmap_option` call on each of seventeen parsers
(the next command forgets it — two are queued); walking the finished
tree through `parser._actions` (private; `test_toolbox.py` already
apologises for reading it); `parents=[...]` on every `add_parser` (the
same forgetting); rewriting `argv` before parsing (invisible to
`--help`).

### C. `task check`: ids, the store it read, and the store as a place

- `_add_check_command`: positional `id`, `nargs="*"`, as `organize`.
- `_run_check`:
  1. print `store: <configuration.store, absolute>` on stderr first;
  2. `--install-hook` keeps `working_tree(configuration, "check")`, and
     is refused with an id (exit 1, message names both);
  3. each named id is looked up through `_task` (unknown → `TaskError`,
     exit 1, before anything is reported);
  4. path references: when `root` is None, skip the scan and say on
     stderr that path references were not scanned because the
     directory is a store, not a working tree;
  5. the other three halves as today;
  6. with ids, keep only findings whose `task_id` is one of them, then
     `report_findings` unchanged — exit 0 or 2 follows from what is
     left.
- `working_tree()` keeps its message; its docstring and the store
  paragraph in `roady/CLAUDE.md` say `accept` (and `check
  --install-hook`) are what refuse now.

### D. Documents that become false

Rewritten in the same pass, each sentence where it already stands (see
Files to Modify). No new page.

## Files to Modify

```yaml
roady/bin/roady_lib/repository.py:      main_worktree()
roady/bin/roady_lib/configuration.py:   store_of anchors an escaping
                                        relative store; docstring
roady/bin/roady_lib/cli.py:             the parser class; _configuration
                                        honours --roadmap everywhere;
                                        docstring
roady/bin/roady_lib/roadmap/cli.py:     drop _add_roadmap_option,
                                        _roadmap_root; _overview_file;
                                        docstring
roady/bin/roady_lib/task/cli.py:        drop _add_roadmap_option,
                                        _roadmap_root; check takes ids,
                                        prints its store, runs in a
                                        store; docstrings
roady/bin/roady:                        usage block (--roadmap anywhere,
                                        task check [ID ...])
roady/bin/tests/test_configuration.py:  anchor tests (git-backed class)
roady/bin/tests/test_task.py:           FromInsideTheStoreTest's check
                                        tests change; new nested-worktree
                                        and check-by-id tests
roady/bin/tests/test_cli.py or a new test module: the flag in every
                                        position, across the parser tree
roady/CLAUDE.md:                        "What roady must never assume"
                                        (store bullet: only accept
                                        refuses), "Writing to a store"
                                        (the flag is taken; what it
                                        replaces), store-outside-checkout
                                        anchor
roady/README.md:                        path resolution (97: "A path is
                                        relative to the file's own
                                        directory"), the --roadmap
                                        paragraph (105), "Two commands read a
                                        working tree, and they refuse",
                                        Tests paragraph (274)
roady/doc/reference/task.md:            167, 202, 350, 451, 588, 724-745,
                                        1083; the check section (ids,
                                        store line, from a store)
roady/doc/reference/roadmap.md:         18, 463 ("as everywhere else in
                                        the group"), the store section
                                        (any worktree)
roady/doc/toolbox.md:                   task check row (an id example);
                                        roadmap store row ("task check
                                        and task accept are the two that
                                        refuse there")
doc/reference/adr.md:                   line 25-26, "the same reason
                                        roady's writing commands take no
                                        --roadmap" — false after this
```

## Task Checklist

1. Baseline: run both suites and the gate's grep lines; record the
   output in `40-log.md`.
2. `main_worktree` and its tests.
3. The anchor in `store_of` and its tests, including the boundary cases
   (in-repo store, absolute store, no git).
4. The parser class and `_configuration`; delete the per-group options
   and `_roadmap_root`; the flag-position tests.
5. `task check`: ids, store line, store as a place; rewrite the
   `FromInsideTheStoreTest` check tests that assert the old refusal.
6. Documents (D), then the toolbox test.
7. The gate.

### What the tests have to prove

Fixture repositories in temporary directories only — never this
repository, and no worktree added to it. Each line is a claim; the
mechanism and the mutation that shows it can fail are the executor's.

```yaml
store finding:
  - from a worktree under <main>/.claude/worktrees/<name>/, `roadmap
    store` prints the same store as the main checkout
  - a worktree placed outside the main checkout's parent resolves the
    store against the main checkout, not beside itself
  - a store declared inside the checkout resolves to the nested
    worktree's own copy, not the main checkout's
  - outside any git repository, `../roadmap` resolves against the
    checkout as before, with no error
  - from the nested worktree, `task check` finds a path reference
    written only in that worktree, and the main checkout does not
  - a commit made in the nested worktree through a pre-commit hook that
    runs `roady task check` lands
the flag:
  - every command in the parser tree — walked, so a command added later
    is covered — parses `--roadmap` before the group, between group and
    command, and after the command
  - `--roadmap` before the group is the store a command reads, over the
    one the configuration names
  - a writing command given `--roadmap` writes the named store and
    leaves the configured one untouched
  - `skills` commands given `--roadmap` answer as without it
  - the seam: `task touching|deriving ... --json --roadmap <store>` in a
    repository without roady.yml answers as before (existing tests,
    unchanged)
task check:
  - from the store, a clean board exits 0 and a misplaced task is
    reported with exit 2
  - from the store, stderr says the path-reference scan did not run
  - the absolute store is on stderr, from a checkout and from the store;
    stdout of a clean board is exactly `no findings`
  - with an id, only that task's findings are printed and decide the
    exit code: another task's finding standing alone exits 0
  - an id the store does not hold exits 1 and names it
  - `--install-hook` still refuses in a store, and with an id
```

## Boundaries

- **`configuration.discover` is unchanged**: nearest repository wins,
  a store is the fallback, a directory is a store because it says so.
- **`Configuration.root` is always the working directory's checkout**
  (or None in a store). The main worktree anchors the *store* and
  nothing else — `roady/CLAUDE.md`'s "the working directory is the only
  thing that says which repository" holds as written.
- **The `NoConfiguration` fallback** in `cli._configuration` keeps
  `root = store.parent`: it is cairn's seam, and changing what root it
  infers is not this task.
- **`--roadmap` after the subcommand keeps working byte for byte** —
  `bin/cairn_lib/provider.py` passes it there. Do not touch
  `provider.py`, and do not change the JSON of `task touching` /
  `task deriving` (pinned in `test_touching.py`, `test_deriving.py`).
- **`report_findings` stdout is unchanged**; `no findings` stays
  exactly that.
- **`task accept` still refuses in a store**, with the same message.
- **Not F077's, F080's or T025's**: no change to `report_status_change`,
  `report_commit`, `report_transition`, `report_landing`,
  `report_placement`, `report_allocation`, `_run_accept`, `accept.py`,
  `landing.py`, `transition.py`; no new subcommand.
- **No change to git's environment handling** in `repository.py`
  (`_git_output`, `_git_status`) — open-to-veto 9.
- **cairn's configuration is untouched** (`roadmap.store`,
  `friction.store`, `toolchain.pins`) — open-to-veto 8.
- No new dependency: git is already required for the commands that ask
  it, and the anchor asks it only when a store leaves the checkout.

## Definition of done

The executor records the baseline of each line before the first edit.

```sh
cd roady && python3 -m unittest discover -s bin/tests     # all green
python3 -m unittest discover -s bin/tests                 # cairn's: green
grep -rn "_add_roadmap_option\|_roadmap_root" roady/bin/roady_lib
                                                          # nothing
grep -rn -- '"--roadmap"' roady/bin/roady_lib             # one line, in cli.py
grep -rnE 'takes? no .--roadmap' roady/CLAUDE.md roady/README.md roady/doc
                                                          # nothing
grep -n "writing commands take" doc/reference/adr.md      # nothing
grep -n "No command here takes" roady/bin/roady_lib/task/cli.py
                                                          # nothing
grep -n "def main_worktree" roady/bin/roady_lib/repository.py
                                                          # one line
cd roady/bin/tests/project \
    && ../../roady --roadmap doc/roadmap task check F001; echo $?
    # stderr names .../project/doc/roadmap; exit 0
    # (baseline: invalid choice, 2)
cd roady/bin/tests/project && ../../roady task --roadmap doc/roadmap path F001
    # prints F001's directory (baseline: invalid choice, 2)
```

## Risks

- **A hook in a linked worktree reads the wrong git for the sweep.**
  git exports `GIT_DIR=<main>/.git/worktrees/<name>` to a hook, and
  `_git_output` inherits it, so `store_sweep`'s `git -C <store> ...` is
  answered by the worked repository. Probed: a duplicate id on a store
  branch is reported from a sibling worktree's shell (exit 2) and
  missed with the hook's `GIT_DIR` set (`no findings`, 0). Pre-existing,
  sibling and nested alike; AC 5 passes regardless. A test that commits
  through a real hook must not be read as proving the duplicate half
  under a hook. Follow-up task.
- **Worktree placed away from the main checkout** now resolves to the
  main checkout's store rather than one beside itself. Correct by the
  one-store rule; would surprise a setup that kept a second store per
  location. What shows it: `roadmap store` from that worktree.
- **A nested worktree on a branch without `.cairn/roady.yml`** walks up
  into the main checkout's file and works on the main checkout.
  Pre-existing, unchanged; not this task.
- **`cairn context` from a nested worktree** keeps passing a wrong
  `--roadmap` until cairn's follow-up lands; its `tasks` section warns
  rather than fails.
- **argparse version drift**: the inheritance relies on
  `add_subparsers` defaulting `parser_class` to the parent's type and on
  `SUPPRESS` defaults; the parser-tree test is what shows a break.
- **One extra git call** per command when the store leaves the checkout
  (`git worktree list`, a few ms).
