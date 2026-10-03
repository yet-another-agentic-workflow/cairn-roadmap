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

## Rework round 1

Under the lead again; one commit on the branch, `18274ff`, on top of
`85359fc`. The lead decided the first finding (veto #10 narrowed for
`start`); the rest are the review's.

### Reproduced first (85359fc, scratch repositories)

```text
backlog hand-set in-progress, unread plan beside it; start  exit 0, plan committed
ready task left in backlog/; start                          exit 0, moved out
done hand-set in-progress in archive/; start                exit 0, out of archive
--sha work@HEAD / @main / @v1 / @HEAD~1 / @side~1           exit 0, recorded as typed
--sha work@<annotated tag's own hash>                        exit 0
--sha work@<6 hex>                                           exit 0
--sha work@HEAD@{1}                                          "no --sha names a commit of work"
--sha work@<merge commit>, footer on the merged commit       footer warning
squashed, accepted from the task branch                      behind-main refusal, no --sha hint
```

### What changed

- `start_refusals` reads `tier_of(task)` beside the status: a directory
  in `backlog/` or status `backlog` gets the backlog refusal naming
  `roady task ready <ID>`; one in `archive/`, or a status not in
  `STARTS_FROM`, the finished refusal. Every status `start` takes maps
  to the working set, so `start` now never moves a directory at all.
  `perform` is unchanged: `ready` and `review` still move an
  out-of-tier directory (veto #10), and `ready` is the D018 repair.
- `STARTS_FROM` names `BLOCKED_STATUS`, a new constant beside the
  others in `transition.py`.
- `merged.NamedCommit` carries the `revision` and `brought_in`;
  `named_by_hash` is the rule: a hex revision of at least
  `ABBREVIATED_HASH` (7) characters that the resolved commit's hash
  begins with, case-insensitive. Judged in `refusals`, so pure.
- `repository.commits_brought_in(root, commit)`: `git log <commit>
  ^<first parent>`, or the commit alone for a root. `plan` runs the
  footer check over every entry's `brought_in`.
- `split_entry` splits at the last `@` not followed by `{`.
- accept.py: a second detail line on the behind-main refusal.

### Decisions taken inside the brief

- **Split rule.** The brief says "the first `@` followed by something
  that is not `{`"; that splits `my@repo@<hash>` as `my` +
  `repo@<hash>`, which breaks the repository names with `@` the brief
  also says to keep. Took the **last** `@` not followed by `{`: the
  same answer for `work@HEAD@{1}` (`work` + `HEAD@{1}`, refused for its
  revision) and `my@repo@<hash>` still reads.
- `read` still asks git about every revision of this repository, hash
  or not; the hash rule is judged afterwards over data. Skipping git
  for a non-hex revision would be a guard no test could tell from its
  absence (the dead end of round 0).
- A second reader in `repository.py` (`commits_brought_in`), where the
  plan said at most one: the merge's range needs the first parent,
  which `commit_named` does not read.
- The "no --sha names this repository" detail now says `<hash>`, not
  `<commit>`. The landing path's two detail lines keep `<commit>`: the
  landing path does not verify `--sha`.

### Tests

Flipped: `test_a_ready_task_left_in_the_backlog_is_refused_and_not_moved`,
`test_a_hand_set_status_left_in_the_backlog_is_sent_to_ready` (with an
untracked plan that has to stay untracked),
`test_after_ready_then_start_the_hook_check_has_nothing_to_say` (`ready`
then `start`, per status left in the backlog). New: the backlog and
archive tiers over every status `start` takes (pure, subtests), a done
task hand-set back in the archive (command), the `@{` split, moving
revisions (pure and command), a hex name the commit does not begin, a
hash in upper case, a tree's hash, a merge commit's brought-in footer,
a branch with work ahead landing with `--sha` beside it (veto #4), the
behind-main detail, and the merged path's `committed <hash>` line.

### Mutations (each against the whole roady suite)

| # | Mutation | Caught by |
| - | -------- | --------- |
| M1a | start ignores the backlog tier | 6: pure backlog-tier subtests (4), ready left in backlog, hand-set in backlog |
| M1b | start ignores the archive tier | 5: pure archive-tier subtests (4), done hand-set back in archive |
| M2a | no hex-shape check | the 6-hex subtest (the prefix check catches the names) |
| M2b | no prefix check | a hex name the commit does not begin |
| M2c | prefix compared case-sensitively | a hash in upper case |
| M3a | footer read from the named commit only | the merge commit's brought-in footer |
| M3b | `commits_brought_in` returns the commit alone | the same |
| M4 | behind-main detail removed | its pure test |
| M5 | `report_commit` removed from `_run_accept_merged` | the records-the-named-commit test |
| M6 | `^{commit}` peel removed | the tree test; the `-n` subtest |
| M7 | split ignores `@{` | the `@{` split test; the `HEAD@{0}` command subtest |
| M8 | `--sha` always takes the merged path | veto #4's test; `test_naming_the_commits_replaces_the_default_entirely` |

All twelve caught.

### Gate

```text
roady suite (uv, 3.11):   Ran 648 tests  OK   (round 0: 636)
cairn suite (uv, 3.11):   Ran 645 tests  OK
bin/cairn adr check:      no findings
pre-commit hook:          passed (both suites, adr check)
git diff --name-only b8db7a2 -- ':!roady'                      nothing
git diff --name-only b8db7a2 -- landing.py cli.py configuration.py test_task.py
                                                               nothing
roady task start --help                                        exit 0
```

Lead, before the accept: `8315608` on `18274ff` says `<hash>` where a
refusal points at `--sha`, and pins a backlog status in the working set
to the refusal naming `task ready` (the re-check's two notes; mutation
killed). Tip: `8315608`.
