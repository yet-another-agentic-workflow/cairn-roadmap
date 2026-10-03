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

## Rework round 1, under the lead

On the review of `12d5f45`. The lead's decisions, taken as given: fix
the workspace search, kill the surviving mutations (M-g is equivalent
and left), name the line's failure modes in `_key_lines`, re-run the
boundary line with a revision, and sync the fixture project's schema
prose. The lead waived "`bin/tests/project/` is untouched" for that
prose only.

### The workspace root ignored `exclude` (default 10 was incomplete)

Default 10 said "the nearest ancestor `Cargo.toml` that declares
`[workspace]`". Cargo's rule, read in its source
(`src/workspace/workspace.rs`: `find_root`, `get_ws_root`,
`is_excluded`, `find_workspace_root_with_loader`):

```yaml
own manifest: a [workspace] in it makes it its own root; a
  package.workspace pointer is followed, no exclude consulted
ancestors: from the parent directory upwards, each manifest declaring
  [workspace] is the root unless is_excluded(member), else the search
  goes on
is_excluded: some `exclude` entry is the member's directory or above
  it, and no `members` entry is. Both joined to the root and compared
  with Path::starts_with, component-wise and unexpanded, so a glob in
  `members` never brings an excluded crate back
```

Checked against cargo 1.98.1 (`cargo metadata --offline`) in scratch
projects, and cairn now agrees on each:

```text
                                         cargo           cairn now
p2  root excludes crates/x               cargo refuses   none
p3  inner/ excludes x, outer lists it    outer-b         outer-b
g1  members ["crates/*"], exclude x      cargo refuses   none
g2  members ["crates/x"], exclude crates crates/b        crates/b
g3  members ["crates/*"], exclude crates cargo refuses   none
g4  [package] + [workspace] in one file  its own root    its own root
```

Seen in Cargo's source and not fixed, as outside the lead's decision:
during the ancestor walk Cargo also follows an ancestor *package's*
`package.workspace` pointer, and after finding a root it refuses a
crate that root does not count as a member ("current package believes
it's in a workspace when it's not"). cairn does neither; each can only give
a crossing where Cargo refuses the tree.

### Mutations, against the 36 Cargo tests

```text
M-x  search skips the member's own directory   own-[workspace] test
M-z  target tables read `dependencies` only    target build-dep test
M-h  a header line records no key              [dependencies.crypto]
M-m  no guard in _header                       neither-header-nor-key
M-n  no guard in _key                          neither-header-nor-key
M-b  no fallback to the table's line           inline-table test
M-r  setdefault -> assignment                  dotted-key test
E1   exclude ignored (the bug)                 3 exclude tests
E2   members not consulted                     explicit-member test
E3   exclude compared by equality only         exclude-above test
E4   exclude compared as a string prefix       not-a-prefix test
E5   members glob expanded                     exclude-above, p2 tests
```

Each was caught. M-m and M-n are caught by the one line
`  ["a=b", "c"],`, which fails `tomllib` as a header and again as a
key; the outputs show each mutation's own `TOMLDecodeError`.

### The boundary line could not fail

The plan's `git diff --stat -- checking.py … bin/tests/project roady`
had no revision, so it compared the working tree to the index: empty
before the change was staged and empty after. Run with the change
staged, it still printed nothing, though `bin/tests/project` was
staged-modified. Run as
`git diff --stat 0d28217 HEAD -- checking.py ports.py model.py
loading.py roady` it is empty, which is the committed tip; against the
working tree (`git diff --stat 0d28217 -- … bin/tests/project`) it
shows the fixture schema alone, the waived prose.

### Gate

```text
cairn suite   Ran 486 tests; FAILED (failures=1): the same
              ThisRepositoryTest as the baseline (475, 1), nothing else
roady suite   Ran 568 tests; OK (baseline the same)
adr check     no findings, exit 0
keepclone     now at e2cee9bf (main moved since 512afc10), status
              --short -- core doc mobile backend empty before and after
  arch check  no findings, exit 0
  arch usage  grep -c '/Cargo.toml$' -> 10
'.rs' grep    nothing
fixture copy  diff against the shipped schema: the registries block only
```

Tip: `bd593fc`, the lead's rework commit on `12d5f45`, made from the
main checkout, where the hook ran both suites green (cairn 486 OK, roady
568 OK).

## Rework round 2, under the lead

On the re-check of `bd593fc`: `_covers` compared paths otherwise than
Cargo, and three trees Cargo accepts resolved `workspace = true` to the
wrong crate.

### Cargo's comparison, read again

`src/workspace/workspace.rs` (rust-lang/cargo, fetched with `gh api`),
`WorkspaceRootConfig::is_excluded(manifest_path)`:

```text
excluded = exclude.any(|ex|
               manifest_path.starts_with(root_dir.join(ex)))
explicit = members.any(|m|
               manifest_path.starts_with(root_dir.join(m)))
!explicit && excluded
```

`find_workspace_root_with_loader` and `get_ws_root` hand it the
member's `Cargo.toml` path, not its directory. `Path::join` replaces the
root with an absolute entry; `starts_with` compares components, which
drop `.` and a trailing `/` and keep `..`. cairn tested the crate's
directory and flattened each entry with `normpath`.

```yaml
_excludes: takes the member manifest; both sides absolute, under the
  repository root, as Cargo holds them
_covers: manifest.is_relative_to(PurePosixPath(root) / entry), with
  no normpath
the root: arrives resolved from Configuration.of; cargo.py does not
  resolve it again (see mutation R4)
```

The reviewer's sketch made an absolute entry repository-relative
against the root. Making both sides absolute is the same comparison
with no branch for the absolute case, and it is what Cargo does.

### Against cargo 1.98.1

`cargo metadata --offline` on copies of the reviewer's v1, v3, v5, v8
(v8's absolute entry rewritten to the copy's path) and round 1's six
layouts, beside what `cargo.dependencies` reads for crate `x`
(`F079-rework2-compare.py`):

```text
          cargo     before     after
v1  ./x/            outer-b   outer-b    outer-b
v3  x/Cargo.toml    outer-b   inner/b    outer-b
v5  x/../x member   outer-b   inner/b    outer-b
v8  absolute        outer-b   inner/b    outer-b
p2                  refuses   none       none
p3                  outer-b   outer-b    outer-b
g1                  refuses   none       none
g2                  crates/b  crates/b   crates/b
g3                  refuses   none       none
g4                  crates/b  crates/b   crates/b
```

### Tests and mutations

Four tests in `CargoCrossingTest`, each an inner workspace at
`core/crates` mapping `crypto` nowhere, so `crypto`'s root is reached
only when the inner workspace excludes `app`: `exclude =
["app/Cargo.toml"]`, `["./app/"]`, `members = ["app/../app"]` with
`exclude = ["app"]`, and an absolute exclude written with the resolved
path while the repository is loaded through a symlink.

```text
R1 member directory, not manifest     manifest-path test
R2 normpath back on root/entry        `..` test
R3 paths compared repo-relative       absolute test
R4 Configuration.of not resolving     absolute test (the symlink)
R5 raw string prefix, `.` kept        `./app/`, manifest-path, absolute
R6 exclude ignored                    7 exclude tests
```

Each was caught. R4 first ran as "cargo.py does not resolve", with a
`.resolve()` in `dependencies`: it survived, because Configuration.of
already resolves the root. That `.resolve()` was taken out and the
mutation moved to where the resolving is done.

### Gate

```text
cairn suite   Ran 490 tests; FAILED (failures=1): the same
              ThisRepositoryTest as every round, nothing else
Cargo classes Ran 40 tests; OK
roady suite   Ran 568 tests; OK
adr check     no findings, exit 0
keepclone     e2cee9bf, status --short -- core doc mobile backend empty
              before and after
  arch check  no findings, exit 0
  arch usage  grep -c '/Cargo.toml$' -> 10, output identical to round 1
staged        cargo.py, test_arch.py, doc/reference/arch.md
```

Tip: `7380db6`, the lead's rework-2 commit on `bd593fc`.
