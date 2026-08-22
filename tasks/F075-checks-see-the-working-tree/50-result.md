# Result

## Commit

Two commits, one per tool. They are two commits in **one** repository —
`roady/` is a directory of this checkout, not a sibling git — so only
the cairn one carries the footer and a footer scan still finds exactly
one.

```text
fix(meta): check the files that are there, not only the ones git knows

arch check and adr check joined their registries against git ls-files,
so a file written this session read as a file that does not exist: a
trap bound to code the same task added, an ADR binds entry, a new via
whose only importer was untracked. All three were correct about the
index and wrong about the tree.

One function answers "what is here" — tracked or not, as long as git
does not ignore it, minus what the index still holds and the tree has
lost. The parameter every rule threads is `present`, and the four
findings say "in the working tree" rather than naming the manifest.

imports.py's recorded exclusion was always about ignoring rather than
about the index; it now says so, and the mechanism is git's own
--exclude-standard rather than a path list.

Closes F075
```

```text
fix(roadmap): move and scan a task the tree has but git has not

task organize moved with git mv, which refuses a source git holds
nothing of, and task check scanned only what git tracked — so a task
written this session could not be moved and a reference to one arrived
a commit late. Both are cairn's defect in a second tool.

The mover marks intent-to-add before the move, unconditionally: on a
tracked path git add -N does nothing, and on a modified one the index
keeps the old content, so the edit stays unstaged and the move still
shows as a rename. The commit that follows drops a side of the move git
has nothing to record for, which is what a never-committed source is.

task new goes on committing, but for the reason that is actually true:
the store is one repository every worktree reads.

F075
```

## Summary

The checks now answer about the working tree the agent is editing rather
than about git's index. One function per tool, `present_files`, is the
whole seam: `git ls-files --cached --others --exclude-standard` minus
`--deleted`, sorted and de-duplicated. Everything downstream is the
rename of one parameter and four finding messages.

A reviewer deciding where to look wants three places: `repository.py` in
each tool (the new function and its reasons), `roady`'s `move_path` and
`commit_paths` (the only behaviour change beyond the join), and the two
new end-to-end test classes, which are the only tests here that ask git
rather than a handed-in list.

**One boundary was stepped past** — `commit_paths`' pathspec — and
`40-log.md` carries why, what was tried instead, and what a maintainer
who disagrees would move. It is the one judgement in this change.

## Changes

### cairn

```text
bin/cairn_lib/repository.py     present_files, replacing tracked_files;
                                _names splits one NUL answer; the
                                docstring says which question this
                                module asks and why a fresh file is in it
bin/cairn_lib/arch/cli.py       reads present_files; the group docstring
bin/cairn_lib/adr/cli.py        and the check's --help no longer say the
bin/cairn_lib/context/cli.py    join is against what git tracks
bin/cairn_lib/arch/checking.py  parameter `present`; the rule table;
                                doc: and binds: name the working tree
bin/cairn_lib/adr/checking.py   the same, for binds: and detail:
bin/cairn_lib/arch/imports.py   the recorded exclusion is about ignoring
                                and names --exclude-standard; _tracked ->
                                _in_sources; _statements' reason is now
                                the race, not the index
bin/cairn_lib/arch/ports.py     parameter and docstrings
bin/cairn_lib/arch/traps.py     the walk reads what the tree holds; _read
bin/cairn_lib/arch/loading.py   tolerates a path that went away mid-scan
bin/cairn_lib/arch/model.py     two docstrings
bin/cairn_lib/adr/globs.py      what `check` asks a glob, and what a
                                glob is matched against
bin/cairn_lib/configuration.py  the list of what a project holds
bin/tests/test_repository.py    new: five claims about present_files,
                                each against a git repository of its own
bin/tests/test_arch.py          PRESENT; renamed behaviours; a new
bin/tests/test_adr.py           class per suite driving the real command
                                in a temporary git repository
doc/reference/arch.md           the rule table, the import scan, the
                                ignored-file reason, the trap walk, the
                                backstops
doc/reference/adr.md            the join, the paths row, the backstops
doc/reference/context.md        what makes a trap a finding
doc/architecture/*/schema.yml   owns:, the imports paragraph, binds: and
  + the fixture's copies         scanned: — both files, both copies
README.md, CLAUDE.md            the module's one-line description, and
                                the test-naming example
```

### roady

```text
roady/bin/roady_lib/repository.py    present_files; move_path, with the
                                     intent-to-add step and why it is
                                     unconditional; commit_paths drops a
                                     pathspec git has nothing to record
                                     for
roady/bin/roady_lib/task/cli.py      check scans the present set; the
                                     comment on why `new` commits
roady/bin/roady_lib/task/tiers.py    the import, the call, the docstring
roady/bin/roady_lib/task/paths.py    _lines' stated reason is the race
roady/bin/tests/test_task.py         four new claims; the stale docstring
roady/skills/task-create.md          why `new` commits: the shared board
roady/doc/reference/task.md          organize's new property, the commit
                                     pathspec, what check scans, the
                                     module map
roady/doc/toolbox.md, README.md      the same two sentences
```

## Tests

```text
python3 -m unittest discover -s bin/tests                426 tests, OK
(cd roady && python3 -m unittest discover -s bin/tests)  460 tests, OK
bin/cairn adr check                                      no findings
roady/bin/roady task check                               no findings
sh .githooks/pre-commit (with GIT_DIR and an identity set)  exit 0
```

Baseline before the first edit: 413 and 455 tests, `adr check` clean.
All eighteen new tests drive git, because what each of them claims is
what git answers. The hook was run with a hook-like environment for
the same reason: cairn's suite now drives git for the first time, and
`env -u` in the hook is what makes that safe.

The four grep gates the plan named are at 0, 0 and 0 lines (from 23, 8
and 6), and `present_files` is defined once in each tool (from 0 and 0).

What the new tests claim, none of which the old code could satisfy:

```text
present_files   a file written and never staged is in the answer; a path
                only the index holds is not; .gitignore is invisible; the
                answer is sorted; a non-working-tree is an error
adr check       a record binding only a file written this session is no
                finding; binding only a path the tree has lost is one;
                an ignored path is invisible to binds:
arch check      a source written this session needs an owner; a trap in a
                page written this session is read and checked; an import
                into an ignored directory is not a crossing, and the same
                tree unignored is a path nobody owns
task organize   a task directory git holds nothing of moves; an
                uncommitted status edit is not staged by the move
task ready      a task git holds nothing of is committed with its
                content, not with the empty blob add -N staged
task check      a file written this session naming a task by its path is
                reported
```

## Documentation

Updated: both reference pages that describe the join, `context.md`'s
trap sentence, both architecture schemas and the fixture project's
copies of them, roady's task reference (three passages plus two new
paragraphs — the mover's precondition and the commit's pathspec), its
toolbox row, both READMEs, `task-create.md`, and this repository's
`CLAUDE.md` test-naming example.

Deliberately left alone:

```text
the "Before this" history in transition.py and task.md — both recount
    the mover's old refusal and both say so; a corrected history is a
    falsified one
configuration.py:43 and :131, roady's staging and unclean-tree prose,
    the tracked pre-commit hook — these say "tracked" correctly, and a
    sweep for the word would have falsified all of them
doc/design-notes/, doc/friction/ — the friction store's "has to be
    tracked" is about a shared inbox, not about this join
```

No ADR was written. The decision this task rests on — that the checks
answer about the tree rather than the index — is the task's own Goal,
argued in `10-description.md` and recorded in the module docstrings
where the next reader meets it. Nothing was settled with the maintainer
during execution that outlives the task, with one exception, which is
the boundary in `40-log.md` and is a matter for review rather than a
record.

## Follow-up

```text
commit_paths' narrowing wants the reviewer's verdict. If the pathspec
    belongs in the caller after all, the move is transition.py asking
    git before it builds `paths`, and the claim's test does not change

the scan cost is real and unmeasured: the import scan and roady's
    reference scan now open every file the tree holds, so a checkout
    with a large untracked tree of sources reads more than it did.
    Ignored paths stay free, and no measurement was taken because
    nothing here has a budget written down

`git add -N` refuses a pathspec whose every match is ignored, so a
    wholly ignored source directory would now fail the move differently
    than before. A task directory in the store is never ignored, so
    nothing reaches it today
```
