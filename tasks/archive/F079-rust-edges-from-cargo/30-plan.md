# Plan

## Open to veto

Prepared under a lead with the maintainer away. The maintainer settled
two things: how a crate maps to a slice (by ownership of the crate root)
and how TOML is read (`tomllib`, Python 3.11 through T026). Every other
question below was closed with a default. Veto any of them before
`task ready`.

| # | Question | Default taken | Grounds |
| - | -------- | ------------- | ------- |
| 1 | Are target-specific tables read? | **Yes**: `[target.'<cfg>'.dependencies]` and `[target.'<cfg>'.build-dependencies]`. | keepclone's application→document is declared **only** in `[target.'cfg(not(all(target_family = "wasm", target_os = "unknown")))'.dependencies]`. Skipping it would leave one notice. |
| 2 | Are dev-dependencies read? | **No**: neither `[dev-dependencies]` nor `[target.'<cfg>'.dev-dependencies]`. | The schema exempts test roots from `may_depend_on` because "a test constructs the collaborators of the thing it exercises". A dev-dependency is the same thing, declared in a manifest. In keepclone every dev-dependency between sibling crates is also a normal one, so the output is the same either way today. |
| 3 | Are build-dependencies read? | **Yes**. | A build script is code the crate's build runs, not a test. keepclone has none today. |
| 4 | Are optional dependencies read? | **Yes**, like any other entry. | An optional dependency is still a link the crate can compile against. |
| 5 | Is a `use` line in a `.rs` file read? | **No**. No `.rs` file is opened. | rustc already refuses a crate the manifest does not name, so a `use` can add only (a) "declared but never referenced", which is what rustc's `unused_crate_dependencies` lint is for, or (b) ports finer than a module, which would need the mod tree and `pub use` resolved. That would be a heuristic, and every keepclone via names a crate root anyway. Reading `use` would also miss about 200 `keepclone_x::…` references written without one. And each crate's `tests/` sits under the `core/crates` source root, so the test exemption would need a new carve-out. |
| 6 | What does a Cargo dependency on an undeclared slice weigh? | An **error**, exit 2. It goes through the existing `imports` rule and its existing message, at `<manifest>:<line>`. | It is drift: Cargo compiles it. That is the same weight as an undeclared Dart or Kotlin import. |
| 7 | What does a declared Rust edge with no Cargo dependency weigh? | A **notice**, as today, leaving the exit code alone. | AC 3, and the `unused` rule is unchanged. |
| 8 | What is a Rust `via`? | The **crate root** (`<crate>/src/lib.rs`, or its `[lib] path`), or a glob covering it (`<crate>/**`). The schema's `via` and `imports:` text says so. A via naming any other file of the crate is reported unused forever. | A Cargo edge's grain is the crate. keepclone's registry README already says "every edge goes `via` the reached crate's `src/lib.rs`". |
| 9 | What does a manifest that will not parse contribute, or a `workspace = true` with no workspace root to resolve it, or a depended-on directory with no manifest or crate root? | **No crossing**, and the scan of every other file goes on. | This is what an unreadable `pubspec.yaml` and an unresolvable Dart import do today (`imports.py` `_package_name`, `_in_sources`, `_statements`). Cargo refuses such a tree loudly. Here the edges it carried show as `unused` notices, which is the visible trace. Turning it into a finding would need a second output channel from the scan, and that is a design change outside this task. |
| 10 | How is a workspace root found? | Cargo's own rule: `package.workspace` when it is set, otherwise the nearest ancestor `Cargo.toml` that declares `[workspace]` (the manifest's own directory included). The search stops at the repository root, and only manifests the working tree holds count. The root may lie outside every source root, as keepclone's `core/Cargo.toml` does. | A `path` under `[workspace.dependencies]` is relative to that root. |
| 11 | Which line does a crossing carry? | The line that names the dependency in the table it was counted from. `tomllib` gives no positions, so the line is found in the text. **What counts as an edge always comes from `tomllib`, never from the text.** A dependency written in two counted tables gives two crossings, one per line, the way two import lines do. | A finding is fixed where it is written. `arch usage` counts distinct locations, so two lines writing it is two. |
| 12 | Where is the proof: the fixture project or temporary repositories? | **Temporary repositories in `test_arch.py`**. `bin/tests/project` is untouched. | The suite already proves its Dart-package and Kotlin variants in temporary registries (`PACKAGE_REGISTRIES`, `kotlin_registry`). `TheFixtureProjectTest` asserts properties of a Dart-only project, and a Rust half would make it about two languages for no new rule. |
| 13 | Where does the code go? | A new module, `bin/cairn_lib/arch/cargo.py`: what a manifest depends on, resolved to crate roots. `imports.py` dispatches to it on the file name `Cargo.toml` and builds crossings the way it does for Dart. | One module per concern. `imports.py` stays the one scanner ("one scanner, three readers"), and Cargo resolution (workspace inheritance, `[lib] path`) is a concern of its own. |
| 14 | A dependency whose crate root lies outside this registry's source roots? | **No crossing**, exactly like a Dart import outside the registry. | `_crossing` and `_owner` already scope the answer to one registry. |

## Analysis

### What the check does today

```yaml
bin/cairn_lib/arch/imports.py:
  crossings (100):         per registry, every present file under source_roots
  _file_crossings (152):   dispatch on suffix: .dart, .kt; anything else
                           yields nothing (a .rs file and Cargo.toml included)
  _crossing (218):         owner(imported) != owner(path) -> Crossing(path,
                           line, registry, source, target, written, imported)
  _Scan.sources (96):      only the files under this registry's source
                           roots; the full `present` is not carried
bin/cairn_lib/arch/checking.py:
  _slice_reach (461):      Surface.covering(crossing) -> used ports,
                           else forbidden
  _import_rules (477):     forbidden -> error "imports X, and 'a' → 'b' is an
                           edge the registry does not declare; …"
  _unused_edges (517):     every via unused -> NOTICE "no import goes
                           through any of its via"
bin/cairn_lib/arch/ports.py:
  resolve (163):           a via containing `/` is a glob over present paths
bin/cairn_lib/arch/cli.py:
  _usage (126):            reads the same imports.crossings, so a Cargo
                           crossing appears in `arch usage` with no change
bin/cairn_lib/cli.py:40:   imports arch.cli at start-up for every command
```

So a Crossing whose `imported` is `core/crates/keepclone-crypto/src/lib.rs`
and whose `path` is `core/crates/keepclone-core/Cargo.toml` is all that
is missing. The via, the ownership, the two weights and the counting
already handle the rest.

### keepclone at 512afc10, read-only

`cairn arch check` prints ten `notice: may_depend_on X: no import goes
through any of its via` lines and exits 0. A probe (scratch, deleted)
read every `Cargo.toml` under the core's source roots with Python
3.11's `tomllib`, applying defaults 1–4 and 10. It resolved exactly ten
crossings, each to a crate root that is present and that its target
slice owns:

```text
core/bindings/flutter/Cargo.toml      keepclone-core     -> crates/keepclone-core/src/lib.rs
core/bindings/wasm/Cargo.toml         keepclone-core     -> crates/keepclone-core/src/lib.rs
core/crates/keepclone-core/Cargo.toml keepclone-crypto   -> crates/keepclone-crypto/src/lib.rs
                                      keepclone-storage  -> crates/keepclone-storage/src/lib.rs
                                      keepclone-sync     -> crates/keepclone-sync/src/lib.rs
                                      keepclone-document -> crates/keepclone-document/src/lib.rs  [target.'cfg(…)'.dependencies]
core/crates/keepclone-sync/Cargo.toml keepclone-crypto, -document, -storage (3)
core/playground/Cargo.toml            keepclone-document (plain `path =`, not workspace)
```

The workspace root `core/Cargo.toml` is outside every source root. It
is read only to resolve `workspace = true` through
`[workspace.dependencies]`. No crate sets `[lib] path`.

### What becomes wrong in keepclone (the lead's, after acceptance)

Not in this plan's files. Both texts below stop being true once F079
lands:

```text
doc/architecture/slices/schema.yml:264-266
    Language follows the file extension rather than a field here: `.dart`
    takes the Dart rules and `.kt` the Kotlin ones, so a third component in
    either language is one `registries:` block above and no code change.
doc/architecture/slices/schema.yml:270-273
    Any other extension is owned and not opened. The core's `.rs`, `.js`
    and `.html` fall into a slice, so "which slice is this?" is answered
    for them, but no import is read: its `may_depend_on` is the map, and
    Cargo's crate graph is what enforces it.
core/doc/slices/README.md:23-28
    A slice is a crate. The cut is Cargo's, which is what makes it the one
    component whose registry is a map rather than a rule: `cairn arch check`
    opens `.dart` and `.kt` files and no others, so nothing here reads a `use`
    line. `may_depend_on` records what `Cargo.toml` already enforces — …
```

## Implementation Strategy

Option A, as decided: a `Cargo.toml` under a source root is one more
file the scan reads. Each counted dependency that resolves to a path
becomes a Crossing:

```yaml
path:     the manifest
line:     the line naming the dependency (default 11)
written:  the dependency's key as written (e.g. keepclone-crypto)
imported: the depended-on crate's root file
source:   the slice owning the manifest
target:   the slice owning the crate root
```

Nothing downstream of `imports.crossings` changes. An `approved_exceptions`
entry naming a crate root, with `from:` naming the manifest, therefore
covers a Cargo crossing through the existing machinery. No new port form
and no new slice field are added.

Rejected on the way, with the maintainer:

- **B, a `crate:` key per slice.** A third record of one fact, and it
  forces a keepclone schema and registry edit.
- **C, a via written as a crate name.** A third port form, and ten
  keepclone vias to rewrite.
- **D, ignoring vias for Rust.** A language special case in
  `checking.py`.

## Files to Modify

| File | Why |
| ---- | --- |
| `bin/cairn_lib/arch/cargo.py` (new) | Reads a manifest's counted tables with `tomllib`, resolves `path` and `workspace = true` dependencies to crate roots (defaults 1–4, 9–11), and locates each one's line. The docstring says what it refuses: dev-dependencies, `.rs` files, registry and git dependencies. |
| `bin/cairn_lib/arch/imports.py` | Dispatches a file named `Cargo.toml` to `cargo.py` and turns its answers into crossings through `_crossing`. Carries what the workspace-root lookup needs beyond `sources`. The module docstring's "Language follows the file extension" and "What it deliberately does not see" now cover the manifest and `use`. |
| `bin/tests/test_arch.py` | The tests listed under the checklist. |
| `doc/architecture/slices/schema.yml` | `imports.description`: a `Cargo.toml` under a source root is read, which tables count, and that `use` is not read. `dependency.fields.via.description`: a Rust via names the crate root or a glob covering it (AC 5). |
| `doc/reference/arch.md` | "What the import scan reads" gains a `cargo` row. "What it still cannot see" gains `use` lines, dev-dependencies, and a manifest that will not parse. The groups table's `imports` row and the Structure tree gain `cargo.py`. |
| `doc/toolbox.md` | The `arch check` entry: a crossing is an import **or a Cargo dependency**. One clause. |

## Task Checklist

1. Confirm T026 is on main: the suites run on Python ≥ 3.11 by the
   command CLAUDE.md names. Then record the baseline: the suite green,
   and keepclone's `arch check` with its ten notices.
2. Write `cargo.py`, and hook it into `imports.py`.
3. Prove each claim, one test per claim, in a new
   `CargoCrossingTest` (crossings) plus check-level and command-level
   cases:
   - a `path` dependency names the depended-on crate's `src/lib.rs`, and
     the crossing runs from the manifest's slice to the root's owner
   - a `workspace = true` dependency resolves through the workspace
     root's `[workspace.dependencies]` path, with that root outside every
     source root
   - a `[lib] path` in the depended-on manifest replaces `src/lib.rs`
   - a dependency in a `[target.'<cfg>'.dependencies]` table is read
   - a build-dependency is read, and an optional dependency is read
   - a dev-dependency is not read, in either its plain or its target form
   - a version-only or git dependency is no crossing
   - a dependency on a crate the same slice owns is no crossing
   - the crossing sits at the manifest and the line naming the
     dependency in its counted table, even when a `[dev-dependencies]`
     table above names the same crate first
   - a manifest that will not parse yields no crossing, and the files
     around it are still read
   - a `.rs` file's `use other_crate::…` with no manifest dependency is
     no crossing
   - check: a declared edge whose via is the crate root raises no
     notice, and a via written as `<crate>/**` counts as used too
   - check: a Cargo dependency on an undeclared slice is an `imports`
     error at `<manifest>:<line>` and is among `checking.errors`
   - check: a declared Rust edge with no Cargo dependency is still the
     `unused` notice
   - command: `main(["arch", "check"])` over a git-initialised tree with
     a workspace prints `no findings` and exits 0, and exits 2 once a
     manifest names an undeclared slice's crate
   - usage: `arch usage` lists the manifest under the via it went
     through
4. Update the schema, `arch.md` and `toolbox.md` (Files to Modify).
5. Run the done gate, including keepclone read-only.

## Boundaries

- **`checking.py`: no change.** Rules, severities and the `_forbidden`
  and `_unused_edges` messages stay as they are. Option A works through
  the existing join. If a rule seems to need changing, stop and report:
  that is a different decision.
- **`ports.py`, `model.py`, `loading.py`: no change.** No new port form,
  no new `Crossing` field, no new slice field (no `crate:`), so no
  schema vocabulary change.
- **Dart and Kotlin scanning behave exactly as before.** Every existing
  test in `test_arch.py` passes unedited.
- **No `.rs` file is opened.** There is no `.rs` suffix dispatch and no
  `use` pattern.
- **`tomllib` only.** No `tomli`, no try-import fallback, no
  hand-written TOML parsing beyond locating a line (default 11).
- **T026's ground is not this task's.** No shebangs, no suite-command
  documentation, no README dependency lists.
- **`bin/tests/project/` is untouched** (default 12), and so is `roady/`.
- **keepclone is read, never written.** Its schema and registry README
  texts above are the lead's to change after acceptance.
- **The Dart and `package:` questions in Context** (T071's review,
  F110) stay out of scope.

## Definition of done

`<suite>` is the command CLAUDE.md names for cairn's suite after T026,
for example `uv run --python '>=3.11' --with pyyaml python -m unittest`.
The lead confirms it at launch.

```sh
<suite> discover -s bin/tests                              # OK, no failures
cd bin/tests && <suite> test_arch.CargoCrossingTest -v     # all pass; the class does not exist today
cd {keepclone}/keepclone \
  && {cairn}/cairn/bin/cairn arch check; echo "exit=$?"
                                                           # "no findings", exit=0 (today: 10 notices)
cd {keepclone}/keepclone \
  && {cairn}/cairn/bin/cairn arch usage | grep -c '/Cargo.toml$'
                                                           # 10 (today: 0)
grep -c 'Cargo.toml' doc/architecture/slices/schema.yml    # ≥ 1 (today: 0)
grep -c 'Cargo.toml' doc/reference/arch.md                 # ≥ 1 (today: 0)
grep -rn "'\.rs'\|\"\.rs\"" bin/cairn_lib/arch/            # nothing
git diff --stat -- bin/cairn_lib/arch/checking.py bin/cairn_lib/arch/ports.py \
  bin/cairn_lib/arch/model.py bin/cairn_lib/arch/loading.py bin/tests/project roady
                                                           # empty
git -C {keepclone}/keepclone status --short -- core doc mobile backend
                                                           # empty
```

## Risks

- **Launched before T026 is on main.** `cli.py` imports `arch` at
  start-up, so a `tomllib` import on Python 3.10 breaks **every** cairn
  command, including the guard hook on every Bash call. Shown by `bin/cairn
  --help` failing under `/usr/bin/python3`. The guard is `depends_on: T026`
  and checklist step 1.
- **A line located wrongly.** This only moves where a finding points,
  never whether there is one (default 11). Shown by the line test with a
  `[dev-dependencies]` table above.
- **keepclone's main moves before execution.** A new Cargo dependency
  without a registry edge now exits 2 there. That is the feature. Report
  it; do not edit keepclone.
- **A workspace root search escaping the repository.** It stops at the
  repository root and counts only present manifests (default 10).
