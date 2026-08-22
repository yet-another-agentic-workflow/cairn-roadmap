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

## roady hits the same wall twice

`roady task organize` moves a task directory with `git mv`, which
refuses a source git holds nothing of — `fatal: source directory is
empty`. `roady task new` already commits every task it writes partly to
work around that, and `task-create` says so in as many words.

`roady task check` scans `tracked_files(root)` for tasks named by their
path instead of their id. A file written this session is not scanned, so
the finding it would have raised arrives a commit late.

Both are one question about the working tree answered from the index,
which is cairn's defect in a second tool. This task fixes all four, one
commit in each repository.

## What preparation settled

```yaml
the set:       (tracked ∪ untracked-not-ignored) − deleted-from-the-tree
               git ls-files --cached --others --exclude-standard,
               minus git ls-files --deleted
the name:      tracked_files -> present_files, and the parameter
               tracked -> present, in both tools
the trap walk: takes the same set, so a trap: block in a markdown file
               written this session is read and checked
no git:        unchanged. These commands already refuse a directory that
               is not a working tree, and no filesystem-walk fallback is
               added — ignoring cannot be honoured without git
```

# Goal

The checks answer about the working tree the agent is editing: every
file that exists and is not ignored, whether or not git has been told
about it yet. `roady` moves and scans on the same terms.

# Acceptance Criteria

- `cairn arch check` and `cairn adr check` count a file that exists and
  is not ignored, tracked or not.
- A path the index still holds but the working tree no longer has does
  not count, and a record whose only match was that path is a finding.
- An ignored path stays invisible. An import into
  `frontend/lib/_gen/**` resolves to nothing, and imports.py's stated
  reason is preserved in the code rather than worked around — rewritten
  to be about ignoring, which is what it was always about.
- The trap walk reads the same set: a `trap:` block in a markdown file
  written this session is found and checked, and the format's two
  exclusions still carve their directories out entirely.
- No finding, and no docstring about the join, names what git tracks. A
  finding about a path that is not there names the working tree. Prose
  about a file genuinely being tracked — the audit ledger, the friction
  store, roady's staging step — is untouched.
- `roady task organize` moves a task directory git holds nothing of,
  and a move of a tracked directory still shows in `git status` as a
  rename.
- `roady task check` reports a task named by its path in a file written
  this session.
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
