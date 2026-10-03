# Result

## Commit

Three commits on `feat/F079-rust-edges-from-cargo`: `12d5f45`, the
lead's commit on 0d28217; `bd593fc`, the lead's rework commit on it;
and rework round 2, staged here and committed by the lead from the main
checkout (see "Steps the brief took over"). Tip: `7380db6`, the lead's rework-2
commit on bd593fc.

```text
feat(arch): read a rust slice's edges from its cargo.toml

arch check opened no .rs file and nothing else carried a Rust edge, so
every may_depend_on of a Rust slice was reported as unused: ten notices
on every run in keepclone, a clean tree no gate could call clean.

A Cargo.toml under a source root is now one more file the scan reads,
with tomllib. Each path or workspace dependency in a counted table
becomes a crossing at the manifest's line, reaching the depended-on
crate's root file, which is what the vias already name. The existing
join judges and counts it: an undeclared one is an imports error, an
edge no manifest uses is still a notice. Dev-dependencies and use
lines are not read.

Closes F079
```

```text
fix(arch): pass over a workspace that excludes the crate, as cargo does

The workspace root for `workspace = true` was the nearest ancestor
declaring [workspace], even one whose `exclude` covers the member.
Cargo passes such a root over unless a `members` entry names the crate
explicitly, and keeps searching upward: a tree it refuses gave a
crossing, and a nested workspace resolved to the wrong crate.

Tests now pin the member's own [workspace], target build-dependencies,
the header, inline-table and dotted-key lines, and a line that reads as
neither header nor key; each survived a mutation before. The fixture
project's schema copy says what the tool reads again.

Rework of F079.
```

```text
fix(arch): exclude a member by its manifest path, as cargo does

Cargo excludes a member when manifest_path.starts_with(root.join(entry)):
the path of its Cargo.toml file, compared component by component, with
`..` kept as written and an absolute entry standing for itself. cairn
tested the crate's directory and flattened each entry with normpath,
so `exclude = ["x/Cargo.toml"]`, an absolute exclude, and a member
written `x/../x` each resolved `workspace = true` through the inner
workspace Cargo passes over: the wrong crate.

Each is now pinned by a test, beside `./x/`, which already agreed.

Rework of F079.
```

## Summary

Option A as decided, with all fourteen defaults as the plan wrote them,
default 10 completed by Cargo's `exclude` rule. A `Cargo.toml` under a
source root is read by `cargo.py`; each counted dependency on a crate
this tree holds becomes a `Crossing` from the manifest's slice to the
slice owning the crate root, at the line naming it. Nothing downstream
of `imports.crossings` changed: the `imports` error, the `unused`
notice, `approved_exceptions` and `arch usage` all handle a Cargo
crossing through the existing join. keepclone at e2cee9bf checks to
`no findings`, exit 0, and `arch usage` lists its ten manifests under
the vias they went through.

Where to look: `_workspace_root`, `_excludes` and `_covers` in
`cargo.py` decide which workspace root a `workspace = true` resolves
through; `_key_lines` and `_line` are the only part that reads text
rather than `tomllib`'s answer, and decide the line a finding points at
and nothing else.

## Changes

```yaml
bin/cairn_lib/arch/cargo.py (new):
  CrateDependency, and dependencies(root, manifest, present): the
  counted tables ([dependencies], [build-dependencies], both under
  [target.'<cfg>']), path and workspace = true resolved to the crate
  root ([lib] path, else src/lib.rs). The workspace root is
  package.workspace, else the nearest listed manifest at or above the
  member declaring [workspace] and not excluding it — Cargo's
  is_excluded, stated in _excludes' and _covers' docstrings: an exclude
  entry, joined to the workspace's directory, that is the member's
  Cargo.toml file or above it, unless a members entry is too; compared
  component by component, `..` kept, an absolute entry standing for
  itself under the resolved root. Only listed manifests are read; an
  unreadable one contributes nothing. _key_lines' docstring names the three ways
  the reported line can be wrong.
bin/cairn_lib/arch/imports.py:
  dispatches a file named Cargo.toml to _cargo_crossings, which scopes
  the crate root to this registry's sources and builds the crossing
  through _crossing. _Scan carries the whole present tree beside
  sources, for a workspace root outside every source root.
bin/tests/test_arch.py:
  a Rust fixture (RUST_REGISTRIES, APP, CRYPTO, a workspace whose root
  sits above the source root); CargoCrossingTest (31), CargoCheckTest
  (6), CargoWorkingTreeTest (3). WorkingTreeCheckTest's helpers moved
  into a GitTreeTestCase base; its tests are unedited.
bin/tests/project/doc/architecture/slices/schema.yml:
  prose only: the Rust via paragraph, "follows the file name" and the
  Rust paragraph under imports, as in the shipped schema. It differs
  from that again only by its registries block.
doc/architecture/slices/schema.yml:
  imports.description says where a Rust edge is read from, which
  tables count, and that use lines and dev-dependencies are not read;
  dependency.via says a Rust via names the crate root or a glob
  covering it.
doc/reference/arch.md:
  the imports group row, a cargo row (with the exclude rule as Cargo
  applies it) and a
  paragraph under "What the import scan reads", three entries under
  "What it still cannot see", cargo.py in the Structure tree.
doc/toolbox.md:
  the arch check entry names a Cargo dependency beside an import.
```

## Tests

```text
cairn suite (uv run --python 3.11 --with pyyaml -m unittest discover
  -s bin/tests)   490 tests, 1 failure: test_configuration
                  .ThisRepositoryTest.test_this_repository_declares_
                  where_its_records_are, the known worktree failure
                  (T025 item 8), present in the baseline too
roady suite       568 tests, OK
Cargo classes     40 tests, OK
bin/cairn adr check    no findings, exit 0
keepclone e2cee9bf (read-only, this branch's bin/cairn)
  arch check      no findings, exit 0
  arch usage      10 lines ending /Cargo.toml
  status --short -- core doc mobile backend: empty
boundary diff (git diff --stat 0d28217 HEAD -- checking.py, ports.py,
  model.py, loading.py, roady): empty
```

Checked by hand against cargo 1.98.1: ten scratch workspaces (exclude,
nested exclude, glob members, explicit member, exclude above, a manifest
that is package and workspace; and an exclude written `./x/`, as
`x/Cargo.toml`, as an absolute path, and a member written `x/../x`),
cairn agreeing with `cargo metadata` on each. Thirty-five mutations,
each caught, are listed in 40-log.md; M-g, an equivalent one, was left
as the lead decided.

## Documentation

Updated: the slice schema and the fixture project's copy of it,
`doc/reference/arch.md`, `doc/toolbox.md`, and the docstrings of
`imports.py` and `cargo.py`.

## Steps the brief took over

```yaml
status: not set to in-progress or review by this session
roady task review: not run; the lead puts it up
commit: not made. Rework round 2 is staged on the task branch and
  its message is in the session scratchpad as
  F079-rework2-commit-message.txt (round 1's was
  F079-rework-commit-message.txt); the tracked pre-commit hook fails
  in a worktree on the ThisRepositoryTest above
store: 40-log.md and 50-result.md written, not committed; the lead
  commits them
boundaries: the lead waived "bin/tests/project/ is untouched" for the
  schema copy's prose
```

## Follow-up

- keepclone's texts the plan names become false once this lands:
  `doc/architecture/slices/schema.yml` ("Language follows the file
  extension", "Any other extension is owned and not opened") and
  `core/doc/slices/README.md` ("nothing here reads a `use` line …
  `may_depend_on` records what `Cargo.toml` already enforces"). The
  lead's, after acceptance.
- Two parts of Cargo's workspace rule cairn does not follow, both
  giving a crossing only where Cargo refuses the tree: an ancestor
  package's `package.workspace` pointer, met during the upward search,
  and the refusal of a crate the root it finds does not count as a
  member (`error_if_manifest_not_in_members`).
- `bin/cairn context` exits 1 in this repository for any path, because
  cairn's own schema declares no registries; recorded as friction.
