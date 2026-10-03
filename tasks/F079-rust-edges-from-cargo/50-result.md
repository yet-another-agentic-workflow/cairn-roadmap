# Result

## Commit

Staged on `feat/F079-rust-edges-from-cargo`, not committed (see "Steps
the brief took over"). Tip: `12d5f45`, the lead's commit on 0d28217.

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

## Summary

Option A as decided, with all fourteen defaults as the plan wrote them.
A `Cargo.toml` under a source root is read by `cargo.py`; each counted
dependency on a crate this tree holds becomes a `Crossing` from the
manifest's slice to the slice owning the crate root, at the line naming
it. Nothing downstream of `imports.crossings` changed: the `imports`
error, the `unused` notice, `approved_exceptions` and `arch usage` all
handle a Cargo crossing through the existing join. keepclone at
512afc10 now checks to `no findings`, exit 0, and `arch usage` lists
its ten manifests under the vias they went through.

Where to look: `_key_lines` and `_line` in `cargo.py` are the only
part that reads text rather than `tomllib`'s answer; they decide the
line a finding points at and nothing else.

## Changes

```yaml
bin/cairn_lib/arch/cargo.py (new):
  CrateDependency, and dependencies(root, manifest, present): the
  counted tables ([dependencies], [build-dependencies], both under
  [target.'<cfg>']), path and workspace = true resolved to the crate
  root ([lib] path, else src/lib.rs), the workspace root by
  package.workspace or the nearest listed ancestor declaring
  [workspace]. Only listed manifests are read; an unreadable one
  contributes nothing. The docstring says what it refuses and why.
bin/cairn_lib/arch/imports.py:
  dispatches a file named Cargo.toml to _cargo_crossings, which scopes
  the crate root to this registry's sources and builds the crossing
  through _crossing. _Scan carries the whole present tree beside
  sources, for a workspace root outside every source root. Docstring
  and comment cover the manifest and the unread use line.
bin/tests/test_arch.py:
  a Rust fixture (RUST_REGISTRIES, APP, CRYPTO, a workspace whose root
  sits above the source root); CargoCrossingTest (16), CargoCheckTest
  (6), CargoWorkingTreeTest (3). WorkingTreeCheckTest's helpers moved
  into a GitTreeTestCase base; its tests are unedited.
doc/architecture/slices/schema.yml:
  imports.description says where a Rust edge is read from, which
  tables count, and that use lines and dev-dependencies are not read;
  dependency.via says a Rust via names the crate root or a glob
  covering it.
doc/reference/arch.md:
  the imports group row, a cargo row and a paragraph under "What the
  import scan reads", three entries under "What it still cannot see",
  cargo.py in the Structure tree.
doc/toolbox.md:
  the arch check entry names a Cargo dependency beside an import.
```

## Tests

```text
cairn suite (uv run --python 3.11 --with pyyaml -m unittest discover
  -s bin/tests)   475 tests, 1 failure: test_configuration
                  .ThisRepositoryTest.test_this_repository_declares_
                  where_its_records_are, the known worktree failure
                  (T025 item 8), present in the baseline too
roady suite       568 tests, OK
CargoCrossingTest -v   16 tests, OK
bin/cairn adr check    no findings, exit 0
keepclone (read-only, this branch's bin/cairn)
  arch check      no findings, exit 0   (baseline: 10 notices)
  arch usage      10 lines ending /Cargo.toml   (baseline: 0)
  status --short -- core doc mobile backend: empty
boundary diff (checking.py, ports.py, model.py, loading.py,
  bin/tests/project, roady): empty
```

Seventeen mutations, one per load-bearing branch, each caught; they
are listed in 40-log.md.

## Documentation

Updated: the slice schema, `doc/reference/arch.md`, `doc/toolbox.md`,
and the docstrings of `imports.py` and `cargo.py`.

Left alone: `bin/tests/project/doc/architecture/slices/schema.yml`, the
fixture project's copy of the schema, which the Boundaries keep
untouched. Its `imports.description` still says language follows the
file extension and does not mention `Cargo.toml`. It is prose, no test
compares the two copies, and the fixture project has no Rust.

## Steps the brief took over

```yaml
status: not set to in-progress or review by this session
roady task review: not run; the lead puts it up
commit: not made. The change is staged on the task branch and the
  message is in the session scratchpad as F079-commit-message.txt; the
  tracked pre-commit hook fails in this worktree on the
  ThisRepositoryTest above
store: 40-log.md and 50-result.md written, not committed; the lead
  commits them
```

## Follow-up

- keepclone's texts the plan names become false once this lands:
  `doc/architecture/slices/schema.yml` ("Language follows the file
  extension", "Any other extension is owned and not opened") and
  `core/doc/slices/README.md` ("nothing here reads a `use` line …
  `may_depend_on` records what `Cargo.toml` already enforces"). The
  lead's, after acceptance.
- The fixture project's schema copy lags the shipped one (above).
- `bin/cairn context` exits 1 in this repository for any path, because
  cairn's own schema declares no registries; recorded as friction.
