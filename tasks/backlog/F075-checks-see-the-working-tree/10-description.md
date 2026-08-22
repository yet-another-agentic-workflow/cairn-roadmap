# Check the files that are there, not only the ones git knows

# Abstract

A file created this session reads to the checks as a file that does not
exist.

# Context

`cairn arch check` and `cairn adr check` join their registries against
`git ls-files`. A file written minutes ago is not in that list, so a
record pointing at it is reported as pointing at nothing:

```text
binds: 'frontend/.../note_reorder_drag.dart' matches no tracked file
<a new via> ... used by no import
```

Both were correct about the index and wrong about the tree. The
situation is the ordinary one, not an edge case: a task that adds a
trap, an ADR `binds` entry or a slice port is a task writing a record
about code it just created.

It binds against a rule in `task-execute`, which forbids committing the
worked repository. Staging is not committing, but no skill says so, so
an executor reading the rule strictly either leaves a red check behind
or drops the entries it was asked to write.

There is one recorded reason for the join, in `bin/cairn_lib/arch/
imports.py`:

```text
untracked files   the generated tree is ignored and rebuilt, so an
                  import into frontend/lib/_gen/** resolves to nothing
                  and is not a crossing
```

That reason is about files git *ignores*, not about the index. `tracked`
was chosen because in a clean checkout it coincides with *not ignored*.
A new file is neither ignored nor tracked, and falls in the gap.
`adr/checking.py` records no reason at all; its `tracked` guard only
covers the empty case.

# Goal

The checks answer about the working tree the agent is editing: every
file that exists and is not ignored, whether or not git has been told
about it yet.

# Acceptance Criteria

- `cairn arch check` and `cairn adr check` count a file that exists and
  is not ignored, tracked or not.
- An ignored path stays invisible. An import into
  `frontend/lib/_gen/**` resolves to nothing, and imports.py's stated
  reason is preserved in the code rather than worked around.
- A finding that still turns on tracking names the index and what to do
  about it, not the manifest.
- Adding a file and a record about it in one session leaves both checks
  clean without any `git` command in between.

# Evidence

Four friction reports, four distinct origins:

```yaml
F026 (task-execute):  a trap bound to a file created in the same pass
F013 (task-execute):  three ADR binds entries, same session, same result
F055 (task-execute):  a new `via` whose only importer was untracked;
                      `git add -N` on three files turned one finding
                      into none
F058 (task-prepare):  `roady task organize` -> `git mv ... fatal: source
                      directory is empty`, for a task just created
```

F055 also records the misdirection: the finding names the manifest
("used by no import"), so the manifest is what gets checked first.

What this exposes, and was accepted when it was judged: an untracked
leftover copy of a source file would count as an import source, and an
untracked markdown file carrying a `binds:` block would register as a
trap. Both are visible in `git status`; neither is possible for an
ignored path.

# Open Questions

- How is "ignored" determined — `git check-ignore`, `git status
  --porcelain`, or `ls-files --others --exclude-standard`? The last is
  one call and gives exactly the untracked-and-not-ignored set, but a
  repository with no git at all should still be answerable.
- Does the trap walk in `arch/traps.py` take the same rule? It says it
  walks every *tracked* markdown file the format does not exclude, and
  the format's own rule is that a block outside the scanned roots is a
  finding rather than a silent miss — which points the same way.
- `roady task organize` fails the same way (`git mv` on an unstaged new
  directory). Same mechanism, different tool: fix here, or its own task?
