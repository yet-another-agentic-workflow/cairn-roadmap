# Plan

# Analysis

## What picking an id costs today

There is no command. `task-create.md` tells the agent to "assign a
semantic id from `schema.yml`", and the agent works it out by listing the
task directory it happens to be standing in. Three worktrees stand in
three different ones, and none of them sees a task another agent created
an hour ago and has not committed.

The id space, measured across every ref on 2026-08-17:

```text
B  001..018      D  001..012      F  001..072      T  001..021   U  001..006
```

No gaps anywhere, and every number is three digits wide. So "the next
free id" and "one past the highest" are the same answer today, and the
rule only has to be decided for the day they diverge.

## What happens when two agents pick the same one

```python
# roadmap/loading.py:81
if task.id in tasks:
    warnings.append(f"... duplicate id '{task.id}' ... only the first is loaded")
    continue
```

The loser is dropped from the model, so it is on no board, in no CSV and
in no ranking. The warning that says so goes to stderr, and the board is
read on stdout. `B016` lived like that until someone noticed the
milestone had one slot for two tasks.

The invariant this breaks is in `schema.yml` — *"Task id MUST be
unique"* — and nothing enforces it.

## What git answers, and with which command

Verified against a throwaway repository with two branches, a second
worktree and a detached one, on 2026-08-17:

```text
git for-each-ref --format=%(refname) refs/heads refs/remotes
                                     every branch, local and tracking
git ls-tree -r -d --name-only -z <ref> -- doc/roadmap/tasks
                                     every directory that ref holds
                                     below the task directory, tiers
                                     included; NUL-separated
git worktree list --porcelain        records split by a blank line:
                                     worktree <path> / HEAD <sha> /
                                     branch refs/heads/<name>, or the
                                     bare word `detached` in its place
```

Three findings that shape the design:

```yaml
untracked_tasks_are_in_no_ref: >-
  a task directory created in a second worktree and not yet committed
  appeared in none of the refs. The filesystem scan of each worktree is
  the only source that finds it — and it is the B016 case exactly.
a_detached_worktree_has_no_branch_line: >-
  the reader must not require one. `worktree_holding` already tolerates
  this; the new reader has to as well.
the_sweep_is_free: >-
  5 refs over this repository, 258 directory names, 11 ms. Cheap enough
  that `task check` can run it on every commit. Measured again once
  built, over 8 sources of this repository: 26 ms, inside a `task check`
  that already spends 330 ms walking every tracked file.
ls_tree_answers_with_the_ancestors_too: >-
  `-d` lists the trees along the pathspec, so every ref answers with
  `doc` and `doc/roadmap` as well — and with those alone when the task
  directory is absent, rather than with nothing. The extraction filters
  by what a name means, so this costs three names per ref and no
  correctness; an emptiness check would have been wrong.
```

A committed task is found twice — once in its branch, once in the
worktree holding that branch. The two sources are a union, not a
sequence.

## What `schema.yml` already declares

Read back with PyYAML, whose mappings keep document order:

```text
task.required_files.00-meta.yml.required_fields
    id title status epic milestone abstract components depends_on
    impact confidence ease ICE evidence_confidence consistency
task.required_files.00-meta.yml.optional_fields
    legacy_id tags created updated owner ai_confidence
    ai_confidence_reason
files.10-description.md.required_sections
    Abstract Context Goal Acceptance Criteria Evidence
ids.*.prefix
    F T B D U        (`legacy` declares a `field`, not a prefix)
```

That order is the order every metadata file in this roadmap is written
in, and the `type:` of each field says whether an empty value is `[]` or
nothing — `list<string>`, `list<task_id>` against the rest. So the whole
skeleton, and the set of valid `--type` values, is a read rather than a
constant. The tool carries one list of its own, and only one: which
three optional fields a new task starts with.

## The contract `roadmap status` has to keep

```python
# roadmap/listing.py, module docstring
"Nothing else is printed to stdout, so every line of the output is a task."
```

A duplicate therefore appears as a **task line**, not as a summary line
appended to the board. That also fixes the harm the evidence describes:
the second task was missing from the board, and a summary line would
leave it missing.

`listing.py` already marks an id with `⚠` when a dependency is planned
too late, so the glyph and the column are established.

# Implementation Strategy

## One sweep, four sources, two consumers

```text
sweep(root, tasks_prefix) -> Sweep(sources, claims)

  Claim(task_id="F073", name="F073-allocate-ids",
        source="keepclone-agent1", kind="working-tree")

  kind="working-tree"  every worktree's doc/roadmap/tasks/**, on disk
  kind="branch"        refs/heads/* not checked out anywhere
  kind="remote"        refs/remotes/*
```

The reader answers with what it *looked at* beside what it found, and is
named for that. Counting the sources out of the claims would drop a
working tree holding no task directory, and then a sweep that saw one
checkout would be indistinguishable from a full one — which is the
silent truncation P001 forbids, in the one number that is evidence the
allocation is sound.

**A branch checked out in a worktree is read from that working tree and
not from its commit.** This is forced, not a preference: if both were
read, an agent fixing a collision by renaming its directory would still
be reported against its own last commit, and the finding would block the
commit that clears it. Reading the working tree makes the fix
committable. It is also the more truthful answer — the working tree is
what that branch commits next.

Two consumers, and they take different slices, which is the point of
`kind`:

```yaml
next_free:  every claim, remote refs included. P001: a filter that
            over-returns is safe, and a stale remote ref can only push
            the next id up, never down.
conflicts:  working-tree and branch claims only. A remote-tracking ref
            names a directory nobody here can rename, so reporting it
            would be a finding with no fix.
```

## The next free id is one past the highest

Not the lowest unused number. An id is permanent identity: filling a gap
left by a directory that was renamed or removed aliases two different
tasks in the history, and `git log --follow` then walks from one into
the other. There are no gaps today, so nothing changes now and the rule
is written down before it matters.

Three digits, as every existing id is. Past `999` the format simply
widens; no id is ever reused to avoid it.

## The skeleton is derived, and refuses rather than guessing

```python
fields  = schema["task"]["required_files"]["00-meta.yml"]
order   = list(fields["required_fields"]) + SKELETON_OPTIONAL
heads   = schema["files"]["10-description.md"]["required_sections"]
```

`SKELETON_OPTIONAL = ("created", "ai_confidence", "ai_confidence_reason")`
is the tool's one list. `created` because the command knows the date, the
other two because `task-create` requires them of every new task. Not
`legacy_id`, which `schema.yml` says is never assigned to a task created
here; not `tags`, `updated` or `owner`, which a task acquires later if at
all. A test asserts all three are in `optional_fields`, and that the
emitted file parses back to exactly `order`.

A missing key in `schema.yml` raises. Half a metadata file is worse than
none, because the half that is there looks complete.

What comes out:

```yaml
id: F073
title: "Allocate task ids across every branch and worktree"
status: backlog
epic:
milestone:
abstract:
components: []
depends_on: []
impact:
confidence:
ease:
ICE:
evidence_confidence:
consistency:
created: 2026-08-17
ai_confidence:
ai_confidence_reason:
```

`[]` where the declared type starts with `list<`, empty otherwise. Four
values the command knows, thirteen the agent fills — `schema.yml`
declares fourteen required fields and the skeleton adds three optional
ones. No score is invented: an empty field is a question, a `5` is an
answer nobody gave.

The description is the title, then the five headings, each with nothing
under it.

## The duplicate is loud twice

**On the board.** The loader keeps the loser instead of dropping it, in
`Roadmap.duplicates`, and `status_lines` emits it as its own line
directly after its twin, with `⚠` on both ids:

```text
v1  ⚠B016  done     Read-only editor, keyboard and disabled controls
v1  ⚠B016  backlog  Reset the pull cursor on re-enrolment
v1   B017  done     Wrap the title and move on to the body
```

Four fields on every line, so `grep` and `awk` still work. Marking both
sides rather than the loser alone keeps each line readable on its own.
Ordering never sees a duplicate — `status_lines` interleaves them — so
`ordering.py` and `ranking.py` are untouched.

**In `task check`.** A third finding kind, over the sweep's claims,
which reports the cross-worktree case the board cannot see because the
board renders one checkout:

```text
F073: claimed as F073-alpha (agent-one, working tree) and F073-beta
      (refs/heads/two, branch)
```

Id first, where the other two finding kinds are path first — because
there is no single path to name, and because the rule this repository
runs on is that a task is named by its id.

One claimant per **directory name**, and not per source. A committed task
is claimed by every working tree and every branch carrying it — eight
sources here — and naming all of them buries the one directory that is
the odd one out in a line nobody can read. Of the sources holding a name,
a working tree's is the one named: that is where the directory can be
renamed, while a branch nobody holds has to be checked out first.

Exit `2`, like every other finding, so the pre-commit hook blocks a
commit while a duplicate stands.

The loader's stderr warning stays: it is a consistency warning like the
others, `--quiet` covers it, and `roadmap overview` has no other channel.
Its wording changes, because "only the first is loaded" stops being true.

## Where the code goes

```text
bin/cairn_lib/
├── repository.py         + branches(), tree_directories(),
│                           worktrees(); worktree_holding()
│                           refactored onto the shared record parser
├── roadmap/
│   ├── schema.py    NEW    load_schema(); meta_fields(),
│   │                       description_sections(), id_prefixes()
│   ├── loading.py          keep the loser instead of dropping it
│   ├── model.py            Roadmap.duplicates, duplicates_of(id)
│   └── listing.py          a duplicate is its own marked line
└── task/
    ├── ids.py       NEW    TASK_ID, Claim, parse_id(), format_id(),
    │                       sweep() — the only reader — next_free(),
    │                       conflicts()
    ├── new.py       NEW    Allocation, allocate(), render_meta(),
    │                       render_description(), create() — the only
    │                       writer
    ├── paths.py            imports TASK_ID from ids.py
    └── cli.py              the `new` command; check's third finding
```

`worktrees()` answers with a record per working tree — its path and the
branch it holds — because the sweep needs both: the path to scan its
files, the branch to know that ref is already covered. A reader returning
that pair is not returning roots.

`ids.py` keeps the split `accept.py` established: one reader at the top,
pure functions under it, so `next_free` and `conflicts` are tested
against a list of `Claim` with no git repository at all. `new.py` keeps
it too — `render_meta` and `render_description` are pure, `create` is the
only thing that touches disk.

`TASK_ID` moves from `paths.py` to `ids.py`, which is now the module that
owns what a task id looks like; `paths.py` imports it. `ids.py` imports
nothing from `paths.py`, so there is no cycle.

`schema.py` sits beside `loading.py` because `schema.yml` is a roadmap
file, and it is read the same way — one function, `RoadmapError` when the
file will not parse or does not declare what was asked for.

## What it prints

```text
$ bin/cairn task new --type F --slug allocate-ids --title "Allocate ids"
F073: next free F; 4 branches and 4 working trees claim 258 ids
  doc/roadmap/tasks/backlog/<id>-<slug>/00-meta.yml        13 fields empty
  doc/roadmap/tasks/backlog/<id>-<slug>/10-description.md  5 sections
next: fill them; doc/roadmap/skills/task-create.md says what each means
```

`--dry-run` prints the same block with `would create` on the two paths
and writes nothing — `accept`'s rehearsal, and the criterion that the
allocation is verifiable without writing.

Counting the sources out loud is P001's "no silent truncation": the
number is how the reader tells a full sweep from one that saw a single
checkout.

## Shapes rejected on the way

| Rejected | Because |
| --- | --- |
| a hard-coded field list in `new.py`, tested against `schema.yml` | the test turns drift into a red suite, but two copies still have to be edited together; the schema declares the order already |
| the lowest unused id rather than one past the highest | it re-uses the id of a task that was renamed away, and an id is permanent identity |
| a summary line appended to the board | breaks `listing.py`'s contract that every stdout line is a task, and leaves the second task off the board — the harm the evidence describes |
| `roadmap status` exiting non-zero on a duplicate | `status` answers "where does everything stand"; refusing is `check`'s job, and `check` is the one the hook runs |
| a separate `cairn task next-id` | `--dry-run` answers it, and the command tree in `bin/README.md` has no such node |
| reading a checked-out branch from its commit as well as its working tree | the finding would then survive the rename that fixes it, and block the commit that would clear it |
| reporting a conflict against a remote-tracking ref | nobody here can rename a directory inside someone else's push; a finding with no fix |
| a lock, or a claims file | state that goes stale. The sweep is derived and costs 11 ms |
| `task new` staging the files it wrote | the never-list keeps this tool out of the maintainer's index except where a move needs it; new files show up in `git status` on their own |
| `task new` refusing while an unrelated duplicate stands | it would block creating a task on a defect that has nothing to do with it |
| carrying duplicates into `roadmap overview`'s CSV | the CSV is a generated view keyed by id; the board and `check` are the two places the criterion names |
| a `--roadmap` flag | `organize`'s reason: it writes this repository's tree and reads this repository's refs |

# Files to Modify

## The tool

| File | Why |
| --- | --- |
| `bin/cairn_lib/roadmap/schema.py` | new: read `schema.yml`, and refuse when it does not declare the shape |
| `bin/cairn_lib/task/ids.py` | new: what an id is, the sweep, the next free one, the conflicts |
| `bin/cairn_lib/task/new.py` | new: the allocation, the two rendered files, the one write |
| `bin/cairn_lib/repository.py` | `branches`, `tree_directories`, `worktrees`; one record parser under `worktree_holding` |
| `bin/cairn_lib/roadmap/loading.py` | keep the loser, and reword the warning |
| `bin/cairn_lib/roadmap/model.py` | `Roadmap.duplicates` and `duplicates_of` |
| `bin/cairn_lib/roadmap/listing.py` | the duplicate line and its marker |
| `bin/cairn_lib/task/paths.py` | `TASK_ID` comes from `ids.py` |
| `bin/cairn_lib/task/cli.py` | the `new` command, its output, check's third finding |
| `bin/tests/test_task.py` | the sweep, the allocation, the skeleton, the conflicts |
| `bin/tests/test_listing.py` | a duplicate renders as its own marked line |

## The documents

| File | Why |
| --- | --- |
| `bin/doc/task.md` | a `task new` section, the command table, the third finding, the structure tree, the tests note |
| `bin/doc/roadmap.md` | what a marked line on the board means, and the reworded warning |
| `bin/README.md` | `new` stops being planned; `repository.py`'s line |
| `doc/roadmap/00-RULES.md` | the id-allocation section says what is true once this ships |
| `doc/roadmap/skills/task-create.md` | step 3 and Output name the command instead of describing the directory to write by hand |

`schema.yml` is read, never edited: this task adds no field and changes
no shape.

# Task Checklist

1. `repository.py`: `branches(root)`, `tree_directories(root, ref,
   prefix)`, `worktrees(root)`. Pull the porcelain record loop out
   of `worktree_holding` so both readers parse it once, and tolerate a
   `detached` record.
2. `roadmap/schema.py`: `load_schema(root)`, plus `meta_fields`,
   `description_sections` and `id_prefixes` over it. Every accessor
   raises `RoadmapError` naming the key it wanted.
3. `task/ids.py`: `TASK_ID`, `Claim`, `parse_id`, `format_id`,
   `sweep(root, tasks_prefix)`, `next_free(claims, prefix)`,
   `conflicts(claims)`. Point `paths.py` at `TASK_ID`; its own tests
   stay as they are. The tasks directory is an argument rather than a
   constant here — `paths.py` imports from `ids.py`, so `ids.py` cannot
   import `repository_relative` back.
4. `task/new.py`: `Allocation`, `allocate(sweep, schema, prefix, slug,
   title, created)`, `render_meta`, `render_description`,
   `create(roadmap_root, allocation)`. `allocate` is handed both reads
   rather than doing them: the sweep's root is the repository's and the
   schema's is the roadmap's, and a function taking both roots would be
   a function of nothing. `create` refuses when the directory exists.
5. `roadmap/loading.py`, `model.py`, `listing.py`: keep the loser,
   carry it on `Roadmap`, render it after its twin with `⚠` on both.
   Reword the warning — "only the first is loaded" is no longer true.
6. `task/cli.py`: register `new` with `--type`, `--slug`, `--title`
   and `--dry-run`; validate the type against `id_prefixes()` and the
   slug against its pattern; add the conflict finding to `check` and
   its line of advice on stderr.
7. Tests, against a temporary `git init` tree with `user.name` and
   `user.email` set locally — never against this repository:
   * `next_free` and `conflicts` over a list of `Claim`, with no git:
     one past the highest, a gap left alone, an unknown prefix
     starting at `001`, two names for one id, the same name twice
     from three sources being no conflict, a remote-only pair being
     no conflict;
   * `claims` against a temporary repository with two branches, a
     second worktree and a detached one: the untracked directory in
     the second worktree is found, the checked-out branch contributes
     its working tree and not its commit, the detached worktree
     contributes its files and no ref;
   * `render_meta` — the field order equals `schema.yml`'s, the three
     known values are set, list types are `[]`, everything else is
     empty, and the result parses back as a mapping;
   * `SKELETON_OPTIONAL` is a subset of the schema's `optional_fields`;
   * `render_description` — the title, then the five headings from
     `schema.yml`, in order;
   * `load_schema` raising when a declared key is absent;
   * `create` end to end against a temporary roadmap: the directory,
     both files, and a refusal when it is already there;
   * `--dry-run` writes nothing;
   * a slug with a capital or a space, and an unknown `--type`, are
     rejected before anything is read;
   * the loader keeps both of a duplicate pair, and `status_lines`
     renders the second directly after the first with `⚠` on both;
   * `check` reports a conflict, and exits 2.
8. `bin/doc/task.md`, `bin/doc/roadmap.md`, then `bin/README.md`.
9. `00-RULES.md`: the allocation section, in the present tense the rest
   of that file uses.
10. `task-create.md`: step 3 and Output name `bin/cairn task new`, and
    say that the fields arrive empty and are the agent's to fill.
11. The done gate below.
12. Carry anything the preparation or the execution learned into
    `50-result.md`'s Friction section. The log stays append-only.
13. Propose one `feat(meta)` commit message, footer `Closes F061`.

# Boundaries

* **Nothing in `bin/` may commit, push, or stage.** `task new` writes two
  files and stops. `organize` staging a rename is the one exception the
  never-list already carries, and this task does not widen it.
* **`schema.yml` is read, not written.** No field is added, no order
  changed, no `skeleton:` key introduced. If the derivation wants
  something the schema does not declare, the tool refuses and the gap is
  a finding for a later task.
* **No score, abstract, epic or milestone is invented.** `task new` fills
  `id`, `title`, `status` and `created`, and leaves the thirteen
  fields that need judgement empty. A default score would be indistinguishable from a judged one.
* **Milestone placement stays out.** Writing `milestone:` and the
  milestone's `tasks:` order together is F063's `task place`; `task new`
  leaves both alone and does not touch `doc/roadmap/milestones/`.
* **`ordering.py` and `ranking.py` are not touched.** A duplicate is
  interleaved by `listing.py` after ordering has run. Nothing that ranks
  learns about duplicates, and `roadmap next` behaves exactly as it does
  today.
* **`Roadmap.tasks` stays keyed by id, and `Roadmap.task(id)` keeps
  answering with the first.** The loser is carried beside the dict, not
  in it. Re-keying the dict would reach `depends_on` resolution, the
  milestone lists, `overview` and `ranking`.
* **`task check`'s existing two finding kinds keep their wording, their
  order and their exit code.** The third is added after them.
* **The conflict check reads only what someone here can rename** —
  working trees and local branches that are not checked out. Not
  `refs/remotes`, not tags, not the stash, not the reflog.
* **No new dependency.** PyYAML and git, both already required.
* **`30-plan.md`, `40-log.md` and `50-result.md` must not spell a real
  task path.** This task sits in the working set, which the guard scans:
  write `doc/roadmap/tasks/backlog/<id>-<slug>/` or name the task by its
  id, as this plan does. The same applies to the examples in
  `bin/doc/task.md`.
* **Nothing under `frontend/` or `backend/`, and no other task's files.**

# Definition of done

```sh
python3 -m unittest discover -s bin/tests            # all green
bin/cairn task new --help                            # names --type, --slug,
                                                     # --title, --dry-run
bin/cairn task new --type F --slug a-probe \
    --title "A probe" --dry-run                      # F073, nothing written
git status --porcelain                               # unchanged by the line above
bin/cairn task new --type X --slug a --title A ; echo $?   # unknown type, 1
bin/cairn task new --type F --slug "Not A Slug" --title A ; echo $?   # 1
bin/cairn task check ; echo $?                       # "no findings", 0
bin/cairn task organize ; echo $?                    # "nothing to move", 0
bin/cairn roadmap status | wc -l                     # 129, unchanged
bin/cairn roadmap status 2>&1 >/dev/null             # no duplicate warning
bin/cairn roadmap next                               # still recommends
grep -c "new | path" bin/README.md                   # new is not planned
```

The dry run is the honest end-to-end read: it exercises the sweep over
all four worktrees and every ref of this repository, and prints the id
the next task will actually get. `task check` returning `0` afterwards is
the proof the conflict half is quiet when there is nothing to say — this
repository has no duplicate today, and the check runs on every commit
from the moment it ships.

# Risks

| Risk | What would show it |
| --- | --- |
| The conflict finding blocks the commit that would fix it | the reason a checked-out branch is read from its working tree rather than its commit; a test drives exactly that sequence |
| A slug renamed on one branch reads as a conflict against another | it does, and correctly — `schema.yml` says the slug should stay stable after creation. `git commit --no-verify` is the escape, as for every other finding |
| A remote-tracking ref holds a name nobody here can change | remote claims feed the allocation and not the conflict check, so it can raise the next id but never produce a finding |
| Two agents run `task new` in the same second | unsolvable without a lock, which was rejected. This is what the second half of the task is for: the collision is reported on the next `check` in either worktree, before either commits |
| `task check` grows slow enough to be felt on every commit | measured: 5 refs and 4 working trees, 11 ms, against `tracked_files` which already walks the whole repository |
| A worktree in the list no longer exists on disk | `git worktree list` prints prunable entries; the scan skips a path that is not a directory rather than raising |
| A worktree holds a branch whose roadmap has no `tasks/` directory | `ls-tree` over a missing path exits 0 with no output, and the filesystem scan finds nothing; verified |
| `schema.yml` is restructured and the derivation breaks silently | it cannot be silent: each accessor raises `RoadmapError` naming the key, and a test asserts the emitted field list equals the schema's |
| PyYAML reorders the schema mapping | it does not — mappings come back as `dict`, which keeps document order; asserted in the test that compares the rendered order to the schema's |
| A test creates a real task in this repository | `new` takes no `--roadmap`, following `accept`; every write test calls `create` against a temporary roadmap, and the CLI is exercised only on paths that refuse or rehearse |
| The `⚠` marker breaks a maintainer's `grep` | the id itself still matches; the glyph sits in front of it, as it already does for a dependency planned too late |
