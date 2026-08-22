# Plan

## Analysis

One function is the whole seam. `bin/cairn_lib/repository.py:29`
`tracked_files` runs `git ls-files -z` and hands the result to three
commands, which pass it on under the parameter name `tracked`:

```text
arch/cli.py:71     _load       -> load_architecture + checking.check
adr/cli.py:240     _run_check  -> checking.check
context/cli.py:73  _run_context-> load_architecture
```

From there it reaches every rule that joins a record against the file
system:

```text
arch/checking.py:391  _owns_rules       a child's claim inside its parent's
arch/checking.py:408  _coverage_rules   every path under a root is owned
arch/checking.py:438  _port_rules       a via/import naming something
arch/checking.py:509  _doc_rules        doc: is a file that is there
arch/checking.py:564  _trap_binds       binds: matches something
adr/checking.py:319   _path_rules       binds: and detail:
arch/imports.py:131   _source_files     the whole import scan
arch/ports.py:146     resolve           a glob or a class to paths
arch/traps.py:82      load_traps        which markdown files are read
```

Four of them are guarded by `if not tracked: return`, which means "an
empty list says nothing" rather than "everything is missing". That
semantic is right and survives the change.

Four messages name the manifest:

```text
arch/checking.py:516  doc: '<p>' is not a tracked file
arch/checking.py:571  binds: '<g>' matches no tracked file
adr/checking.py:326   binds: '<g>' matches no tracked file
adr/checking.py:330   detail: '<p>' is not a tracked file
```

`arch/imports.py:21` carries the only recorded reason for the join, and
it is about ignoring rather than about the index — the mechanism this
task moves to is what the reason always described.

**roady, the second half.** `roady/bin/roady_lib/repository.py:162`
moves with `git mv`, which refuses a source directory git holds nothing
of. `roady/bin/roady_lib/task/cli.py:352` passes `tracked_files(root)`
to `path_references`, so a reference written this session is not
scanned. `tracked_files` has exactly one caller there, so it is renamed
rather than joined by a second function.

**Verified against a scratch repository during preparation**, because
three of these decide the shape:

```text
git ls-files --cached --others --exclude-standard
    one call, the exact union; a path deleted from the tree but still
    in the index IS listed, so --deleted has to be subtracted
    output is others-sorted THEN cached-sorted, not globally sorted
git mv <partly tracked dir>    already works; only a wholly untracked
                               source fails
git add -N <dir> && git mv     works, and on a tracked+modified file
                               add -N is a no-op — status stays ` M`,
                               the index keeps the old content, and the
                               move still shows as `RM`
```

That last one is what lets the mover keep its two documented
properties: no precondition on the working tree, and every write goes
through git rather than around it.

## Implementation Strategy

**One function answers "what is here", and both tools get it.**

```python
def present_files(root: Path) -> tuple[Path, ...]:
    """Every file the working tree holds, relative to ``root``."""
    listing = _git_output(root, "ls-files", "-z", "--cached",
                          "--others", "--exclude-standard")
    gone = frozenset(_git_output(root, "ls-files", "-z", "--deleted")
                     .split("\0"))
    return tuple(Path(name) for name in
                 sorted({name for name in listing.split("\0")
                         if name and name not in gone}))
```

Sorted and de-duplicated deliberately: the union comes back in two
runs rather than one order, `load_traps` promises traps "in file
order", and `--cached` prints one line per stage during a merge
conflict.

The parameter `tracked` becomes `present` everywhere it is threaded, and
the four messages stop naming the manifest:

```text
binds: '<glob>' matches no file in the working tree
detail: '<path>' is not a file in the working tree
doc: '<path>' is not a file in the working tree
```

Not "matches no file here" — the finding line already opens with the
record's own path, so "here" would read as "in this record".

**roady's mover marks intent-to-add before the move.** One extra git
call, unconditional, no branch on whether the source is tracked:

```python
_git_output(root, "add", "--intent-to-add", "--", str(source))
_git_output(root, "mv", str(source), str(destination))
```

`move_tracked` becomes `move_path`, because a function called
`move_tracked` that moves untracked directories is the next reader's
trap.

### Shapes rejected on the way

```text
git check-ignore / git status --porcelain per path
    N calls where one answers, and status --porcelain still has to be
    joined against ls-files for the unchanged tracked files

a filesystem walk when root is not a working tree
    a second, weaker definition of one concept: ignoring cannot be
    honoured without git, so the _gen/** reason would not hold under
    the fallback. These commands already refuse a non-working-tree

os.rename + git add, instead of add -N + git mv, in roady
    it writes around git, contradicting a property roady's
    repository.py docstring states about its two writers, and it needs
    a trackedness query anyway to know which path to take

keeping tracked_files beside present_files
    nothing would call it in either tool
```

## Files to Modify

### cairn

```text
bin/cairn_lib/repository.py       present_files; the module docstring's
                                  "what does this repository track?",
                                  and its sentence about roady's module
                                  moving tracked files
bin/cairn_lib/arch/cli.py         import + _load; the module docstring's
                                  "joins them against what git tracks"
bin/cairn_lib/adr/cli.py          import + the call at :240
bin/cairn_lib/context/cli.py      import + the call at :73
bin/cairn_lib/arch/checking.py    parameter; the docstring's rule table
                                  (coverage, docs, traps); two messages
bin/cairn_lib/adr/checking.py     parameter; _path_rules' two messages
bin/cairn_lib/arch/imports.py     parameter; the reason block at :21
                                  becomes "ignored files"; _tracked ->
                                  _in_sources; _source_files' and
                                  _statements' docstrings
bin/cairn_lib/arch/ports.py       parameter and its docstrings
bin/cairn_lib/arch/traps.py       parameter; "walks every tracked
                                  markdown file" in the docstring
bin/cairn_lib/arch/loading.py     parameter; "needs the tracked file
                                  list" in the docstring
bin/cairn_lib/arch/model.py       the two docstrings at :110 and :138
bin/cairn_lib/adr/globs.py        :107, what the cache is sized against
bin/cairn_lib/configuration.py    :19, "the tracked file list" in the
                                  list of what a project holds
bin/tests/test_repository.py      new: present_files against temporary
                                  git repositories
bin/tests/test_arch.py            names, assertions, the trap-walk claim
bin/tests/test_adr.py             names and the two message assertions
doc/reference/arch.md             the rule table, "An untracked file"
                                  -> ignored, the glob/markdown/backstop
                                  paragraphs (:54, :118, :122, :147,
                                  :165, :170, :310)
doc/reference/adr.md              :59, the `paths` row at :214, :428
doc/reference/context.md          :127, "binds nothing tracked"
doc/architecture/slices/schema.yml   owns: and the may_depend_on prose
doc/architecture/traps/schema.yml    the `scanned:` description
bin/tests/project/doc/architecture/slices/schema.yml   the fixture's own
bin/tests/project/doc/architecture/traps/schema.yml    copies, :97/:231
                                  and :99/:101 — the suite reads the real
                                  schema with one substitution, but the
                                  fixture's copies are what a reader of
                                  the fixture project sees
```

### roady

```text
roady/bin/roady_lib/repository.py    present_files; move_path with the
                                     intent-to-add step; the module
                                     docstring's two paragraphs
roady/bin/roady_lib/task/cli.py      import + the call at :352
roady/bin/roady_lib/task/tiers.py    the import, the call, the docstring
roady/bin/roady_lib/task/paths.py    _lines' docstring at :141: git no
                                     longer lists a file deleted from the
                                     working tree, so half its stated
                                     reason is gone. The tolerance stays
roady/bin/tests/test_task.py         the new claims, and the stale
                                     docstring at :1381
roady/skills/task-create.md          the sentence at :191 naming the
                                     mover as the reason for the commit
roady/doc/reference/task.md          :553, :963, :1041
roady/doc/toolbox.md                 :225
roady/README.md                      :230
```

## Task Checklist

1. Establish the baseline: both suites green, `bin/cairn adr check`
   clean, and the grep counts the done gate will move.
2. Write `present_files` in cairn's `repository.py` and a new
   `bin/tests/test_repository.py` for it. Claims, each against a
   temporary git repository:
   - a file written and never staged is in the answer
   - a path the index holds that the working tree has not got is not
   - a path a `.gitignore` covers is not
   - the answer is sorted, whatever order git returned
3. Thread `tracked` -> `present` through cairn's three call sites and
   the six modules that take the parameter — `arch/checking`,
   `adr/checking`, `arch/imports`, `arch/ports`, `arch/traps`,
   `arch/loading`. No behaviour change in this step.
4. Rewrite the four findings and the docstring rule tables so no
   finding, and no docstring *about the join*, names what git tracks.
   `configuration.py:43` and `:131` are about a file being tracked in
   the ordinary sense and stay as they are.
5. Rewrite `imports.py`'s recorded reason to be about ignoring. Claim:
   an import into an ignored directory still resolves to nothing.
6. Point `load_traps` at the present set. Claims: a `trap:` block in a
   markdown file written this session is found and checked; a block
   under either declared exclusion is still neither trap nor finding.
7. Add the cairn claims to `test_arch.py` and `test_adr.py`, and rename
   the tests whose behaviour name says "tracked":
   - a record binding only a file written this session is no finding
   - a record binding only a path deleted from the working tree is a
     finding
   - an ignored path is invisible to `binds:`
8. Update cairn's docs, both schemas, and the fixture project's copies
   of both, until the `tracked markdown` gate is empty.
9. roady: `present_files`, and `path_references` reading it. Claim: a
   task named by its path in a file written this session is reported by
   `task check`.
10. roady: `move_tracked` -> `move_path`, with the intent-to-add step.
    Claims:
    - a task directory git holds nothing of moves
    - a move of a tracked directory still shows as a rename
    - an uncommitted status edit is still not staged by the move
    - the transition that follows a move still commits the content
11. Correct `test_task.py:1381`'s docstring and `task-create.md:191`:
    the commit stays, but its reason is the shared board, not the
    mover.
12. roady's docs.
13. Run the done gate. Two commits: cairn takes `Closes F075`, roady
    names F075 in the body without a keyword.

## Boundaries

- **Do not add a filesystem-walk fallback for a non-git directory.**
  `_git_output` raising there is today's behaviour and stays. Ignoring
  cannot be honoured without git, and a second definition of "present"
  would quietly break the `_gen/**` reason.
- **Do not weaken `imports.py`'s recorded exclusion into a hard-coded
  path list.** The mechanism is `--exclude-standard`; the docstring
  changes to say so, and `frontend/lib/_gen/**` stays out because git
  ignores it.
- **Do not change the `if not present: return` guards' semantics.** An
  empty list still means "say nothing", not "everything is missing" —
  four rules and `crossings` rest on it, and it is what lets the unit
  tests ask a rule without a git repository.
- **Do not touch `commit_paths`' pathspec discipline** in roady's
  `repository.py`. The shared-store reasoning there is unrelated and
  load-bearing; the mover is the only writer this task changes.
- **These passages say "tracked" correctly and stay.** They are about
  staging and cleanliness, not about the join, and a sweep for the word
  would falsify all three:

  ```text
  roady/bin/roady_lib/repository.py:461   commit_paths stages untracked
  roady/doc/reference/task.md:604         files because a pathspec
                                          commit ignores them
  roady/doc/reference/task.md:858         accept's unclean-tree rule
                                          counts an untracked file
  roady/doc/reference/task.md:~577        the "Before this" paragraph is
                                          history and stays history
  bin/cairn_lib/configuration.py:43       the friction store would have
                                          to be tracked
  bin/cairn_lib/configuration.py:131      the audit ledger is tracked
  ```
- **Do not remove `roady task new`'s commit.** The mover no longer
  needs it, but the shared board still does — every worktree reads that
  store. Only the sentence naming the mover as the reason changes.
- **Do not branch `move_path` on whether the source is tracked.**
  `git add -N` is a no-op for tracked paths (verified), and one path
  through git is a property roady's `repository.py` docstring states.
- **Do not add files to `bin/tests/project` to make a case reachable.**
  It is a fixture whose registries are asserted whole; the new cases
  belong in temporary git repositories, the way roady's `OrganizeTest`
  builds one.
- **Do not touch `arch usage`, `adr audit`, `adr graph` or `context`
  beyond the rename.** None of them changes what it answers.
- **Do not rename schema keys, `Configuration` fields, or the trap
  format.** The rename is a Python name and four finding messages.

## Definition of done

```sh
python3 -m unittest discover -s bin/tests                  # all green
(cd roady && python3 -m unittest discover -s bin/tests)    # all green
bin/cairn adr check                                        # no findings

grep -rn --include=*.py "tracked_files\|move_tracked" bin roady/bin
                                                           # nothing
grep -rn --include=*.py "no tracked file\|not a tracked file" bin
                                                           # nothing
grep -rn --include=*.py --include=*.md --include=*.yml \
     "tracked markdown" bin doc                            # nothing
grep -c "def present_files" bin/cairn_lib/repository.py \
        roady/bin/roady_lib/repository.py                  # 1 and 1
```

Baseline at preparation: 413 cairn tests, 455 roady tests, `adr check`
clean, the three greps at 23, 8 and 6 lines, and `present_files` at
0 and 0. `--include` matters: `__pycache__` holds the docstrings
as bytes and a bare `grep -rn` reports the `.pyc` as a binary match.

**There is deliberately no gate over the word "tracked" at large.**
Three passages use it correctly and one is history — the Boundaries
name all four — so a zero-result sweep would be a gate that demands its
own violation. Whether a docstring still describes the join as reading
the index is the reviewer's read, and the acceptance criteria are where
it is claimed.

The fixture-project check `arch check` runs against is inside cairn's
suite (`test_check_over_the_fixture_project_finds_nothing`); there is no
separate command for it, because `bin/cairn arch check` over cairn
itself errors — cairn declares no registries of its own.

## Risks

```yaml
order:      the union comes back others-then-cached, not sorted, and
            load_traps promises traps in file order. Sorting in
            present_files is what stops a reordered findings list
duplicates: --cached prints one line per stage during a merge
            conflict; the same sort de-duplicates
fixture:    a stray file left in bin/tests/project now counts, and the
            coverage rule would report it. A failing backstop naming a
            path nobody wrote is this, not the change
add -N:     git add refuses a pathspec whose every match is ignored, so
            a wholly ignored source directory would now fail differently.
            A task directory in the store is never ignored
scan cost:  the import scan and roady's reference scan open every file
            they are handed, so an untracked tree of source files is
            read where it was skipped before. Ignored paths are still
            free
hook:       cairn's suite drives git for the first time.
            .githooks/pre-commit already runs both suites under
            `env -u GIT_DIR ...` for exactly this reason, so no hook
            change is wanted
```
