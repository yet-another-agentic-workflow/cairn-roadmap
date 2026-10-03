# Log — F080

## Under a lead

Executed under a lead's brief. The brief took over: every status change
(none made by hand, no `roady task review`, no `roady task start` on
F080 itself), the store commit (the lead's), and the worked repository's
commit (made here, on the task branch, as one commit). The store's rule
files are the lead's to edit; `50-result.md` lists the sentences.

## Re-check against main (b8db7a2)

The plan was written before T025 landed. Re-checked every reference it
names:

- Line numbers in `transition.py` (plan 80, perform 107, message 142),
  `task/cli.py` (`_run_ready` 427, `_run_review` 432, `_run_transition`
  437, `_run_accept` 501), `accept.py` (`branch_state` 111, `refusals`
  133, `store_message` 254) and `repository.py` (`is_ancestor` 474): all
  still true. T025 touched none of `roady_lib/task/`.
- `test_roadmap_option.py`'s `MINIMAL_ARGUMENTS` already had the
  `('roadmap', 'search')` row T025 added; `('task', 'start')` added
  beside `ready`/`review`.
- `roady/doc/toolbox.md`: the `roadmap search` row (T025) and the
  "needs uv … Python 3.11" sentence (T026) left alone.
- `roady/CLAUDE.md`: `## Tests` (T026) left alone. "Writing to a store"
  no longer says the writers take no `--roadmap` (F079/T026 changed it),
  so the plan's edit there is only the list of writers.
- `roady/doc/reference/task.md` `## Tests` (T026) left alone.

## Baseline (before the first edit)

```text
roady suite (uv, 3.11):          Ran 599 tests  OK
cairn suite (uv, 3.11):          Ran 645 tests  OK
bin/cairn adr check:             no findings, exit 0
roady task start --help:         exit 2 (invalid choice: 'start')
grep 'status: in-progress` in `00-meta.yml`' task-execute.md: line 108
grep 'working note' task-execute.md:                           line 110
grep -c 'roady task start' task-execute.md:                    0
grep -lF 'task start' toolbox/reference/WORKFLOW/CLAUDE.md:    none
git diff BASE -- ':!roady', landing/cli/configuration:         nothing
```

Every baseline line matched the plan's stated baseline.

## Decisions taken inside the plan

- `store_message` keeps its signature; the text moved into
  `accept.recorded_message(task_id, title, work)`, which both accept
  paths call. Changing `store_message`'s parameters would have meant
  touching its callers for no reader's benefit.
- `accept._closed_by_a_commit` became public `closed_by_a_commit`, so
  the merged path runs the same footer check over the commits `--sha`
  named rather than a second spelling of it.
- The merged path plans its transition with `transition.plan(roadmap,
  task, "done")` rather than building an `accept.Acceptance`, whose
  fields (tip, commit count, branch, behind, main worktree) describe a
  landing and are meaningless here.
- The merged path's report is one new function, `report_merged`, which
  calls `report_status_change` and `report_commit` unchanged (#8).
- `repository.commit_named` peels to `^{commit}` and answers None on
  `rev-parse --verify --quiet` exit 1.

## Dead end

`commit_named` first refused a revision starting with `-` before asking
git. The mutation that removed the guard survived: `rev-parse --verify
--quiet` already refuses `-n` and `--all` with exit 1. Removed as dead
code; `keepclone@-n` and `keepclone@--all` stay in the refusal test as
the claim that an option-shaped revision is refused, not an error.

## Mutations (each run against the whole roady suite)

| # | Mutation | Caught by |
| - | -------- | --------- |
| 1 | `perform` organizes only on a status change (the old guard) | 3 failures: hand-set in-progress left in backlog; hook check after start (in-progress case); `ready` on a ready task in backlog |
| 2 | `_run_start` ignores `start_refusals` | 4 failures: backlog refused; each final status refused (3 subtests) |
| 3 | `_run_accept` never takes the merged path | 9 failures in `AcceptMergedWorkTest` |
| 4 | merged path drops the "main holds it" check | 3 failures: command test, pure refusal test, all-at-once test |
| 5 | `is_ancestor` asked of the typed revision even when it does not resolve | 2 subtests fail with exit 1 (`deadbee`, `-n`) |
| 6 | footer warning removed from `report_merged` | `test_named_commits_without_the_footer_warn_and_proceed` |
| 7 | "no entry names this repository" refusal removed | command subtest `cairn@50b4c5c`; pure refusal test |
| 8 | the `--sha` detail on the already-reachable refusal removed | `test_without_sha_it_is_refused_and_the_refusal_names_sha` |
| 9 | the `-` guard in `commit_named` removed | survived; guard removed (above) |

## Small fixes beside the plan

- `roady/doc/reference/task.md` § Structure listed neither
  `transition.py` nor `landing.py`; both added with `merged.py`.
- `roady/CLAUDE.md` "Writing to a store" omitted `task ready` and `task
  review` from the writers; added with `task start`.
