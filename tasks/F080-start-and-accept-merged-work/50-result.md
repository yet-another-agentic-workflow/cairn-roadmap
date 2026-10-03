# Result — F080

## Commit

Committed on `feat/F080-start-and-accept-merged-work`, cut from `main`
at b8db7a2. One commit, the tip:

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
  `blocked` or `in-progress`, moves the directory into its tier, and
  commits that task's directory alone (`chore(roadmap): start <ID>`).
  `backlog` is refused, exit 2, naming `roady task ready <ID>`; so is
  every final status. Nothing is written on a refusal.
- **`transition.perform` moves whenever the directory is out of its
  tier**, not only on a status change (#10). A hand-set `in-progress`
  left in `backlog/` is moved and committed by `start`; `ready` and
  `review` share the repair. A status already in place is still not
  rewritten, and a task in its tier is still not moved.
- **`roady task accept <ID> --sha <repo>@<commit>`**, where `HEAD` has
  nothing ahead of `main`, records work `main` already holds: the store
  commit (same message as a landing accept, `Work:` and `Closes`), and
  nothing in the worked repository — no merge, switch or branch delete.
  At least one `--sha` must name this repository and each that does must
  resolve to a commit `main` contains; others are recorded as typed.
  It does not refuse an unclean tree, a detached `HEAD` or the landing's
  home-branch refusals. A missing `Closes <ID>` on the named commits
  warns and proceeds.
- **The landing path is unchanged** but for one detail line under "the
  tip commit is already reachable from main", naming `--sha`.

Where to look first: `roady/bin/roady_lib/task/merged.py` (new), the
dispatch in `_run_accept`, and the one-line change in
`transition.perform`.

## Changes

```yaml
roady/bin/roady_lib/task/transition.py:
  IN_PROGRESS_STATUS, BACKLOG_STATUS, STARTS_FROM; start_refusals(task);
  perform moves when change.moves; module docstring
roady/bin/roady_lib/task/merged.py (new):
  split_entry, read (the one git reader), refusals, plan, perform; the
  docstring says it never merges, switches, deletes or reads a landing
roady/bin/roady_lib/task/cli.py:
  _add_start_command, _run_start; the merged dispatch in _run_accept,
  _run_accept_merged, report_merged (new; calls report_status_change and
  report_commit unchanged); accept's description and --sha help; module
  docstring and add_group's description
roady/bin/roady_lib/task/accept.py:
  the --sha detail on the already-reachable refusal; recorded_message
  (store_message delegates to it, same text); closed_by_a_commit public
roady/bin/roady_lib/repository.py:
  commit_named(root, revision) -> Commit | None, through _git_status and
  _git_output
roady/bin/tests/test_start.py (new): 16 tests
roady/bin/tests/test_accept_merged.py (new): 21 tests
roady/bin/tests/test_roadmap_option.py: ("task", "start") row
roady/skills/task-execute.md:
  2.2 -> 2.3; Input expects; contract's during line; § 1 names
  `roady task start` and drops the "working note" paragraph; § 6's
  failure paragraph no longer says to set in-progress by hand
roady/doc/reference/task.md:
  intro, command table, the transition commands (start, its refusal,
  the move-when-out-of-tier rule), run from inside the store, task
  accept ("Work main already holds", the recovery table, what it
  refuses), Structure (transition.py, landing.py, merged.py)
roady/doc/toolbox.md: a section for task start; accept's paragraph and
  one example line
roady/WORKFLOW.md: a row for task start; accept's row
roady/CLAUDE.md: "Writing to a store" names ready, start and review
```

## Tests

```text
roady suite (uv, 3.11):  Ran 636 tests  OK   (baseline 599)
cairn suite (uv, 3.11):  Ran 645 tests  OK   (baseline 645)
bin/cairn adr check:     no findings, exit 0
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
data. Nine mutations were run against the whole suite; eight were
caught, one survived and the code it guarded was removed (see
`40-log.md`).

## Steps the lead's brief took over

- the status changes: no `in-progress` set by hand, no `roady task
  start` on F080, no `roady task review`
- the store commit: `40-log.md` and `50-result.md` are left for the lead
  to commit
- the worked repository's commit: made here, one commit on the task
  branch (the skill otherwise proposes it)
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
    with --sha, and nothing is merged.
  "Status Transitions", "backlog → in-progress (a small task executed
    without a separate prepare pass)":
    no command makes this move: `task start` refuses backlog and names
    `roady task ready`. Either the arrow goes, or it is noted as a hand
    edit outside the tools.
  "## blocked", "The task SHOULD return to `in-progress` once the
    blocker has been resolved.":
    true; can name `roady task start <ID>`.
00-RULES.md:
  "## Status lives in `00-meta.yml`, and a tool writes it":
    names only `task accept`; `roady task start` is the tool for the
    move into in-progress.
  same section, "`roady task accept <ID>` performs the whole transition
    — status to `done`, move to the archive, amend onto the task's tip
    commit — and refuses unless: … the tip commit is not reachable from
    main …":
    the precondition gains its exception — `--sha` naming this
    repository's commit, which main contains, records the work and
    nothing is merged, switched or deleted; that path refuses only a
    status other than review and --sha entries it cannot verify, not
    an unclean tree. ("amend onto the task's tip commit" was already
    false.)
  same section, last paragraph ("Amending is what keeps … The merge
    that follows is printed … and never run."): already false.
  "Tiers", "A task moves twice in its life … Both rides on a commit
    that touches the task anyway.":
    still true for a task worked through the tools; a transition now
    also moves a directory found out of its tier (the repair).
  "Tiers", "`organize` … is the only roadmap command with no
    precondition on the working tree":
    already false (ready, review, and now start, read no working tree).
  "What the roadmap tooling may not do", "stage what it wrote …
    nothing else here touches the index" and "commit or push on the
    maintainer's behalf. `task accept` amends …":
    already false (every transition stages and commits the task's
    directory in the store); start is one more such command.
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
