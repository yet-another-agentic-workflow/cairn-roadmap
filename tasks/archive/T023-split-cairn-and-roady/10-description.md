# Split the tool into cairn and roady

# Abstract

Two tools with different jobs share one entry point, one library and one
test suite.

# Context

`bin/cairn_lib` is about 10,600 lines. Split along what the groups
actually answer:

```yaml
roady  (roadmap + task):              4,484 lines · ~3,500 lines of tests
cairn  (adr + arch + context + guard): 5,542 lines · ~2,900 lines of tests
```

The roadmap half is not a command group with ambitions; it is half the
tool, and it answers a different question for a different reader — *what
should I work on* rather than *what governs this file*. A project can want
one without the other: a team on Jira wants cairn's decision and slice
checks and no task lifecycle at all.

They meet in exactly one place. `cairn context <path>` reports the
unfinished tasks touching a path, which is cairn reading roady's store.
That single edge is the integration point T022 declared in `cairn.yml`,
and it is what this task turns into a real boundary — a command roady
ships and cairn calls, not a shared import.

The decomposition is settled in the
[design note](../../../design-notes/2026-08-18-harness-and-product-split.md).
This task performs it **inside this repository**: two entry points, two
libraries, two test suites. Files stay where they are; T024 moves trees
into repositories.

# Goal

Two independently usable command line tools in one checkout, coupled only
through a declared command call.

# Acceptance Criteria

- `bin/cairn` ships `adr`, `arch`, `context` and `guard`. `bin/roady`
  ships `roadmap` and `task`. Neither entry point can reach the other's
  groups.
- No module of one tool imports a module of the other. Code both need —
  git plumbing, error and exit conventions, configuration discovery — is
  duplicated deliberately rather than shared, and each copy holds only
  what its tool uses.
- `roady` reads `.cairn/roady.yml`, discovered the way T022 discovers
  `cairn.yml`, and works in a repository that has no `cairn.yml`.
- `roady task touching <path> --json` answers which unfinished tasks
  touch a path, and is the only way cairn obtains that answer.
- `cairn context` calls it as configured in `cairn.yml`. When roady is
  absent or fails, context reports the other four sections and warns on
  stderr, the way an unavailable holder column already does.
- Both suites pass, and each tool's suite runs without the other's code
  present.
- Every command of both tools has a row on the toolbox page, enforced by
  the existing backstop extended to two parser trees.
- No behaviour changes. Every command's output is identical to before,
  under its new entry point.

# Evidence

Line counts measured on 2026-08-18. The single coupling was found by
reading `bin/cairn_lib/context/cli.py`, which joins four loaders, one of
them the roadmap's. The maintainer settled the two-tool split in the
session of 2026-08-18, including that they stay in one repository for
now and that no roadmap provider abstraction is built.
