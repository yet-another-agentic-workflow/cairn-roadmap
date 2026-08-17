# Allocate task ids across every branch and worktree

# Abstract

An id chosen by looking at the current working tree collides with one
chosen in a parallel worktree, and the collision stays invisible.

# Context

`B016` was claimed by two directories. `loading.py:81` keeps only the first
of a duplicate pair and warns — on stderr, which is where the maintainer
does not look, because `roadmap status` is read on stdout. The second task
was absent from the board, and the milestone's single slot stood in for
both until someone noticed.

With three worktrees driven in parallel this is systematic, not bad luck.
The three share one `.git`, so the information needed to avoid it is
already present: every branch's task directories, plus the working trees.
Only the working trees carry a task that has been created but not yet
committed, which is exactly the window a collision opens in.

Resolving it afterwards is the expensive case — a directory rename, a
metadata edit, a milestone-list edit, and a rebase in whichever worktree
already built on the loser.

`schema.yml` already declares the shape a new task has to arrive in: the
metadata field order, and the five headings of a description. A command
that creates a task reads that shape rather than carrying a second copy
of it.

# Goal

Ids are allocated against everything that exists anywhere, and a duplicate
that slips through is loud.

# Acceptance Criteria

- `cairn task new --type B --slug <slug> --title "<title>"` picks the next
  free id of that type against every branch's task directories **and**
  every worktree's working tree — not just the current checkout — and says
  what it looked at.
- It creates the directory with `00-meta.yml` and `10-description.md` at
  `status: backlog`, in the shape `task-create` expects. The field order
  and the five headings are read out of `schema.yml`, so the tool carries
  no second copy of them and refuses rather than writing half a file when
  the schema does not declare them.
- Every field needing judgement is written empty, in schema order. The
  command invents no score and no abstract.
- A duplicate id is loud in both places it can be seen: both tasks appear
  on `roadmap status`, marked, rather than the second being dropped; and
  `cairn task check` reports it as a finding, so the pre-commit hook blocks
  a commit while it stands.
- The duplicate check spans the sources the allocation does, so an id
  claimed in two worktrees is reported there rather than after the merge
  that would otherwise surface it. It reads a branch that is checked out
  somewhere from that working tree, so renaming a directory clears the
  finding without needing the commit the finding blocks.
- The allocation is verifiable without writing anything: `--dry-run` prints
  the id and the directory it would create, and touches nothing.

# Evidence

Commit `cfa4d6b`, "resolve task-id conflict B016", and its message:
*"roadmap.py loads only the first of a duplicate pair, so the second was
invisible on the board."*
