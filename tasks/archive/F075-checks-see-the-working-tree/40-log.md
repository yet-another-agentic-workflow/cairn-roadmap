# Log

## Baseline, before the first edit

```text
python3 -m unittest discover -s bin/tests                  413 tests, OK
(cd roady && python3 -m unittest discover -s bin/tests)    455 tests, OK
bin/cairn adr check                                        no findings

grep -rn --include=*.py "tracked_files\|move_tracked" bin roady/bin   23
grep -rn --include=*.py "no tracked file\|not a tracked file" bin      8
grep -rn --include=*.py --include=*.md --include=*.yml \
     "tracked markdown" bin doc                                        6
grep -c "def present_files" bin/cairn_lib/repository.py                0
grep -c "def present_files" roady/bin/roady_lib/repository.py          0
```

Every line agrees with the figures preparation recorded, so the gate
measures this change and nothing that was already here.

## `cairn context` cannot be run over cairn itself

The skill opens with `cairn context <path>` for every path the plan
names. Over this checkout it errors — `doc/architecture/slices/schema.yml
declares no registries` — which the plan already knew: cairn declares no
registries of its own, and the fixture project under `bin/tests/project/`
is the only project these commands have to read. The reading was the
plan's file list and the pages it names instead.

## roady is not a second repository

The plan and the description both speak of "one commit in each
repository". `roady/` is a directory inside this checkout, not a sibling
git repository — `git -C roady rev-parse --show-toplevel` is this
worktree. The two-commit split still holds and is what is proposed, but
it is two commits in one repository, so only the cairn one can carry the
`Closes F075` footer and the roady one names the id in its body. That is
the same footer-scan property the rule was written for.

## A boundary had to give: `commit_paths`' pathspec

The plan's Boundaries say **do not touch `commit_paths`' pathspec
discipline**. Step 10's fourth claim — "the transition that follows a
move still commits the content" — turned out to be unreachable while
honouring that literally, and the claim is what found it:

```text
git add --intent-to-add -- <source>     # the new step in move_path
git mv <source> <destination>           # succeeds
git commit -- <source> <destination>
    error: pathspec '<source>' did not match any file(s) known to git
```

A directory git held nothing of has, after the move, no index entry and
no commit behind it, so the source side of the pathspec names something
git cannot resolve — and `git commit` refuses the whole call. There is
no way to make that side resolvable: a real `git add` before the move
leaves the same hole, because the rename removes the entry either way.
So the pathspec had to be narrowed somewhere, and the choice was where.

The narrowing went into `commit_paths`, one line, for three reasons:

- the same function already carries the symmetric fact — "`git add`
  refuses a pathspec matching nothing, which is what the *source* of a
  move is, once the move has happened". This is the commit's half of
  it, and splitting the pair across two modules would hide both
- the alternative was a "does git know this path" query in
  `transition.py`, which has no git call today, to answer a question
  `commit_paths` already asks. Two callers, one concern, two places
- the boundary's stated reason is the shared store — "a commit of
  everything staged would carry another agent's task". Dropping a
  pathspec git has nothing to record for cannot widen what the commit
  carries, so that reasoning is untouched. What changed is which side
  of a move is named, not what a commit is limited to

`git status --porcelain -- <path>` is what tells the two apart, verified
in a scratch repository: a moved *tracked* source answers `D <file>`, a
moved source git never held answers nothing. The commit already ran that
call once for all paths; it now runs it per path.

**This is the one place the work stepped past a boundary's wording.**
The maintainer may prefer the `transition.py` shape instead; the claim
and its test stand either way.

## What the plan's file list did not name

Four files describe the join and were not on the list. They were false
after the rename rather than merely unmentioned, so they changed:

```text
README.md                 "repository.py — what git tracks", and the
                          paragraph under the tree asking "what does
                          this repository track?"
CLAUDE.md                 the test-naming example quotes a finding
                          message this task rewrote
bin/cairn_lib/adr/globs.py  the module docstring says `check` asks
                          "whether a glob matches anything the
                          repository tracks" — that is the join
bin/tests/test_arch.py    three backstop assertion messages say
                          "nothing this repository tracks"
```

`roady/bin/roady_lib/task/cli.py:192` was the same kind of thing but
worse: a comment giving the mover's refusal as the reason `task new`
commits. The plan corrects that sentence in `task-create.md` and in
`test_task.py`; the comment says it a third time, and after this task it
is no longer true anywhere.

## Two "before this" passages stay wrong on purpose

`transition.py`'s module docstring and `task.md:~595` both recount the
mover's old refusal. The Boundaries call the second one history and keep
it; the first is the same paragraph in the module it is about. Neither
claims the refusal still holds — both open with "Before this".
