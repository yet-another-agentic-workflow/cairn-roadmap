# Let the tools run from the store, not only from a checkout

# Abstract

Every command refuses in the one directory the records live in.

# Context

`roady` and `cairn` find the repository they work by walking up from the
working directory for `.cairn/`, the way git finds `.git` (T022). The
store has no `.cairn/`, so both refuse there:

```text
no .cairn/roady.yml in <store> or any directory above it;
roady reads the work records of the repository it is run in
```

The store is where every file the task skills write actually lives, and
`roady task path <ID>` — the documented way to find a task — prints the
one directory every other command then refuses. A session that stands in
the task it is editing has to hold two working directories in mind for
one activity, and re-run each command from the other one.

One case is worse than annoying. `task-create` gives a single way to
search every task's abstract for a duplicate:

```sh
roady roadmap overview && grep -i <term> gen/tasks.csv
```

The two halves need different working directories: `roady` must run from
the checkout, and it writes to `<store>/gen/tasks.csv`, so the relative
path resolves against the checkout, where no `gen/` exists. Run as
written the grep finds nothing and exits reporting success — and an
empty duplicate search reads as "no duplicate". Locating the file by
hand turned up two stale copies of the same filename elsewhere on the
machine, either of which a search could have landed on instead.

## The configuration moves to the store

A store is one project's board, and everything `roady.yml` declares
beyond `store:` is about that board: `identity` is who commits to it,
`overview` is a file inside it. So the configuration goes where the
board is, and the project keeps the one line that names it:

```yaml
<store>/.cairn/roady.yml        identity, overview     tracked; the config
<checkout>/.cairn/roady.yml     store: ../roadmap      tracked; unchanged
```

One filename, two shapes. A `roady.yml` that names a `store:` marks a
repository; one that names none *is* a store's configuration, and its
own directory is the store. Nothing is declared twice, so nothing can
drift — which the shape rejected below cannot promise.

## What the store cannot know

Only two commands need the checkout's location: `task check` scans the
working tree it is run in, and `task accept` reads the branch it is on.
That location is machine-local and the store has a remote, so it cannot
be a tracked line. It is one file both tools read and neither owns:

```yaml
<store>/.cairn/repository.local.yml   repository: <abs>   ignored, local
```

`roady roadmap store --link` writes it, from the checkout, once per
clone — the same shape as `task check --install-hook`, which is already
per-clone plumbing turned on by a command. cairn reads the same file and
writes none, because cairn's own configuration does not move: its
records are the project's.

A store *inside* its repository needs no pointer at all — walking up
from it already reaches the repository's marker — and `--link` says so
rather than writing one.

Options weighed when this was judged, and why this one:

```yaml
config in the store:    chosen; the store already answers "which board",
                        so standing in it needs no pointer for anything
                        but the two commands that read a working tree
back-pointer only:      the project keeps the config and the store gets
                        a machine-local line naming it. One more file to
                        write, repair and ignore, for the same result
store points at itself: `store: .` in the store. Makes root the store,
                        so `task check` scans the board and finds
                        nothing, and `task accept` reads the board's
                        branch. Neither fails; both answer wrongly
a --repo <path> flag:   explicit, but every invocation grows and the
                        flag is what agents forget; that is how the
                        four reports happened
prose in the skills:    already the state of the world four times over
```

# Goal

A command run with the working directory inside the store resolves the
repository and the store it belongs to and behaves as it does from a
checkout, so the path `roady task path` prints is one the tools accept.

# Acceptance Criteria

- A `roady` command run from inside the store resolves the same
  repository and store as the same command from the checkout, and prints
  the same answer. `task path <ID>` from both is byte-identical.
- `roady roadmap overview && grep -i <term> gen/tasks.csv` runs as
  written from the store and finds a task whose description carries the
  term.
- A `cairn` command run from inside the store resolves the repository
  the store belongs to. Its path arguments are repo-relative strings, so
  `cairn context <path>` answers there as it does from the checkout.
- A project's `.cairn/roady.yml` names a store and declares nothing
  else; `identity` and `overview` are read from the store's own
  `.cairn/roady.yml`, and a file mixing the two shapes is refused by
  key. Neither fact has two homes.
- A store inside its own repository keeps working with no pointer file,
  and `roady roadmap store --link` refuses to write one there, naming
  the marker that already answers.
- The pointer is written and repaired by `roady roadmap store --link`,
  never by hand, and is never committed: the command ensures the store
  ignores it.
- A pointer that no longer resolves — a moved or deleted checkout, or
  one whose `store:` names a different store — fails naming the file,
  the path it holds, what was missing there, and the command that
  repairs it, rather than falling back to a guess.
- `task accept` run from the store names the checkout and the branch it
  is about to act on before it writes anything.
- T022's criterion "running cairn outside such a repository fails with a
  message naming what it looked for" still holds everywhere except a
  directory that names its repository. The change to it is intended and
  named here.

# Evidence

Four friction reports, four distinct origins, none of them the same
activity:

```yaml
F059 (task-prepare):  "roady refuses to run from inside the store, while
                       the store is where every file this skill edits
                       lives"
B023 (task-create):   the duplicate search above, reporting success on a
                       file it never read
F062 (task-create):   "hit three times in one session, and once again
                       during task-prepare for F008"
F010 (task-update):   "third session in a row this has cost a re-run"
```

Judged in the friction pass of 2026-08-21 as `tool` on P003's ladder:
prose has been the answer four times and has not held.
