# Log

## The plan's names, corrected during execution

Three names in the plan did not survive contact with the code, and the
reason is the same in each case: the plan named a function by what it
reads rather than by what it answers with.

```yaml
worktree_roots -> worktrees: >-
  the sweep needs each working tree's path *and* the branch it holds —
  the path to scan its files, the branch to know that ref is already
  covered. A reader returning that pair is not returning roots, so it
  returns a `Worktree` record and is named for it. `worktree_holding`
  is now three lines over the same reader.
claims() -> sweep(): >-
  the printed line has to count the sources it looked at ("4 branches
  and 4 working trees"), and a working tree holding no task directory
  contributes no claim. Counting distinct sources out of the claims
  would silently drop it, which is exactly the truncation P001
  forbids. So the reader answers with a `Sweep` — what it looked at,
  and what those sources claim — and `next_free`/`conflicts` stay pure
  over `Sweep.claims`.
allocate(root, prefix, slug, title) -> allocate(sweep, schema, ...): >-
  the signature in the plan needs two roots, the repository's for the
  sweep and the roadmap's for the schema. Handing it the two reads
  instead makes the whole of `new.py` pure except `create`, which is
  the split `accept.py` established.
```

## The tasks prefix is a parameter, not a constant here

`ids.py` cannot import `repository_relative` from `paths.py` — that
module imports `TASK_ID` from `ids.py`, and the cycle is real. It takes
the task directory as an argument instead, exactly as
`path_references(root, files, prefix)` already does, and `cli.py` stays
the only module that knows the prefix comes from the roadmap's default
root.

## The first conflict line was unreadable, and running it is how I found out

The plan said a `Conflict` carries "every claim that names this id, in
the order the sweep read them". Driven against this repository with one
extra directory, that printed a 350-character line naming the same
committed task eight times — once per working tree, once per branch —
with the one directory that was actually the odd one out buried in the
middle. Nothing in the plan is wrong about *what* to report; the
mistake was reporting per source rather than per name.

```text
F061: claimed as F061-allocate-ids-across-branches (keepclone, working
tree) and F061-allocate-ids-across-branches (keepclone-agent1, working
tree) and F061-a-second-claim (keepclone-agent1, working tree) and ...
```

`conflicts` now keeps one claim per **directory name**, preferring a
working tree's over a branch's, because a directory can be renamed where
it sits on disk and a branch nobody holds has to be checked out first.
Two names, two claimants, one readable line.

The lesson beyond this task: a finding's readability is a property of the
data model, not of the printing. Grouping by the wrong key produced a
finding that was technically complete and practically useless, and only
running it against the real repository showed that.

## Two numbers in the plan did not survive measurement

```yaml
fourteen_empty_fields: >-
  the plan says `task new` "leaves fourteen fields empty", and its own
  rendered example shows seventeen fields with four filled. schema.yml
  declares fourteen required fields and the skeleton adds three optional
  ones, so it is thirteen. The command derives the number instead of
  carrying it, which is why the output was right while the plan was not.
eleven_milliseconds: >-
  measured against a throwaway repository with two branches. Against
  this one — eight sources, 1032 claims, 129 ids — the sweep is 26 ms,
  inside a `task check` that already took 330 ms to walk every tracked
  file. The docs say 25 ms rather than 11.
```

## `git ls-tree -d` does not answer with nothing for a missing path

The plan's Risks table says "`ls-tree` over a missing path exits 0 with
no output". It exits 0 and answers with the *ancestor* directories —
`doc`, `doc/roadmap` — because `-d` lists the trees along the pathspec.
It does the same for a path that is there, so `tree_directories` returns
three names too many on every ref.

Harmless as built, because the claim extraction filters by what a name
means rather than by how many it got, and neither `doc` nor `backlog`
parses as a task directory. It is recorded in `tree_directories`'
docstring, beside its subject: a caller who assumed "no output means
absent" would write a wrong emptiness check.
