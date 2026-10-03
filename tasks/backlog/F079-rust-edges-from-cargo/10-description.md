# Read a Rust slice's edges from its Cargo.toml

# Abstract

`cairn arch check` reports every `may_depend_on` edge of a Rust slice as
"no import goes through any of its via", because it opens no `.rs` file.
In keepclone that is ten notices on every run, so no gate can say
"clean" and agents learn to scroll past the check.

# Context

The slice schema says the check opens no `.rs` file and that Cargo
enforces the crate links. The check still reports each edge as unused.
In keepclone every one of the ten links matches a dependency in that
crate's `Cargo.toml`: keepclone-core on crypto, document, storage and
sync; keepclone-sync on crypto, document and storage; both bindings on
keepclone-core; the playground on document.

The notices leave the exit code alone, so the check cannot fail on them
either. A plan's gate therefore writes "the same ten as the baseline", a
constant in a task file that no tool updates (B038, U008). An agent
committing an ADR reported them to the maintainer as unrelated noise
before looking up why (U024).

The same check also does not see a Dart test importing across a slice
boundary (T071's review), nor a `package:keepclone_core` import from
`mobile/lib` (F110's preparation). Those are separate questions and not
this task's, unless the same change answers them.

The maintainer named this fundamental for keepclone, whose core is Rust.

# Goal

A Rust slice's edges are read from what the crate actually depends on,
so `cairn arch check` on keepclone prints no finding on a clean tree, and
an edge the registry lacks is a finding.

# Acceptance Criteria

- `cairn arch check` on keepclone at main prints no `unused` notice for
  an edge its crate's `Cargo.toml` uses.
- A Cargo dependency on a crate whose slice is not in `may_depend_on` is
  reported as an undeclared edge.
- A `may_depend_on` edge with no matching Cargo dependency is still
  reported as unused.
- The slice schema says where a Rust edge is read from.

# Evidence

- keepclone friction ledger, pass 2026-10-03: 8 origins: F097, F101, B038, U008, F113, F110, design-sparring
  U024, T071's review.
