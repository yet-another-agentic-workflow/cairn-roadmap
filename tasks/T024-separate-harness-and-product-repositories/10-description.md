# Separate the harness, the roadmaps and the product into repositories

# Abstract

One repository holds two products and the work records of both, so the
product cannot be published without publishing how it is built.

# Context

The machinery for working on keepclone with agents is a product of its
own: it is meant to be reused on other projects, and it is developed on a
different schedule from the app. Keeping both in one history means the
product cannot be open-sourced without shipping the harness, the roadmap
and every discussion of how the app is shaped.

Measured over 178 commits on `main`:

```yaml
harness + product in one commit:   4      # the concerns barely touch
product + its roadmap:            72      # work and its records, by design
messages spanning the divide:     19      # what needs rewriting by hand
milestone v0:                     18 tasks, every one of them harness
```

Four is the number that makes this a move rather than a rewrite. Nineteen
is the number that makes "as if it had been split from the beginning"
affordable: `git filter-repo` does the extraction mechanically, and the
messages that read about a tree their repository no longer contains are
rewritten from a sha-to-message map.

The target and every rejected alternative are in the
[design note](../../../cairn/doc/design-notes/2026-08-18-harness-and-product-split.md).
T022 made the tool configurable and T023 made it two tools; this task is
the move, and it is deliberately moves only.

It also owes an answer the split creates: a change that spans
repositories has no single commit and no single accept. F072 is the first
one, so the convention has to exist before it runs.

# Goal

Four repositories, each carrying the history of its own files, and a
recorded convention for work that spans them.

# Acceptance Criteria

- Four repositories exist: `cairn` (with `roady` nested), `cairn-roadmap`,
  `keepclone-roadmap`, `keepclone`.
- Each is created with `git filter-repo` and carries the real history of
  its own files. `git log --follow` resolves for a sampled file in each.
- The 19 commits whose message spans the harness/product divide carry, in
  each repository, a message about that repository's half only. No
  message names a path no repository in that history contains.
- Milestone v0 and epic E17 land in `cairn-roadmap`; v1 to v5 and their
  epics land in `keepclone-roadmap`. Every cross-reference still resolves
  by id.
- Record **formats** ship with the tool that reads them; **instances**
  and the `area` vocabulary stay with the project they describe.
- `keepclone` contains no harness code, no roadmap and no principles of
  the harness — only `.cairn/cairn.yml`, `.cairn/roady.yml`, its own
  hooks, and the product.
- `roady` commits the store it manages under its own git identity, set
  per store, so the maintainer never authors a roadmap commit.
- `roady accept <ID>` works across repositories: it writes the status,
  archives the directory, commits the store, and records the commits the
  work landed in.
- The convention for a change spanning repositories is written down in
  roady's instructions: one commit per repository, which one carries the
  footer, and where the shas are recorded.
- Every check passes in its new home: cairn's suite, roady's suite,
  `adr check`, `arch check`, `task check`, and the product's own gates.

# Evidence

Commit classification measured on 2026-08-18 with a per-commit tree
partition; the 19 spanning commits were listed. The maintainer settled
the four-repository target, the filter-repo approach with hand-written
message rewrites, and the harness getting its own roadmap store, in the
session of that date.
