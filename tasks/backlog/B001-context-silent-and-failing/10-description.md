# Make cairn context answer in cairn's own checkout, and say when a path does not exist

# Abstract

`cairn context <path>` is the first command CLAUDE.md and every skill
tell an agent to run. In cairn's own checkout it fails for every path.
In a project it answers a path that does not exist as if it did.

# Context

Two things, both left open when the lead session of 2026-10-04/05
ended:

```yaml
fails_here: "bin/cairn context README.md prints `error:
             doc/architecture/slices/schema.yml declares no registries`
             and exits 1, for every path. Already so at 57dbf4f. cairn
             declares no slice registry on purpose (.cairn/cairn.yml
             says so), so the other sections (records that bind the
             path, tasks, pages) could still be answered. Every
             preparer, executor and reviewer of that session met it"
silent_typo: "in the fixture project, from doc/, `cairn context
             no/such/thing.py` answers `doc/no/such/thing.py … outside
             every registry`. Nothing says that neither reading of the
             path (from here, from the root) found anything. The
             earlier lead asked the maintainer whether a note is
             wanted; it was not answered"
```

T025's result also lists four cosmetic leftovers of the guard and of
context (an escaped `)` lost in a correction; the reason text's
examples; `pgrep -f -- -0`; an absolute path through a link keeping the
link's spelling). They stay in that record; whether they join this
task is the maintainer's to say.

# Goal

An agent that runs `cairn context` first, as it is told to, gets an
answer in every repository, and is told when the path it typed exists
nowhere.

# Acceptance Criteria

- In a repository whose slice schema declares no registries, `context`
  answers the sections it can and says the slice section has nothing
  to read; exit 0.
- When no part of a typed path exists under either reading, the answer
  says so. A path for a file that is about to be created (its
  directory exists) gets no such note.

# Evidence

- Friction reports `design-sparring-2026-10-04.md` and
  `milestone-lead-2026-10-05.md`.
- T025's `50-result.md`, "Left, cosmetic".
