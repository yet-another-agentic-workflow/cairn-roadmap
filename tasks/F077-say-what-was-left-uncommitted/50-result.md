# Result

## Commit

On `feat/F077-say-what-was-left-uncommitted`, tip **a4dab98**, four
commits: three made by the executor under the lead's brief, and the
lead's `a4dab98` on top, which makes `task new`'s 00-meta.yml line say
`place` commits it only when it changes the milestone. The first,
09f92ef:

```text
feat(roadmap): say what each store write carried, and what it left

Each command committed a different subset of what it wrote and none
said which, so a plan left for the maintainer's read looked the same as
a forgotten write. Every writer now prints the files its commit carried
and what git still shows, with the command that commits each. place
commits the lists and the field it changed; a transition takes the
task's directory in every tier, so a move organize staged no longer
leaves its deletion behind.

Closes F077
```

The second, 78c69d4, rework round 1 (no footer; 40-log.md has it):

```text
fix(roadmap): say what place left of the task, and run what organize prints

F077's rework. place read what it left over the files it wrote alone,
so it said "left nothing" over a filled description or a hand edit to
00-meta.yml; it now reads the task's directory and names the next
transition. organize printed both sides of a move for a task no commit
ever held, a line git refused; it names the sides git shows. A carried
deletion read as a file the commit holds; it is marked. place --milestone
none on an unplaced task crashed; it is a no-op. The nested-store and
untracked-directory readings get the tests that hold them, and the
docs stop naming tasks that have landed.
```

The third, 8c01c1c, rework round 2 (no footer):

```text
fix(roadmap): stop calling files unchanged while git shows them left

F077's rework, round 2. A write that committed nothing printed "its
files are unchanged" without reading git, so a no-op place beside an
edit to the task's 00-meta.yml, or to the list it would have written,
claimed both halves falsely. The left half is now read on a no-op too;
with something left the sentence drops the claim and the left lines
follow. A transition commits the whole directory, so it never left
anything to name; its tests pin that.
```

## Summary

Every command that writes the store now prints, under its commit line,
what the commit **carried** and what it **left** — both read back from
git after the write, never predicted:

```text
<store>: committed 9f21ab0
  carried 00-meta.yml, 30-plan.md, 40-log.md, 50-result.md
  left nothing
```

A carried name the commit deleted reads `gone.md (deleted)`; both sides
of a move are one name and not a deletion. `left` covers the paths
written and the task's directory in every tier, so `place`, which
commits less than the directory, names a filled description it left.
A left file names what commits it — the task's next transition by its
status (backlog → `ready`, ready/blocked → `start`, in-progress →
`review`, review → `accept`) — or, for a finished task or a file outside
the task's directory, "no roady command commits it" and the pathspec
commit that would, naming only the sides git knows. `task new` adds which command commits each file once
filled (the metadata `task place`, the description `task ready <ID>`);
`accept --dry-run`, both paths, prints `would carry …`; `organize`, which
still commits nothing, prints one `left` line per move with its next
transition.

`task place` commits (the maintainer's decision, #7): the files whose
text it changes — the list it leaves, the list it joins, the task's
`00-meta.yml` when the milestone changes — in one pathspec commit as the
store's identity, `chore(roadmap): place <ID>` with the title. A
placement that changes no file commits nothing and says so, exit 0 —
`--milestone none` for a task in no milestone included.

A transition's commit now names the task's directory in **every tier**
(#8), so a move `organize` staged rides the next transition both sides;
before, a transition that did not move the task left the deletion staged
and the store's HEAD holding the task in two tiers.

Where to look: `task/carried.py` (the classification), `cli.py`'s
`_account`, `_read_account`, `report_committed`, `report_left`,
`_run_place` and its helpers, `Transition.paths`.

## Changes

```yaml
roady/bin/roady_lib/task/carried.py (new):
  account(), carried_names(), left_behind(), left_by_a_move(),
  would_carry(); pure — reads, writes, stages and commits nothing
roady/bin/roady_lib/repository.py:
  readers committed_files(), committed_deletions(), uncommitted_files(),
  files_under(), through _git_output so the hook-variable handling
  applies; module docstring
roady/bin/roady_lib/task/transition.py:
  NEXT_TRANSITION and next_command() (#6), TIERS, tier_directories(),
  Transition.paths across every tier (#8), titled_message(); docstrings
roady/bin/roady_lib/task/cli.py:
  report_committed/report_left shared by new, ready, start, review, both
  accepts and place; organize's left lines; place's commit; new's
  filled-next lines; would-carry on both dry runs; module docstring,
  add_group's and place's descriptions
roady/bin/roady_lib/task/accept.py:
  _transition_of renamed as_transition (cli reads the commit back by it)
roady/bin/tests/test_store_report.py (new): 41 tests, below
roady/README.md: repository.py's writes, "an amend" -> "a pathspec
  commit" (rework)
roady/CLAUDE.md, the reference: the hook-variable paragraphs keep the
  reasoning and drop the F077/F080 references (rework)
roady/doc/reference/task.md:
  intro's list of writers; task new example and "What it does not do";
  task organize (left lines, the move rides the next transition); task
  place (example, "It commits what it changed", no-op, why no dry run);
  "The commit names the task's directory in every tier"; new section
  "It says what it carried, and what it left"; accept examples, dry run,
  merged example; "The whole task directory rides the commit"; Structure
roady/WORKFLOW.md:
  the two-repositories paragraph names place and the report; create row
  (skeleton by new, fields and order by place, description until ready);
  ready, review and accept rows say what the commit carries
roady/CLAUDE.md: "Writing to a store" — every writer reports through the
  shared printers; organize commits nothing; place commits what it
  changed; no transition commits a milestone list
roady/skills/task-create.md: place moved from § 3 to a new § 6, last,
  after § 5's scores; Output says what new and place commit and that the
  description waits for roady task ready <ID>; version 2.2 -> 2.3
```

## Tests

`test_store_report.py`, driving `main([...])` from a temporary worked
repository with a sibling store; one test per claim:

```yaml
no git:
  - the status -> next transition table over all eight statuses; final
    statuses answer none
  - Transition.paths: every tier, source first, moving or not
  - carried names: both sides of a move are one name; a file outside by
    its store path, last
  - left: inside -> next transition; outside or finished -> none, with
    its pathspec; a move git shows nothing of is not left
  - would_carry: a move carries every file; an in-place status change
    only what changes
against git:
  - ready, start, review: carried equals the files HEAD holds (untracked
    plan included), left nothing, store status empty
  - new: carries both files, left nothing, names roady task place and
    roady task ready <ID>
  - nothing to commit: the one sentence, no account lines
  - another task's staged change: not committed, not named, still staged
  - a file the task's .gitignore excludes: not named
  - organize: one left line per move, start for a ready task, "no roady
    command commits it" with the pathspec for a done one
  - organize then start (no move): HEAD holds the task in one tier,
    nothing staged
  - place into a milestone: exactly the list and the field, author the
    board, subject "chore(roadmap): place T005", carried both, left
    nothing
  - place between milestones: both lists and the field, one commit
  - a reorder: the list alone; a hand edit to 00-meta.yml stays " M"
  - a no-op placement over a hand-edited list: nothing to commit, HEAD
    unchanged, the edit still uncommitted
  - another task's uncommitted file: not committed, not named
  - a refused place: exit 2, nothing written or committed
  - accept: carries the untracked log and result; the archived plan is
    the corrected one written after the last commit
  - accept --dry-run: writes nothing in either repository; would carry
    equals what the real run then carries
  - a landing stopped at the merge: no account lines, no commit line,
    the "what is left to do" block on stderr
  - accept of work main holds: the same two halves; its dry run's would
    carry equals the real run's carried
rework round 1:
  - pure: a move's pathspec names only the sides git shows; a name
    every side of which was deleted says so, a moved one does not
  - ready over a deleted and a renamed file: "gone.md (deleted)",
    "new.md", "old.md (deleted)", each once
  - organize of a never-committed cancelled task: the printed commit
    line runs, exit 0, the store clean
  - place over a filled description: the left line names roady task
    ready T005; the reorder test asserts its left line (start T001)
  - place --milestone none of an unplaced task: nothing to commit,
    exit 0, HEAD and status unchanged
  - accept --dry-run with an untracked art/x.txt, and with a deleted
    plan: would carry equals the real run's carried
  - nested store (doc/roadmap): a transition's carried names; accept
    --sha --dry-run equals the real run
```

Mutations behind the load-bearing tests, each failing the test it
targets (details in 40-log.md): M1 old `Transition.paths` → the organize
ride test fails exactly as probe 2 described; M2 place without the text
comparison → the no-op test commits the hand edit; M3 `commit_paths`
without its staging (B018's shape) → start, review and new show the plan
missing from carried; M4 `would_carry` without the move's files → both
dry-run tests; M5 no de-duplication → 7 failures; M6 table entry →
table test; M7 organize without left lines → organize test; M8 an
account line on a stopped landing → that test; M9 place never commits →
4 place tests. Rework round 1's ten (M1a–M9 in 40-log.md: place's left
half emptied or read over the written paths only, `--relative`,
`removeprefix`, `--untracked-files=all`, the move pathspec, the deleted
mark, the dry run's missing files, `max()`'s default, any-side deletion)
each fail at least one test.

Checked by reading the skill against the command, not by a test:
task-create's steps in order — § 3 `new` (skeleton committed), fields
and description filled, § 4 and § 5, § 6 `place` (field and order
committed) — leave only `10-description.md` modified in the store, and
since rework round 1 `place`'s `left` line says so.

Done gate:

```yaml
roady suite:  Ran 692 tests, OK (baseline 649; 680 after 09f92ef,
              690 after 78c69d4)
cairn suite:  Ran 645 tests, OK (baseline 645)
"git diff --name-only BASE -- ':!roady'":           nothing
forbidden writers (placement, tiers, new, landing, roady_lib/cli.py,
  configuration.py):                                nothing
test_task.py: not changed at all, so 0
WORKFLOW.md "milestone's order **uncommitted**, until": nothing (was 15)
reference 'no roady command commits':               3 (was 0)
reference 'chore(roadmap): place':                  1 (was 0)
reference 'stages nothing':                         nothing (was 454)
reference 'left nothing':                           7 (was 0)
roady/CLAUDE.md 'carried':                          2 (was 0)
task-create 'roady task ready':                     4 (was 0; 3 at 09f92ef)
bin/cairn adr check:                                no findings
roady task check (worktree):                        no findings
```

## Documentation

Updated: the reference, WORKFLOW.md, roady/CLAUDE.md, roady/README.md
and the task-create skill, as listed above. Left alone on purpose: `doc/toolbox.md` (T025's;
nothing there is made false — its organize entry says the move "lands in
one commit", which the next transition now makes true both sides); the
`## Tests` sections (T026's); `task-update` and `task-split`, which call
`place` and say nothing about what it commits.

## Steps the lead's brief took over

- `roady task start F077` and `roady task review F077`: not run; the
  lead handles the board.
- The store commit of this directory: not made; the lead commits the
  store.
- The worked repository's commits: made by the executor on the task
  branch (09f92ef, and 78c69d4 for rework round 1), as the brief
  permits, through the tracked hook.

## For the lead: store rule sentences this makes true or false

```yaml
00-RULES.md, "What the roadmap tooling may not do", "stage or commit
outside its own paths":
  now incomplete — the list of committers names new, ready, start,
  review and accept, not place. place commits, limited by pathspec, the
  milestone list(s) it changed and the task's 00-meta.yml when the
  milestone changes. "commit their one task's directory" stays true; it
  is now that directory in every tier.
00-RULES.md, "commit or push on the maintainer's behalf": unchanged by
  this task (place commits as roady, like the others).
00-RULES.md, "Milestone and order change together":
  missing that place commits the two together, "chore(roadmap): place
  <ID>", and that a placement changing no file commits nothing.
00-RULES.md, under "move: roady task organize": "It has no precondition
  on the working tree: it follows an uncommitted status edit, which is
  how the two land in one commit." — still true; could add that organize
  commits nothing and prints a left line per move naming the transition
  that commits it, which takes the task's directory in every tier.
instructions.md, line 33: "roady task organize moves the directory, in
  the same commit as the status edit" — loose: organize commits nothing;
  the move rides the task's next transition's commit.
instructions.md, "Updating Metadata", the place bullet: "which writes
  the field and the milestone's tasks: order together" — true; now also
  commits them.
new sentence wanted, beside the committers list: every writer prints
  what its commit carried (a deletion named as one) and what it left
  uncommitted of the task's directory and the files it wrote, and what
  commits each left file.
00-RULES.md, "cairn is read-only over the roadmap entirely": true; keep.
```

## Follow-up

- The hook variables are still dropped from every call but the scan's.
  Narrowing that to the store's calls (a flag through `transition.py`
  and `landing.py`) is now possible and was not done; roady/CLAUDE.md
  and the reference say so (rework round 1 dropped their F077/F080
  references).
- (Closed in rework round 2, 8c01c1c: a no-op that leaves something
  under the task's directory, or in a list it would have written, no
  longer says "its files are unchanged"; it prints the left lines.)
- A re-placement by `task-update` into another milestone commits the
  task's `00-meta.yml` with any uncommitted preparation edits in it (the
  plan's Risk); the `carried` line names the file, not the lines.
