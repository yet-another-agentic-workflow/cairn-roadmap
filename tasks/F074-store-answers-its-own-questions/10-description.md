# Let a store answer its own board questions

# Abstract

The board needs no checkout; only two commands do, and they say so.

# Context

F073 made a command run from inside the store by giving the store a
machine-local pointer at a checkout. It landed, and was reverted the same
day. The reason is in the reverting commit and repeated here, because the
next attempt has to start from it:

**A project is worked by several worktrees at once.** keepclone has four
— `keepclone`, `agent1`, `agent2`, `agent3` — one per agent, sharing one
store. A pointer names one of them. An agent in `agent2` standing in the
task directory it is editing, which is exactly where `roady task path`
sends it, would have had every `cairn` question answered from whichever
checkout the pointer named, on whatever branch that checkout was on. Not
with an error: with a plausible answer from the wrong branch.

That is worse than the friction it removed. Before F073 the store refused
loudly; after it, the workflow it enabled was the one that produced the
wrong answer.

## What was measured, and is not in doubt

Only two commands read a working tree at all. Every call site was checked
during F073's execution and again during the revert:

```yaml
needs a real working tree:
  task check    tracked_files(root), path_references(root, ...),
                install_hook(root)             task/cli.py
  task accept   branch_state(root), landing.read(root, ...),
                repository_name(root)          task/cli.py
formats a path only, and a store is outside every worktree, so the
answer is the same absolute string from all of them:
  task path, task new, organize, place, ready, review, touching,
  deriving, and all of roadmap/*
never consulted:
  task new's id allocation — store_sweep sweeps the *store's* branches
  and worktrees, because that is where an id is claimed
```

`transition.py`, `placement.py` and `tiers.py` do not touch a checkout
root: they work on the store and on `identity`.

## The option F073 never weighed

Its description weighed five ways to give the store a repository —
configuration in the store, a back-pointer, `store: .`, a `--repo` flag,
prose in the skills — and never weighed **not needing one**.

When the working directory is a store, roady can answer the board's own
questions from that store. No pointer, nothing machine-local, nothing to
repair, nothing to keep in step. It cannot answer for the wrong worktree
because it never claims to know a worktree.

`store: .` was rejected for the right reason and the wrong cure: making
`root` the store means `check` scans the board and `accept` reads the
board's branch, both silently. The cure is not to find `root` elsewhere.
It is for those two commands to have no `root` and refuse.

## What this keeps from F073

The configuration split stayed when the pointer was reverted, and this
task is why it earns its place: standing in a store with no repository,
`identity` has to come from somewhere, and the store's own
`.cairn/roady.yml` is the only thing there.

```yaml
<repository>/.cairn/roady.yml   store: ../roadmap    marks a repository
<store>/.cairn/roady.yml        identity, overview   is a store's own
```

## What was settled, with the maintainer

```yaml
what works from a store:
  everything but `task check` and `task accept`. One rule rather than a
  list: a command that reads a working tree refuses, and there are two.
  The writing transitions work, which is the point — task-prepare ends
  in `task ready` and task-execute in `task review`, and F059 was a
  task-prepare session

how a store is recognised:
  by its own `.cairn/roady.yml` declaring no `store:`, which is already
  what discovery reads to decide not to stop there. A declaration, not
  an inference; a store without one keeps refusing. Structural sniffing
  — a directory holding `schema.yml` and `tasks/` — was rejected: a
  directory that merely looks like a store would be treated as one

which wins where both are true:
  the repository. The walk remembers the first store it passes and keeps
  going, so a store nested inside its own checkout resolves to the
  checkout and keeps `check` and `accept` working there

cairn:
  unchanged. cairn reads a project and a store holds none, so refusing
  is the right answer and its message already names what it looked for.
  Recognising a store would mean `cairn_lib` learning the string
  `roady.yml`, and that seam is the one thing keeping the two tools
  shippable apart

accept and worktrees:
  it refuses, naming the working tree it needed. `worktree_holding`
  could resolve the tree from the task's branch, and that is a tool
  choosing a checkout on the maintainer's behalf — the shape F073 was
  reverted for. A separate task if it is ever wanted
```

This is P001 (tool narrows, agent argues) read straight: a filter that
returns too much is harmless, and an answer that is plausible and wrong
is dangerous. A store answering only what it can answer is the first; a
pointer guessing a checkout was the second.

# Goal

An agent standing in the directory `roady task path <ID>` printed can ask
the board's questions from there, and every command that needs a working
tree refuses rather than guessing at one.

# Acceptance Criteria

- `roady roadmap status`, `next`, `overview` and `store` answer with the
  working directory inside a store, and their answers are identical to
  the same commands run from any worktree of the project.
- `roady task path <ID>` answers from inside the store, byte-identical to
  its answer from a worktree.
- `roady task touching` and `task deriving` answer from inside the store,
  and their JSON is unchanged — both are contracts cairn degrades on
  silently.
- `roady roadmap overview && grep -i <term> gen/tasks.csv` runs as it is
  written from inside the store and finds a task whose description
  carries the term. This is B023, and it is the one case where the old
  behaviour did not fail but reported success on a file it never read.
- `roady task new`, `organize`, `place`, `ready` and `review` work from
  inside a store and commit it under the identity the store's own file
  declares — the transitions the task skills end in.
- `roady task check` and `roady task accept` refuse when run from a
  store, naming the working tree they needed and saying to run them from
  the worktree that holds the work. Neither guesses at a checkout.
- A store nested inside its own repository resolves to that repository,
  so `check` and `accept` keep working from inside it. Where both a
  store and a repository are on the walk, the repository wins.
- A directory that looks like a store but declares nothing is not one:
  recognition is the declaration in `.cairn/roady.yml`, never the files
  the directory happens to hold.
- No file anywhere names a checkout: no pointer, no machine-local
  configuration, nothing per clone, nothing to repair. A fresh clone of
  the store works with no setup step.
- Every command run from a worktree behaves exactly as it does today,
  byte for byte. This is the property F073's revert restored and it is
  not to be spent again.
- `cairn` commands run from a store still refuse, because there is no
  project there to read; whether the message improves is decided in
  preparation.
- The rule is written where an agent reads it: a command resolves the
  repository from the working directory and from nothing else.

# Evidence

Four friction reports, four distinct activities, none of them the same
session — the same evidence F073 was created from, and untouched by its
revert, because none of them asked for a checkout:

```yaml
F059 (task-prepare):  "roady refuses to run from inside the store, while
                       the store is where every file this skill edits
                       lives"
B023 (task-create):   a duplicate search that greps a relative
                       gen/tasks.csv from the wrong directory, finds
                       nothing and exits reporting success
F062 (task-create):   "hit three times in one session, and once again
                       during task-prepare for F008"
F010 (task-update):   "third session in a row this has cost a re-run"
```

Judged in the friction pass of 2026-08-21 as `tool` on P003's ladder.

And the evidence F073 itself produced: the session that reverted it, on
2026-08-22, where the failure mode was traced through `cairn context` to
`tracked_files(configuration.root)` and found to answer from the pointed
checkout rather than the agent's own.
