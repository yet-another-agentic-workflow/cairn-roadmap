# Result — F080

## Commit

Committed on `feat/F080-start-and-accept-merged-work`, cut from `main`
at b8db7a2. Three commits: the task's (85359fc), the rework's
(18274ff, below), and the lead's `8315608` on top, which is the tip: it
says `<hash>` where a refusal points at `--sha` and pins a backlog
status in the working set to the refusal naming `task ready`. The
rework's:

```text
18274ffd4b49b6bc4526a22a19243418dfc05a99

fix(roadmap): keep start out of backlog and archive, and --sha to hashes

F080's rework, round 1. start read only the status line, so a hand
edit from backlog or done let it commit a plan nobody had read or pull
a task out of the archive; it now refuses by tier as well, and task
ready is what repairs a task left in backlog/.

accept's merged path recorded --sha as typed but took any revision, so
main, HEAD~1 or a tag were recorded and would name another commit
later; this repository's commit must now be a hash the resolved commit
begins with. A merge commit warned about a footer its merged commits
carried; HEAD@{1} was read as a repository. The behind-main refusal
now points at --sha for work main holds after a squash or cherry-pick.
```

The first, which carries the footer (its second paragraph's "moves the
directory even where the status already reads in-progress" is what the
rework withdrew):

```text
85359fcd91cbfdd75bad3e74a34a0abca3e41614

feat(roadmap): start a task in one command, and accept work main holds

Setting in-progress was a hand edit the harness refused, or one that
left the directory in the wrong tier until the pre-commit hook refused
every code commit; a task sent back from review had no way back.
task start sets it, moves the directory even where the status already
reads in-progress, and commits that task alone; backlog is refused and
sent to task ready, whose read it would otherwise skip.

accept refused a task whose branch reached main first, leaving it at
review. With nothing ahead of main, --sha naming this repository's
commit that main holds now records it and writes the store alone:
nothing merged, switched or deleted.

Closes F080
```

## Summary

- **`roady task start <ID>`** sets `in-progress` from `ready`, `review`,
  `blocked` or `in-progress` and commits that task's directory alone
  (`chore(roadmap): start <ID>`). It refuses by **tier as well as
  status**: status `backlog` or a directory in `backlog/` gets the
  refusal naming `roady task ready <ID>`; a directory in `archive/` or
  a status it does not take, the finished refusal. Exit 2, nothing
  written. Every status it takes lives in the working set, so `start`
  never moves a directory.
- **`transition.perform` moves whenever the directory is out of its
  tier**, not only on a status change (#10). `ready` and `review` get
  the repair; `ready` is what fixes a hand-set `in-progress` left in
  `backlog/` (D018), and `start` then has nothing to move. A status
  already in place is still not rewritten, and a task in its tier is
  still not moved.
- **`roady task accept <ID> --sha <repo>@<hash>`**, where `HEAD` has
  nothing ahead of `main`, records work `main` already holds: the store
  commit (same message as a landing accept, `Work:` and `Closes`), and
  nothing in the worked repository — no merge, switch or branch delete.
  At least one `--sha` must name this repository; each that does must
  be a hex hash of 7 or more characters that the resolved commit's hash
  begins with, and a commit `main` contains. Others are recorded as
  typed. It does not refuse an unclean tree, a detached `HEAD` or the
  landing's home-branch refusals. A missing `Closes <ID>` on the named
  commits — and, for a merge, on the commits it brought in — warns and
  proceeds.
- **The landing path is unchanged** but for two detail lines naming
  `--sha`: under "the tip commit is already reachable from main", and
  under "the branch is behind main" for work a squash or cherry-pick
  put on `main`.

Where to look first: `roady/bin/roady_lib/task/merged.py` (new), the
dispatch in `_run_accept`, `transition.start_refusals`, and the
one-line change in `transition.perform`.

## Changes

```yaml
roady/bin/roady_lib/task/transition.py:
  IN_PROGRESS_STATUS, BLOCKED_STATUS, BACKLOG_STATUS, STARTS_FROM;
  start_refusals(task), by status and tier; perform moves when
  change.moves; module docstring
roady/bin/roady_lib/task/merged.py (new):
  split_entry (last @ not opening @{), read (the one git reader),
  NamedCommit.named_by_hash, refusals, plan (footer over brought_in),
  perform; the docstring says it never merges, switches, deletes or
  reads a landing, and why this repository's commit is named by hash
roady/bin/roady_lib/task/cli.py:
  _add_start_command, _run_start; the merged dispatch in _run_accept,
  _run_accept_merged, report_merged (new; calls report_status_change and
  report_commit unchanged); accept's description and --sha help; module
  docstring and add_group's description
roady/bin/roady_lib/task/accept.py:
  the --sha detail on the already-reachable refusal and on the
  behind-main refusal; recorded_message (store_message delegates to it,
  same text); closed_by_a_commit public
roady/bin/roady_lib/repository.py:
  commit_named(root, revision) -> Commit | None, through _git_status and
  _git_output; commits_brought_in(root, commit) -> the commit and, for
  a merge, what it merged
roady/bin/tests/test_start.py (new): 19 tests
roady/bin/tests/test_accept_merged.py (new): 30 tests
roady/bin/tests/test_roadmap_option.py: ("task", "start") row
roady/skills/task-execute.md:
  2.2 -> 2.3; Input expects; contract's during line; § 1 names
  `roady task start` and drops the "working note" paragraph; § 6's
  failure paragraph no longer says to set in-progress by hand
roady/doc/reference/task.md:
  intro, command table, the transition commands (start, its refusal by
  status and tier, the move-when-out-of-tier rule and ready as its
  repair), run from inside the store, task accept ("Work main already
  holds" — the split, named by hash, the merge's footer, the behind
  refusal's pointer; the recovery table; what it refuses), Structure
  (transition.py, landing.py, merged.py)
roady/doc/toolbox.md: a section for task start (refuses backlog/ and
  archive/); accept's paragraph (by hash) and one example line
roady/WORKFLOW.md: a row for task start; accept's row
roady/CLAUDE.md: "Writing to a store" names ready, start and review
```

## Tests

```text
roady suite (uv, 3.11):  Ran 648 tests  OK   (baseline 599; round 0 636)
cairn suite (uv, 3.11):  Ran 645 tests  OK   (baseline 645)
bin/cairn adr check:     no findings, exit 0
pre-commit hook on 18274ff: passed
```

Done gate, against BASE = b8db7a2:

```text
roady task start --help >/dev/null; echo $?          0      (baseline 2)
grep 'status: in-progress` in `00-meta.yml`' ...     nothing (baseline 108)
grep 'working note' ...                              nothing (baseline 110)
grep -c 'roady task start' task-execute.md           3      (baseline 0)
grep -lF 'task start' toolbox reference WORKFLOW CLAUDE   all four
git diff --name-only BASE -- ':!roady'               nothing
git diff --name-only BASE -- landing.py cli.py configuration.py   nothing
git diff BASE -- test_task.py | grep -c '^-[^-]'     0 (file untouched)
```

Every test drives `main([...])` against temporary repositories — a
worked repository with its store beside it — or a pure function over
data. Nine mutations were run against the whole suite in round 0;
eight were caught, one survived and the code it guarded was removed.
Twelve more in rework round 1, all caught (see `40-log.md`).

## Steps the lead's brief took over

- the status changes: no `in-progress` set by hand, no `roady task
  start` on F080, no `roady task review`
- the store commit: `40-log.md` and `50-result.md` are left for the lead
  to commit
- the worked repository's commits: made here, on the task branch — the
  first with `Closes F080`, the rework's without a footer (the skill
  otherwise proposes them)
- the store's rule files: listed below, not edited

## Store rule sentences, for the lead

What this branch makes **false** or leaves **incomplete**:

```yaml
instructions.md:
  "Review Rules", "If changes are required: * move task back to
    `in-progress`":
    incomplete — the move is now `roady task start <ID>`.
  "Review Rules", "`roady task accept <ID>` performs that transition —
    status, archive and the amend onto the branch's tip commit — then
    prints the merge for the maintainer to run.":
    false (already, before F080: accept lands the branch and commits the
    store); and now incomplete — work main already holds is recorded
    with --sha naming this repository's commit by its hash, and nothing
    is merged.
  "Status Transitions", "backlog → in-progress (a small task executed
    without a separate prepare pass)":
    no command makes this move: `task start` refuses a backlog task —
    by its status, or by a directory still in backlog/ whatever its
    status says — and names `roady task ready`. A hand edit of the
    status does not get past it either. Either the arrow goes, or it
    is noted as backlog → ready → in-progress.
  "## blocked", "The task SHOULD return to `in-progress` once the
    blocker has been resolved.":
    true; can name `roady task start <ID>`.
00-RULES.md:
  "## Status lives in `00-meta.yml`, and a tool writes it":
    names only `task accept`; `roady task start` is the tool for the
    move into in-progress. It refuses by tier as well as status — a
    directory in backlog/ or archive/ is never started — so it never
    moves a directory: every status it takes lives in the working set.
  same section, "`roady task accept <ID>` performs the whole transition
    — status to `done`, move to the archive, amend onto the task's tip
    commit — and refuses unless: … the tip commit is not reachable from
    main …":
    the precondition gains its exception — `--sha` naming this
    repository's commit by its hash (7+ hex characters the commit's
    hash begins with; never a branch, tag or HEAD~n), which main
    contains, records the work and nothing is merged, switched or
    deleted; that path refuses only a status other than review and
    --sha entries it cannot verify, not an unclean tree. ("amend onto
    the task's tip commit" was already false.)
  same section, last paragraph ("Amending is what keeps … The merge
    that follows is printed … and never run."): already false.
  "Tiers", "A task moves twice in its life … Both rides on a commit
    that touches the task anyway.":
    still true for a task worked through the tools. `ready` and
    `review` also move a directory found out of its tier (the repair
    of a hand edit: `roady task ready <ID>` for one left in backlog/);
    `start` never moves one, and refuses a task in backlog/ or
    archive/ instead.
  "Tiers", "`organize` … is the only roadmap command with no
    precondition on the working tree":
    already false (ready, review, and now start, read no working tree).
  "What the roadmap tooling may not do", "stage what it wrote …
    nothing else here touches the index" and "commit or push on the
    maintainer's behalf. `task accept` amends …":
    already false (every transition stages and commits the task's
    directory in the store); start is one more such command, and
    commits only the task's directory where it already stands.
schema.yml, task-meta.schema.json: no change; no status added.
```

## Documentation

Updated: the five pages above and the skill. Left alone: T026's
`## Tests` sections and toolbox sentence, T025's `roadmap search` row,
`task-execute`'s "Under a lead" and its § 6 description of `accept`,
everything under cairn's `bin/`, `skills/`, `doc/` and the top-level
`CLAUDE.md`. The toolbox's question index at the top lists neither the
"prepared" nor the "worked" section today; the new "being worked"
section was not added to it either.

## Follow-up

- F077: `start` reports through `report_status_change`/`report_commit`
  unchanged, so it inherits whatever "what it committed and left" F077
  adds; `report_merged` is the one new report function to fold in.
- `report_refusals`' docstring still says "why the task cannot be
  accepted"; it now also answers for `place` and `start`. Not edited:
  report_* functions are F077's.
- A store inside the worked repository: the merged path's commit lands
  on whatever branch is checked out there (said in the reference; not
  solved).
