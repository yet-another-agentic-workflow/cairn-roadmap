# Plan

## Open to veto

Prepared under a lead with the maintainer away. Each question was closed
with the best-grounded default; veto any of them before `task ready`.
Items are the description's numbers.

| # | Question | Default taken | Grounds |
| - | -------- | ------------- | ------- |
| 1 | Item 1: what does `context` do with a path outside the checkout? | **Refuse**, exit 1, naming every such path and the checkout it was run in; nothing else is printed. | The friction is a confident wrong answer. A refusal needs no new JSON field and no new rendering branch; a per-path "outside" line would need both. |
| 2 | Item 1: which form does the answer print? | The **repository-relative** form, in the block header and in the JSON `path`; it is also what roady's `task touching` is asked and keyed by. | The answer is about that path; two spellings of one file must give byte-identical answers, which the AC asks. |
| 3 | Item 2: what is "printed once"? | **One block for all queried paths.** Each slice (with its reach and exceptions), record, trap, task and read-next page is printed once. An item that applies to some of the paths but not all names them by their number in the block's header list. One queried path prints exactly what it prints today. `--json` is unchanged. | Rejected: grouping paths with identical answers (F086: traps differ per file, so nothing collapses); one block per slice (a record binding two slices prints twice, which is the repetition). |
| 4 | Item 3: what does the pointer say, and when? | On **every** unknown name, after today's list: that work-record skills ship with roady, and `roady skills path <the name given>`. Exit stays 1. cairn neither lists nor checks roady's skills. | Lead's decision: the tools do not import or mirror each other. |
| 5 | Item 4: how are skill, origin and date read when the frontmatter does not say? | From the stem: a trailing `YYYY-MM-DD` is the origin; otherwise the origin is what follows the **last** hyphen. The skill is what precedes it. The date is the file's modification date, local, `YYYY-MM-DD`. A field the frontmatter does carry wins. Warnings stay only for what could not be read: a frontmatter that will not parse or is not a mapping, and a stem with no hyphen when the frontmatter lacks skill or origin. | All 342 names in keepclone's inbox and every name in cairn's split this way, `device-check-e6a87a6` included. An appended report sorts by its last write, which is the content a pass has not read. |
| 6 | Item 5: what does `roadmap search` match, and print? | One term, a **fixed string, case-insensitive**; a phrase is quoted. Every file of every task in **all three tiers**. stdout: `<id>  <status>  <title>`, one line per task, by id. stderr, first: `store: <absolute store>`. No match: exit 0, empty stdout, a stderr line saying no task in that store holds the term. | The status column tells a done duplicate from a live one. `store:` on stderr is F078's shape for `task check` (its row 6). An empty answer is an answer, as for `friction list`. |
| 7 | Item 5: how does it meet F078? | `depends_on: [F078]`. `search` declares no `--roadmap`; the parser class F078 adds gives it one. The plan is **re-checked against main after F078 lands**, before execution starts. | Lead's decision. Without F078 the command would need its own flag, which F078 then deletes. |
| 8 | Item 6: what is "any checkout of the repository the hook belongs to"? | Every worktree `git worktree list --porcelain` names, asked from the hook's root: the main one, siblings, ones nested under `.claude/worktrees/`, and ones made in a scratchpad. Not a separate clone. A directory's checkout is the **deepest** listed worktree holding it. | F122 hit it in a nested worktree and a scratchpad one; both are listed. A clone is another repository to git, and nothing here could tell it from an unrelated one. |
| 9 | Item 6: whose pins apply in another checkout? | The **hook's own** declared `toolchain.pins`, placed at the same relative position in that checkout. That checkout's `.cairn/cairn.yml` is not read. | Every worktree of one repository declares the same pins unless a branch is moving them. Reading a second file per refused call buys that one case. |
| 10 | Item 6: when is git asked, and what if it fails? | **Only** when an `fvm` call would otherwise be refused. A failed or unreadable listing means "this checkout only", which is today's answer: still a refusal, **never silence**. | The guard runs before every Bash call, and "the common case costs one exit" (`guard/cli.py`). Falling silent on a git error would let fvm through in every other directory. |
| 11 | Item 7: exactly what is refused? | `pkill` or `pgrep` with `-f`/`--full` (alone or inside a group of short options) whose pattern, read as a regular expression (Python `re` stands in for POSIX ERE), **matches the call's own command text**. A pattern that will not compile is refused (doubt). The correction is the call as written with the first literal alphanumeric of the pattern bracketed, `"[c]argo test"`, and it passes the guard. | Rejected: refusing every `-f` (the bracket form is the fix, and it would be refused too); refusing `pkill` without `-f` (it matches process names, and the shell's is `bash`). `-x` is not special-cased: over-refusing costs one retry. |
| 12 | Item 8: which keys follow F078's rule? | **Every relative path** cairn reads, not only the two stores: one rule in `_resolve`. In practice only `roadmap.store` and `friction.store` leave a checkout. | "Check every cairn path that is configured relative" (lead). A path that leaves the checkout is shared by meaning, whatever the key. |
| 13 | Item 8: what does "leaves the checkout" measure against? | The **worktree that holds the root** (the deepest listed one), and the anchor is the **same relative position** in the main worktree. With `.cairn/` at the worktree top — every project today — this is F078's rule exactly. | F078 measures against the root and anchors at the main worktree's top. For a configuration below the top, `../roadmap` from `<top>/sub` would leave the root, stay inside the checkout, and still be re-anchored at `<main>/../roadmap`, even from the main checkout. Raised with the lead; cairn takes the shape that leaves such a project unchanged. |
| 14 | Item 8: does the guard anchor its configuration? | **No.** It reads only `toolchain.pins`, which stay inside the checkout, and must not ask git on a call it passes. | Same grounds as row 10. |
| 15 | Size | One task, executed in **three phases** (see Size and phases), each ending green. Scores: `ease` 6 → 4 (eight items across two tools), `ICE` 216. | The lead asked for a statement, not a split. |

## Analysis

### Item 1 and 2: `cairn context`

```yaml
bin/cairn_lib/context/cli.py:
  _run_context (72): hands arguments.path straight to roady
                     (provider.touching) and to answer(); nothing
                     relates a query to the working directory or the
                     root.
bin/cairn_lib/context/answer.py:
  answer (62): a glob question per record, slice and trap, all
               repo-relative. An absolute path or one relative to a
               subdirectory matches nothing, and _unowned (rendering.py)
               then prints "outside every registry".
bin/cairn_lib/context/rendering.py:
  lines (39): one block per Answer, everything repeated per path.
  payload (60): one entry per path; this is the JSON contract and does
                not change.
bin/cairn_lib/configuration.py:
  Configuration.relative (150): a path as the repository names it;
                the natural neighbour for "a query as the repository
                names it".
```

Probe, `bin/tests/project`: the absolute path and `cd lib && …
notes/note.dart` both print `outside every registry`; the
repo-relative form prints `app/notes`, ADR-0001, a trap and F001.
`context lib/notes/note.dart lib/notes` prints two identical blocks.

### Item 3: `cairn skills path`

`skills/catalog.py:find` (75) raises `SkillError("no skill named …;
this one ships …")`; `skills/cli.py:_run_path` prints it via the entry
point, exit 1. The plugin ships both `skills/` and `roady/skills/`
(`.claude-plugin/plugin.json`), which is why a roady skill is typed as
`/cairn:task-prepare`.

### Item 4: the friction reader

`friction/loading.py:_load_report` (91) warns once per missing field
(`FIELDS`, three per report without frontmatter) and leaves `skill`,
`origin`, `date` empty; `model.Report.order` sorts an empty date last.
`doc/friction/00-RULES.md` (§ the report, line 45–63) shows the
frontmatter as the format; `doc/reference/friction.md` (66) lists "a
report with no frontmatter or a missing field" among the warnings.

### Item 5: duplicate search

`roady/skills/task-create.md` § 1 greps `roadmap status` titles, then
`gen/tasks.csv`. `roady/doc/reference/roadmap.md` (474) shows the same
grep. `roadmap/model.py:Task` carries `id`, `status`, `title` and
`path` (the task directory relative to the store); `load_roadmap` reads
all three tiers. F078 rewrites `roadmap/cli.py` (drops
`_add_roadmap_option` and `_roadmap_root`, every handler reads
`arguments.configuration.store`) and adds the parser class in
`roady_lib/cli.py`.

### Items 6 and 7: the guard

```yaml
bin/cairn_lib/guard/cli.py:
  _run_bash (65): root = discover_root(Path.cwd()) — the hook's own
                  checkout; pins = _pins(root) = load(root).toolchain_pins,
                  absolute under that root; any exception → silence,
                  exit 0.
bin/cairn_lib/guard/command.py:
  inspect (171): pure over (command, cwd, root, pins). _pin_holding
                 compares the effective directory against those
                 absolute pins only, so <other worktree>/frontend sits
                 in none; _target falls back to pins[0], which is the
                 hook's tree — the correction F122 saw.
  _named (406):  names a directory relative to root, absolute
                 otherwise.
  Segment.program/operands: the first word decides; pkill/pgrep are
                 "not this guard's business" today.
bin/tests/test_guard.py:
  the table tests call inspect with ROOT=/repo; CommandTest drives
  main(["guard","bash"]) from the runner's cwd.
```

`git worktree list --porcelain` takes about 2 ms here; the guard
process about 95 ms.

### Item 8: relative paths from a nested worktree

`configuration.py:_resolve` (325) is `root / value`; `Configuration.of`
is pure, `load` reads the file. `friction/loading.py:store_of` resolves
`..`; `provider.py:_asked` (134) passes `configuration.roadmap_store` as
`--roadmap`, which after F078 overrides roady's own (correct) answer. A
`.claude/worktrees/<name>/` worktree carries its own tracked
`.cairn/cairn.yml`, so `discover_root` correctly stops there. Probe:
`cairn friction store` from this repository's nested worktree printed
`<repo>/.claude/worktrees/friction`.

`bin/cairn_lib/repository.py` asks git one question today
(`present_files`); its docstring says so. roady has the listing parser
(`roady_lib/repository.py:_worktree_records`), which cairn may not
import.

### Rules on the paths the plan names

`bin/cairn adr for` binds P001 to all of them and P003 to the guard.
`bin/cairn context` cannot answer in this repository (`doc/architecture/
slices/schema.yml declares no registries`, exit 1), so `adr for` and the
CLAUDE.md files are what was checked. No ADR exists; nothing contradicts
P001 or P003.

## Implementation Strategy

One shared helper first, because items 6 and 8 ask the same thing.

### A. One git question, two users (items 6, 8)

`repository.py` gains the worktree listing: every worktree path, the
main one first, and whether the main one is bare. One call site for
`git worktree list` in cairn. A second helper maps a directory to its
counterpart in another checkout: given the worktree holding `root`
(deepest listed one containing it), `root`'s relative position there,
applied to another worktree. Both items use that mapping.

### B. Item 8: the anchor

- `configuration.py`: split reading the file from resolving it, so that
  `load(root)` = read, anchor, `Configuration.of(root, document,
  anchor)`. `anchor` is the main worktree's counterpart of `root`, or
  None. `of` stays pure: with no anchor it resolves as today.
- `load` asks `repository` for the anchor **only** when a declared
  relative value lexically leaves `root`. A git failure, no repository,
  a bare main, or a root no listed worktree holds: no anchor.
- `_resolve`: a relative value whose lexical result leaves the worktree
  holding `root` resolves against the anchor; one that stays inside it
  (even if it leaves `root`) stays as today. Absolute and `~` paths are
  untouched.
- `Configuration.root` is never the anchor.
- The guard reads its pins without the anchor (row 14).
- Docstrings: `configuration.py` (the "working directory" paragraph and
  `friction.store`'s: the inbox is one per project, so a path leaving
  the checkout is anchored at the main worktree) and `repository.py`
  (two questions now).

### C. Item 6: fvm in every checkout

- `command.inspect` gains the checkouts as an argument (default: the
  root alone) and stays pure. For a directory, the checkout is the
  deepest one holding it; its pins are the hook's pins mapped there
  (A). Passing, refusing, `_named` and `_target` all work against that
  checkout, so a refusal in another worktree names its pins as that
  worktree names them, and the correction reaches its pin. A directory
  in none of them, or unknown, is handled as today.
- `cli._run_bash`: inspect with the root alone; only if that yields an
  `fvm` refusal, ask `repository` for the worktrees and inspect again.
  A `CairnError` there keeps the first answer.
- Nothing else in `_run_bash`'s failure handling changes.

### D. Item 7: a pattern that matches its own shell

- A new module beside `command.py`, one concern: a `pkill`/`pgrep -f`
  whose pattern matches the command line it is written in. It reuses
  `segments` and `Word` and returns its own violation type; `command.py`
  stays the toolchain's.
- Finding the pattern means skipping options and the values of options
  that take one (`-u user`, `-t tty`, `--signal X`, `-SIGNAL`, …); the
  executor reads `man pgrep` for the list.
- `cli.py` asks both rules and renders the reason for whichever fired,
  first in command order; one refusal per call as today. The reason
  says the shell running the call holds the pattern and would be
  matched; the correction is row 11's.
- `guard/__init__.py` docstring, the `guard bash` help text and the
  toolbox row widen from "the Flutter toolchain" to both rules.

### E. Items 1 and 2: `context`

- `_run_context` turns each query into its repository-relative form
  against `Path.cwd()` and the root before anything else, and refuses
  the ones outside the checkout (row 1). Lexical normalisation first;
  only when that lands outside, try the resolved path (a symlinked
  prefix). The normalised queries are what `answer`, `touching` and the
  JSON see.
- `rendering.lines` builds one block (row 3). `answer.py` and `payload`
  do not change.
- `doc/reference/context.md` "One block per queried path" and its
  example become the new shape, with a two-path example; the toolbox
  row says any path form is accepted.

### F. Item 3

`find`'s message gains the pointer (row 4). `doc/reference/skills.md`
§ skills path shows it.

### G. Item 4

`_load_report` fills each missing field from the stem or the file date
(row 5) and warns only per row 5. `00-RULES.md` says the frontmatter is
optional and the name carries skill and origin; `doc/reference/
friction.md` (66) is corrected.

### H. Item 5 (after F078 is on main)

- New module `roady_lib/roadmap/search.py`: which tasks' files hold a
  term; it takes the loaded roadmap and the term and reads files under
  each task's directory. No printing.
- `roadmap/cli.py`: `_add_search_command` and its handler; no
  `--roadmap` of its own.
- `roady/bin/roady` usage block, `roady/doc/reference/roadmap.md` (a
  `roadmap search` section; the table at 11–14; the grep at 474),
  `roady/doc/toolbox.md` (a row; `test_toolbox.py` requires it),
  `roady/skills/task-create.md` § 1 (search replaces the CSV grep; minor
  version bump).

## Files to Modify

```yaml
bin/cairn_lib/repository.py:        worktree listing; counterpart
                                    mapping; docstring
bin/cairn_lib/configuration.py:     read/anchor/of split; _resolve
                                    anchors; docstrings
bin/cairn_lib/guard/command.py:     inspect takes checkouts; per-checkout
                                    pins, naming and target
bin/cairn_lib/guard/<new module>.py: the self-matching pattern rule
bin/cairn_lib/guard/cli.py:         both rules; lazy worktree listing;
                                    unanchored pins; help text
bin/cairn_lib/guard/__init__.py:    docstring, exports
bin/cairn_lib/context/cli.py:       query normalisation and refusal
bin/cairn_lib/context/rendering.py: one block, items once
bin/cairn_lib/skills/catalog.py:    the pointer in find's message
bin/cairn_lib/friction/loading.py:  fields from the name and the file
bin/cairn:                          usage block if a line changes
bin/tests/test_repository.py:       worktree listing (git-backed)
bin/tests/test_configuration.py:    anchor tests (git-backed class)
bin/tests/test_guard.py:            table tests for checkouts and the
                                    pattern rule; git-backed end-to-end
bin/tests/test_context.py:          path forms; one block; existing
                                    several-paths test rewritten
bin/tests/test_skills.py:           the pointer
bin/tests/test_friction.py:         reports without frontmatter
doc/reference/context.md, guard.md, friction.md, skills.md
doc/friction/00-RULES.md
doc/toolbox.md:                     guard, context rows
README.md:                          "A path is relative to the
                                    repository root" (139) gains the
                                    anchor
roady/bin/roady_lib/roadmap/search.py (new), roadmap/cli.py
roady/bin/roady
roady/bin/tests/test_search.py (new) or test_cli.py
roady/doc/reference/roadmap.md, roady/doc/toolbox.md
roady/skills/task-create.md
```

## Size and phases

The whole is about 150–190k tokens for one executor: two tools, ~4,000
lines to read, three test modules to extend with git-backed fixtures.
That is at the edge. Proposed, not split: three phases on the one task
branch, each ending with both suites green and a checkpoint in
`40-log.md` naming what is done, so a fresh executor can take the next
phase.

```yaml
phase_1: [8, 6, 7]   # repository + configuration + guard; shares A
phase_2: [1, 2, 3, 4] # context, skills, friction
phase_3: [5]          # roady; only once F078 is on main
```

## Task Checklist

1. Re-check this plan against main once F078 has landed (roady's
   parser class, `roadmap/cli.py`, F078's `main_worktree` and whether
   it took row 13's shape); record differences in `40-log.md`.
2. Baseline: both suites, every gate line below, and the single-path
   snapshot (gate); record in `40-log.md`.
3. Phase 1: A, then B with its tests, then C, then D, then guard docs
   and toolbox row.
4. Phase 2: E with its tests and docs; F; G.
5. Phase 3: H.
6. The gate.

### What the tests have to prove

Fixture projects only: `bin/tests/project`, `roady/bin/tests/project`,
or a repository built in a temporary directory. Never this repository,
and no worktree added to it. Each line is a claim; the mechanism and
the mutation that shows it can fail are the executor's.

```yaml
item_8:
  - from a worktree under <main>/.claude/worktrees/<name>/, `friction
    store` prints the main checkout's store
  - from there, the configuration's roadmap store is the main
    checkout's, which is what context hands its provider
  - a sibling worktree answers as it does today
  - a path declared inside the checkout resolves to the nested
    worktree's own copy
  - an absolute path is untouched
  - outside any git repository, '../x' resolves as before, without error
  - a configuration below the worktree top keeps '../x' inside the
    checkout when it stays there (row 13)
item_6:
  - fvm in a pin of a sibling worktree passes; so does one in a nested
    worktree and one in a worktree outside the main checkout's parent
  - fvm at another worktree's root is refused; the refusal names that
    worktree's pins as it names them, and the correction reaches its
    pin from the call's directory
  - a directory in no listed worktree, and an unknown one, are refused
    as today
  - in a directory that is not a git repository the guard answers
    exactly as today: own pin passes, elsewhere refused — not silent
  - a nested worktree's directory is judged by the nested checkout,
    not by the main one that also contains it
  - every existing table test passes unchanged
item_7:
  - pkill -f and pgrep -f with a pattern found in the command line are
    refused, with -f alone, combined (-af) and as --full, and after an
    option that takes a value
  - the correction passes the guard, and its pattern matches what the
    original matched
  - the bracketed form, pkill without -f, and a mention (grep pkill,
    echo "pkill -f x") pass
  - a pattern that will not compile is refused
  - a refusal is a deny payload and the guard still exits 0 for every
    input
item_1:
  - an absolute path inside the checkout, a path relative to a
    subdirectory of the root, and the repo-relative path give the same
    output
  - a path outside the checkout exits 1 and names the path
  - roady is asked about the repo-relative form
item_2:
  - two paths in one slice print the slice, its reach, a shared record
    and a shared read-next page once each
  - an item that applies to one of them names that one
  - one path prints byte for byte what it printed before the change
  - --json is unchanged
item_3:
  - an unknown name's error names `roady skills path <name>`; exit 1
item_4:
  - a report without frontmatter yields skill, origin and date with no
    warning, for a task-id origin and for a date origin
  - a field the frontmatter carries wins over the name
  - frontmatter that will not parse still warns
item_5:
  - a term in a description, in a plan and in an archived task's file
    is found; the line carries id, status and title
  - case does not matter; a regex metacharacter is literal
  - the store searched is on stderr, also when nothing matches, which
    exits 0 with empty stdout
  - --roadmap names the store searched (through F078's class)
```

## Boundaries

- **The guard's failure handling is unchanged.** `_run_bash` still
  catches everything and answers with silence and exit 0; `read_request`
  and `deny` do not change. The new git call never turns a refusal into
  silence (row 10).
- **No subprocess on a call that is not an `fvm` refusal**: such a call
  asks git nothing, and the guard's configuration read anchors nothing
  (row 14).
- **`command.py` stays a pure function** over its arguments: no disk,
  no git, no environment; the worktree list is handed in.
- **`context`'s JSON shape and `answer.py` do not change**; the
  provider seam (`provider.py`, the `task touching|deriving` contract)
  is untouched.
- **`adr for` is not given item 1's normalisation** — not asked; a
  follow-up if it recurs.
- **`Configuration.of` stays pure**; only `load` asks git, and only when
  a relative value leaves the root.
- **`Configuration.root` is always the working directory's checkout.**
- **No roady module is imported by cairn**, and roady's
  `repository.py` is not copied wholesale: cairn parses only the
  `worktree` and `bare` lines it needs.
- **`roadmap search` declares no `--roadmap`** and writes nothing.
- **F078's files are F078's**: no edit to `roady_lib/cli.py`,
  `roady_lib/configuration.py`, `roady_lib/repository.py` or
  `task/cli.py`.
- **The existing guard end-to-end tests that run from the runner's cwd
  stay as they are**; new end-to-end tests run in temporary fixtures.
- No new dependency.

## Definition of done

Run from the cairn checkout. The executor records each line's baseline
before the first edit; `$S` is the session scratchpad.

```sh
python3 -m unittest discover -s bin/tests                 # green
cd roady && python3 -m unittest discover -s bin/tests     # green

# item 1 — baseline 0, 0, exit 0
cd bin/tests/project && ../../cairn context "$PWD/lib/notes/note.dart" | grep -c 'app/notes'  # 1
cd bin/tests/project/lib && ../../../cairn context notes/note.dart | grep -c 'app/notes'      # 1
cd bin/tests/project && ../../cairn context /tmp/T025-elsewhere.dart; echo $?                 # 1, names the path

# item 2 — snapshot taken at baseline into $S/T025-one-path.before
cd bin/tests/project && ../../cairn context lib/notes/note.dart lib/notes | grep -c '^may reach'  # 1 (baseline 2)
cd bin/tests/project && ../../cairn context lib/notes/note.dart | diff "$S/T025-one-path.before" -  # no output

# item 3 — baseline 0
bin/cairn skills path task-prepare 2>&1 | grep -c 'roady skills path task-prepare'  # 1

# item 4 — baseline nothing
grep -inE 'frontmatter.{0,60}optional|optional.{0,60}frontmatter' doc/friction/00-RULES.md  # a line

# item 5 — baseline: invalid choice, exit 2
cd roady/bin/tests/project && ../../roady roadmap search "fixture's F003"
    # stdout one line, F003 done Write a note; stderr store: …/project/doc/roadmap
grep -c 'tasks.csv' roady/skills/task-create.md                                     # 0 (baseline 2)

# item 7 — baseline 0
echo '{"tool_name":"Bash","cwd":"'"$PWD"'","tool_input":{"command":"pkill -f \"cargo test\""}}' \
  | bin/cairn guard bash | grep -c '"deny"'                                         # 1
echo '{"tool_name":"Bash","cwd":"'"$PWD"'","tool_input":{"command":"pkill -f \"[c]argo test\""}}' \
  | bin/cairn guard bash | grep -c '"deny"'                                         # 0

# items 6 and 8 — one place asks git for worktrees; baseline 0
grep -c '"worktree", "list"' bin/cairn_lib/repository.py                            # 1
grep -rn '"worktree"' bin/cairn_lib --include=*.py | grep -v repository.py          # nothing
grep -n 'One block per queried path' doc/reference/context.md                       # nothing
```

Items 6 and 8 have no mechanical line beyond these: proving them needs a
worktree, which only the temporary fixtures of the suite may add.

## Risks

- **F078 lands differently from its plan** (parser class name, row 13's
  shape, `store:` line wording). Shows at checklist step 1; item 5 and
  row 13 are re-read then.
- **A guard regression costs every session.** Shows as an existing
  table test failing, or a guard test that only passes with git on the
  PATH. Mitigation: the no-git claim in item 6.
- **The harness's shell command line is not the call's text verbatim**
  (wrapping, quote escaping), so a pattern could match the shell
  without matching the text. Over-refusal is the safer side; a pattern
  holding a quote character is the case to watch.
- **`$(pgrep -f x)` inside a substitution, `xargs pkill`, `sudo pkill`**
  are not seen: the first word of a segment decides. The guard
  reference's "What it cannot see" names them rather than implying
  coverage.
- **Python `re` is not POSIX ERE** (`[[:alpha:]]`, back-references).
  A pattern that compiles differently in each is a wrong answer in one
  direction or the other; doubt (no compile) refuses.
- **TMPDIR inside a git working tree** would make the "no git" fixtures
  answer from that repository. Shows as the no-git test failing on one
  machine only.
- **Rendering typography of row 3** (where the path numbers sit, how
  wrapping treats them) is the executor's; the reference page is where
  a reader learns it, so it is written in the same pass.
