# Give cairn its paths as configuration

# Abstract

The tool assumes it lives inside the repository it reads, so it cannot be
pointed at a second one.

# Context

`REPOSITORY_ROOT = Path(__file__).resolve().parents[2]` means *the
repository the tool is installed in*. Nine library modules and five test
modules build every other path from it, and five constants below it name
where the records live:

```yaml
doc/roadmap:                        the roadmap root
doc/adr/schema.yml, doc/areas.yml:  the decision corpus
doc/architecture/slices/schema.yml: the registries (which name their own
doc/architecture/traps/schema.yml:   directories, so those are already data)
gen/tasks.csv:                      where the overview is written
```

That is correct for a tool that ships inside one repository and wrong for
one that is used on several. The harness is about to become its own
product ([design note](../../../design-notes/2026-08-18-harness-and-product-split.md)),
which makes this the first change: while the tool computes the worked
repository from its own location, nothing can move.

The seam is small — roughly twelve constants and 43 lines that mention a
product or roadmap path. What it buys is the precondition for T023 and
T024, and the ability to run cairn against a checkout it was not installed
into.

This task deliberately builds a **seam, not an adapter**. `cairn.yml`
declares which roadmap tool holds the work records; there is exactly one
implementation and no provider interface. A second implementation is what
would tell us what that interface should be, and there is no second
implementation.

# Goal

Cairn discovers the repository it is working on from the working
directory, and reads every path it needs from that repository's
`.cairn/cairn.yml`.

# Acceptance Criteria

- The worked repository is found by walking up from the working directory
  for `.cairn/cairn.yml`, the way git finds `.git`. Running cairn outside
  such a repository fails with a message naming what it looked for.
- Every record location comes from that file: the roadmap store, the
  decision corpus and its areas vocabulary, the slice and trap schemas,
  and the overview output path. No module derives a path from the tool's
  own location.
- An absent key falls back to today's value, so this repository keeps
  working with a minimal `cairn.yml`.
- An unknown key is refused rather than ignored, naming the key.
- The roadmap location is declared as an integration point —
  `roadmap: { provider: roady, store: <path> }` — with `roady` as the only
  provider this task knows. No provider abstraction is built.
- Output is unchanged: `adr check`, `arch check`, `roadmap status`,
  `context` and `task check` produce byte-identical results in this
  repository before and after.
- Nothing moves. No directory is renamed and no file changes location.

# Evidence

Measured on 2026-08-18: 43 lines in `bin/cairn_lib` name a product or
roadmap path, across ~12 constants; `REPOSITORY_ROOT` is imported by 9
library modules and 5 test modules. The maintainer settled the split of
the harness from the product in the session of 2026-08-18.
