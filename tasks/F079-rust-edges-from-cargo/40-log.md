# Log

## Execution, under a lead

Branch `feat/F079-rust-edges-from-cargo`, cut from main at 0d28217 in a
worktree under `.claude/worktrees/`. The lead's brief took over the
status changes, `roady task review` and the commit; see 50-result.md.

### The plan against main, re-checked before the first edit

The plan was written before F078 and T026 landed.

```yaml
T026: on main (536c722, 57dbf4f, 0d28217). bin/cairn runs through
  `uv run --script` with requires-python >=3.11; the suite command
  CLAUDE.md names is
  `uv run --python 3.11 --with pyyaml -m unittest discover -s bin/tests`,
  which is the plan's <suite>.
imports.py: every function the Analysis names is there and does what it
  says; the line numbers moved by -10 (crossings 90, _file_crossings
  142, _crossing 208, _Scan.sources 86).
checking.py: _slice_reach 175, _import_rules 191, _unused_edges 231 —
  the plan's 461/477/517 match no copy on main. The messages it quotes
  are verbatim.
ports.py: resolve is at 146, not 163. Same behaviour.
arch/cli.py: _usage at 126, as written.
cairn_lib/cli.py:40: imports arch.cli at start-up, as written.
schema.yml: cairn's own copy has no "Any other extension is owned and
  not opened" paragraph; that text is keepclone's (the plan quotes it
  under "What becomes wrong in keepclone", which is right).
```

One fact in the gate corrected: the done gate runs keepclone's check
with `{cairn}/cairn/bin/cairn`, which is the main
checkout and does not carry this branch. The gate is run with this
worktree's `bin/cairn` instead; the command is otherwise unchanged.

`cairn context <path>` cannot be asked here: in this repository it
exits 1 with "doc/architecture/slices/schema.yml declares no
registries", for any path. Read instead: `adr for` (P001 on the code,
P004 on the schema), `roady task touching` (T025 also touches
doc/toolbox.md), and the trap blocks under doc/ (none binds an arch
path).

### Baseline, before the first edit

```text
cairn suite      Ran 450 tests; FAILED (failures=1):
                 test_configuration.ThisRepositoryTest
                 .test_this_repository_declares_where_its_records_are
                 — the worktree failure the brief names (T025 item 8)
roady suite      Ran 568 tests; OK
keepclone        512afc10, status clean but for .claude/worktrees/
  arch check     10 "notice: may_depend_on X: no import goes through any
                 of its via" lines, exit=0
  arch usage     grep -c '/Cargo.toml$' -> 0
schema.yml       grep -c Cargo.toml -> 0
arch.md          grep -c Cargo.toml -> 0
'.rs' grep       nothing
```

### How the line is found (default 11)

`tomllib` keeps no positions. Rather than parse headers and keys by
hand, each header line, and each line's text before its first `=`
(with ` 0` appended), is handed to `tomllib` on its own; the one branch
of the result is the key path. Quoting, `'cfg(…)'` with an `=` inside
the header, and dotted keys (`crypto.workspace = true`) are therefore
TOML's to read. Lines are keyed by (table path, key), so the same crate
under `[dev-dependencies]` and `[dependencies]` are two lines. Only
the line can be wrong this way — a `[...]` line inside a multi-line
array would be taken as a header — never what counts.

### Tests beyond the checklist

Each guards code the checklist's tests did not reach, found by
mutating it:

```yaml
one crate in two counted tables is two crossings, in line order:
  default 11's "two crossings, one per line", and the sort by line that
  keeps imports.crossings' "file order then line order" true
a crate under a test root is no crossing:
  default 14's _in_sources, which only a test-root crate exercises —
  _owner already drops another registry's file
package.workspace names a root that is not an ancestor:
  default 10's first branch
a workspace root the tree does not list resolves nothing:
  default 10's "only manifests the working tree holds count"
an exception from the manifest covers its dependency:
  the Strategy's claim that approved_exceptions works unchanged
```

`WorkingTreeCheckTest`'s helpers moved into a `GitTreeTestCase` base,
with the repository set-up as `start(files, registries)`, so the Cargo
working-tree class could drive both commands without a copy. No
existing test method was edited.

### Mutations

Run against the 25 Cargo tests (CargoCrossingTest, CargoCheckTest,
CargoWorkingTreeTest), each reverted before the next:

```text
M1  no Cargo.toml dispatch in imports.py           18 fail (every
                                                  test asserting a
                                                  crossing or its use)
M2  dev-dependencies counted                       dev test, line test
M3  build-dependencies not counted                 build test, two-tables
M4  [target.*] tables not read                     target test
M5  `path` not read                                path test, unparsable
                                                  test, working-tree
                                                  refusal
M6  a version string resolved through workspace    version/git test
M6b a git table resolved through workspace         version/git test
M7  [lib] path ignored                             lib-path test
M8  package.workspace ignored                      package.workspace test
M9  unlisted manifests read                        unlisted-root test
M10 TOMLDecodeError not caught                     unparsable test (error)
M11 line = first line naming the key, any table    line test, two-tables
M12 no sort by line                                two-tables test
M13 cargo handed scan.sources, not scan.present    15 fail (workspace
                                                  root outside sources)
M14 no _in_sources on the crate root               test-root test
M15 same-slice crossings kept (_crossing)          own-slice test
M16 a `.rs` reader turning `use x::` into a crossing  use-line test
```

Every mutation was caught. The `no crossing` tests pass vacuously under
M5 (own-slice, test-root): M14 and M15 are what show those two bite.

### Done gate

```text
cairn suite      Ran 475 tests; FAILED (failures=1): the same
                 ThisRepositoryTest failure as the baseline, nothing else
roady suite      Ran 568 tests; OK
CargoCrossingTest -v   Ran 16 tests; OK
keepclone 512afc10 (main, unmoved)
  arch check     "no findings", exit=0   (baseline: 10 notices)
  arch usage     grep -c '/Cargo.toml$' -> 10   (baseline: 0)
schema.yml       grep -c Cargo.toml -> 2
arch.md          grep -c Cargo.toml -> 4
'.rs' grep       nothing
boundary diff    git diff --stat over checking.py, ports.py, model.py,
                 loading.py, bin/tests/project, roady: empty
keepclone status --short -- core doc mobile backend: empty
bin/cairn adr check   no findings, exit=0
```

keepclone's ten manifest crossings are the ten the plan's probe
listed, each under the via naming the reached crate's `src/lib.rs`.
