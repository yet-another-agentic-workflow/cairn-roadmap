# Plan — F074

# Analysis

## What discovery does today

After F073's revert, `roady_lib/configuration.py` is one walk over one
marker:

```yaml
discover_root(start)   first directory at or above start whose
                       .cairn/roady.yml declares a `store` key.
                       Raises NoConfiguration when there is none
_declares_store(d)     reads the file and asks whether the key is there.
                       A store's own configuration declares none, so the
                       walk passes it — which is what lets a store sit
                       inside the repository it belongs to
Configuration          frozen: root, store, overview, identity.
                       `relative(path)` returns an absolute path for
                       anything outside root
cli.py:_configuration  builds it from Path.cwd(); falls back to
                       --roadmap only on NoConfiguration
```

So a store beside its repository reaches the top of the filesystem and
raises. That refusal is correct today and is what this task replaces —
not with a guess at a checkout, but with the store answering for itself.

## What `root` is actually used for

Every call site, re-read after the revert. This is the measurement the
whole task rests on:

```yaml
needs a real working tree:
  task check    tracked_files(root), path_references(root, ...),
                install_hook(root)              task/cli.py:314
  task accept   branch_state(root), landing.read(root, ...),
                repository_name(root)           task/cli.py:406-449
formats a path only:
  task new      create(store, allocation, root) — root names a refusal
                                                  task/cli.py:188
  task path     task_directory(id, store, root)  task/cli.py:221
  everything else reaches root only through Configuration.relative:
                task/cli.py:148, 381, 398, 534, 569, 595, 756
never consulted:
  store_sweep   repository_root(store) — an id is claimed in the
                store's git, not the checkout's    task/cli.py:153-166
```

`transition.py`, `placement.py` and `tiers.py` do not mention a checkout
root at all: they work on the store and on `identity`. That is why the
writing transitions can run from a store without anything being relaxed.

`repository_relative` returns an absolute path when the target is outside
`root`, and a store is outside every worktree. So every command that
prints a task path already prints the same string from all four of
keepclone's worktrees — and will print that same string with no root at
all. That is what makes "identical answers" a property rather than a
hope, and the gate diffs it.

# Implementation Strategy

Discovery stops answering "which repository" and answers **"what is this
directory in"**, with one of two things:

```yaml
a repository   .cairn/roady.yml declaring a `store`   full capability
a store        .cairn/roady.yml declaring none        the board only
```

The walk remembers the first store it passes and keeps going. A
repository found above it wins, because a store nested in its own
checkout should keep `check` and `accept` working from inside it. Only a
walk that reaches the top without a repository falls back to the store it
saw.

`Configuration.root` becomes `Path | None`. `None` is not a missing
value to be defaulted — it is the answer "there is no working tree here",
and the two commands that need one read it as their refusal. Everything
else already behaves correctly: `relative()` returns an absolute path for
anything outside root, so with no root every path prints absolute, which
is what a reader standing in the store wants.

**The two refusals are one helper**, in `task/cli.py`, raising
`TaskError` before either command reads anything. Not a `Refusal`: a
refusal is an answer about the task ("F074 is ready, not review"), and
this is the wrong place to have asked. The message names the store, the
working tree the command needed and where to run it.

Shapes rejected on the way, and why:

```yaml
a pointer at a checkout:  F073, landed and reverted the same day. One
                          pointer, four worktrees; every cairn question
                          answered from another agent's branch with no
                          error to notice
store: .                  makes root the store, so check scans the board
                          and accept reads the board's branch. Rejected
                          by F073 for the right reason; its cure was to
                          find root elsewhere, and the cure is to have
                          none
structural recognition:   a directory holding schema.yml and tasks/ is
                          a store. Inference where a declaration will
                          do, and P001 is explicit that a plausible
                          wrong answer is the dangerous kind
accept resolves the tree: worktree_holding(root, branch) exists and
                          would find the checkout holding the task's
                          branch. Deterministic, and still a tool
                          choosing a checkout. Out of scope, by decision
cairn learns about stores: would mean cairn_lib reading roady.yml, and
                          that seam is what keeps the two shippable
                          apart. cairn is not touched by this task
```

# Files to Modify

## roady

```yaml
roady/bin/roady_lib/configuration.py    `Origin` (frozen: repository,
    store — exactly one set); `discover` replacing `discover_root`;
    `for_store`, reading a store's own file for identity and overview;
    `root: Path | None`, and a docstring saying what None means and why
    it is not defaulted
roady/bin/roady_lib/task/cli.py         one helper that returns the
    working tree or raises TaskError, called first by `_run_check` and
    `_run_accept`. Nothing else in either command changes
roady/bin/tests/test_configuration.py   the walk: a sibling store
    resolves to itself with no repository, a nested store resolves to
    its repository, a directory that only looks like a store does not,
    and identity comes from the store's own file
roady/bin/tests/test_task.py            check and accept refusing from a
    store and naming it; a transition committing the store from inside
    it; task path byte-identical from both
roady/README.md                         the discovery section, and the
    rule that a store answers only what needs no working tree
roady/doc/reference/roadmap.md          what answers from a store
roady/doc/reference/task.md             the two refusals, under check
    and under accept
roady/doc/toolbox.md                    the `roadmap store` row: the
    store is a place commands run, not only a path they print
roady/CLAUDE.md                         the working-directory rule gains
    its second half — a store is a place, and two commands refuse there
```

## The store

```yaml
<store>/ROADMAP.md    the paragraph that currently says the tools run
                      from a checkout and never from here becomes: the
                      board's own questions answer here, and the two
                      that read a working tree do not
```

## cairn

Nothing. `git diff --quiet main -- bin/` is a line of the gate.

# Task Checklist

1. `configuration.py`: `Origin`, the walk that prefers a repository,
   `for_store`, `root: Path | None`. Tests first, at the entry point.
2. Read the five `configuration.root` sites named in the Analysis and
   confirm each is either a format (absolute is correct) or one of the
   two commands. Anything else found is a plan defect — stop and say so.
3. `task/cli.py`: the working-tree helper, wired into `_run_check` and
   `_run_accept` before they read anything.
4. Tests at the entry point: every board command from a sibling store
   against the same command from a checkout; the two refusals; the
   nested store keeping full capability; a `task ready` run from inside
   a store committing under the store's identity.
5. Run both suites. cairn's must be untouched and green.
6. Documentation: roady's README, the two reference pages, the toolbox,
   CLAUDE.md, and the store's ROADMAP.md. Behaviour and doc in one pass.
7. The gate below, from the repository root.

# Boundaries

- **Nothing may name a checkout.** No pointer file, no machine-local
  configuration, no per-clone command, no environment variable, no
  `--repo` flag. A fresh clone works with no setup step. This is what
  F073 was reverted for and it is not to be re-litigated in execution.
- **`accept` does not learn to find a worktree.** `worktree_holding` is
  not to be called from `accept`. It refuses and names what it needed.
- **cairn is not touched.** No file under `bin/` and no change to the
  root `README.md`. `cairn_lib` must not learn the string `roady.yml`.
- **`Configuration.relative` keeps its rule.** A path outside root stays
  absolute, and with no root everything is outside. `task path` run from
  a worktree must print exactly what it prints today; the gate diffs it.
- **The JSON of `task touching` and `task deriving` does not change.**
  `roady/CLAUDE.md` pins both as contracts cairn degrades on silently.
- **A store is recognised by its declaration only.** No probing for
  `schema.yml`, `tasks/`, or anything else the directory happens to
  hold.
- **`--roadmap` keeps working and keeps winning.** It is cairn's route
  into roady, and a command run in a store that names another store on
  the command line means the one it named.
- **`check` and `accept` are otherwise unchanged.** `accept.refusals`,
  `accept.plan` and `landing.*` are not touched; the only new thing is a
  refusal before either runs.
- **`roady/bin/tests/project/` changes only if the sibling case needs
  it.** It is read as a complete repository by many tests, and it
  already carries the nested store. Build sibling stores in temporary
  directories.

# Definition of done

```sh
(cd roady && python3 -m unittest discover -s bin/tests)   # roady's suite
python3 -m unittest discover -s bin/tests                 # cairn's, green
bin/cairn adr check                                       # no findings
roady/bin/roady task check                                # no findings
```

The behaviour, from the repository root. Every line exits zero:

```sh
R=$PWD/roady/bin/roady; C=$PWD/bin/cairn; S=$("$R" roadmap store)

# the board answers the same question the same way from both
diff <("$R" task path F074)          <(cd "$S" && "$R" task path F074)
diff <("$R" roadmap status)          <(cd "$S" && "$R" roadmap status)
diff <("$R" task touching CLAUDE.md --json) \
     <(cd "$S" && "$R" task touching CLAUDE.md --json)

# B023, run exactly as the skill writes it
(cd "$S" && "$R" roadmap overview \
    && grep -qi "own board questions" gen/tasks.csv)

# the two that read a working tree refuse there, and say which
(cd "$S" && "$R" task check     2>&1 | grep -q "working tree")
(cd "$S" && "$R" task accept F074 2>&1 | grep -q "working tree")

# ... and still work from the checkout
"$R" task check

# a store nested in its repository still resolves to the repository.
# This one and the `git diff --quiet` below already exit zero on main:
# they are regression guards, not evidence of the new behaviour, and the
# baseline is what says so
(cd roady/bin/tests/project/doc/roadmap && "$R" task check)

# nothing names a checkout, anywhere
! test -e "$S/.cairn/repository.local.yml"
! grep -rq "repository.local\|--link" roady/bin roady/doc roady/README.md

# cairn did not move, and still refuses in a store
git diff --quiet main -- bin/ README.md
(cd "$S" && ! "$C" adr for CLAUDE.md 2>/dev/null)
```

# Risks

```yaml
discovery is load-bearing in every command:
  a wrong walk breaks the whole tool at once.
  shown by: both suites drive real entry points against fixture
  repositories, plus the nested-store line in the gate

a call site reads root and gets None:
  five are named in the Analysis and each is a format or one of the two
  commands. A sixth would be an AttributeError at runtime in whichever
  command reaches it.
  shown by: step 2's re-read, and tests that drive every task and
  roadmap command from inside a store rather than only the ones the
  plan expects to work

`relative()` returning absolute changes a printed line:
  from a store every path prints absolute, including the `git -C ...`
  line the transitions print. That is correct there and would be wrong
  if it leaked into a run from a checkout.
  shown by: the byte-identical diff lines, which are run from a checkout

a store is recognised where a repository was meant:
  a checkout whose roady.yml lost its `store:` key would become a store
  and silently answer half the questions.
  shown by: the walk preferring a repository, and a test that a file
  with no `store:` key inside a repository does not stop the walk

the writing transitions commit under the wrong identity:
  identity comes from the store's own file in both directions, so this
  should be impossible; it is the kind of thing that is impossible until
  it is not.
  shown by: a `task ready` driven from inside a store, asserting the
  commit author
```
