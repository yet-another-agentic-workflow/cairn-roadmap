# Plan

# Analysis

## What the board says today

```text
v0  F061  backlog     Allocate task ids across every branch and worktree
v0  F062  backlog     Show which worktree holds which task
v1  T020  in-progress Give the trash what its card renders
```

Four fields, 129 lines, nothing on stdout that is not a task. The third
line is the defect: `in-progress` says somebody started, and the board
cannot say who, or on which branch, until the merge lands in `main`.

## Where the line is built

```text
roadmap/cli.py:80        _run_status — loads, orders, prints, warns
roadmap/listing.py:45    status_lines(roadmap, tasks, details)
roadmap/listing.py:69    _row — the cells, title last
roadmap/listing.py:80    _components / _dependencies — VALUE_SEPARATOR
                         joined, EMPTY_CELL when the task says nothing
roadmap/listing.py:120   _column_widths / _render — pad every column but
                         the title
roadmap/cli.py:99        _report_warnings — stderr, and --quiet
```

`listing.py` is pure: it renders the sequence it is handed and reads
nothing outside the `Roadmap`. Keeping it that way is what decides the
shape below — the git read happens in `cli.py`, and `listing.py` is
handed a mapping.

## What git answers, and with which command

Verified in this repository on 2026-08-17, git 2.34.1:

```text
$ git for-each-ref --format='%(refname:short)|%(worktreepath)' refs/heads
doc/F062-show-who-holds-a-task|{keepclone}/agent2
keepclone-agent1|{keepclone}/agent1
keepclone-agent2|
keepclone-agent3|{keepclone}/agent3
main|{keepclone}/keepclone
```

One call answers the whole question. `%(worktreepath)` is the path of the
worktree that has this branch checked out, and empty when none has —
which is exactly the two cases the criteria distinguish. `git worktree
list --porcelain` plus `git branch` would need the same answer assembled
from two calls keyed on `refs/heads/<name>`, as `worktree_holding` does
today for the one-branch question; nothing here needs that.

The description named those two commands. The input is the same data and
the guarantee is unchanged — derived from refs, nothing written — so the
criterion now names the branch list and the worktree each branch sits in,
and the implementation reads them in one call.

Failure is uniform and already handled: outside a working tree git exits
128 with `fatal: not a git repository`, and a git too old for
`%(worktreepath)` exits 128 with `fatal: unknown field name`. Both reach
`_git_output`, which raises `CairnError`. One `except` covers "no
repository", "no git" and "git too old".

## What the tool already has

```text
repository.py:184   worktree_holding(root, branch) — the inverse
                    question, for one branch, by parsing the porcelain
repository.py:262   _git_output — one git command that has to succeed,
                    CairnError on a missing binary or a failing call
roadmap/model.py    Task.id, and the id vocabulary ^[FTBDU][0-9]{3}$
listing.py:37       VALUE_SEPARATOR "," — no spaces inside a cell
listing.py:31       EMPTY_CELL "-" — a column the task says nothing about
cli.py:99           _report_warnings — every warning on stderr, --quiet
```

The holder cell is the same shape as the components cell: several values,
comma-joined, `-` when there are none. It reuses both constants rather
than inventing a third convention.

# Implementation Strategy

## One git read, then pure functions

```text
cli._run_status
  ├─ load_roadmap                       (unchanged)
  ├─ read_holders(roadmap.root)         the only git call      -> Holders
  ├─ order_tasks                        (unchanged)
  ├─ status_lines(..., holders.by_task) pure, one new argument
  └─ _report_warnings(..., holders.warnings)
```

```python
@dataclass(frozen=True)
class Checkout:          # repository.py
    branch: str
    worktree: Path | None

@dataclass(frozen=True)
class Holders:           # roadmap/holders.py
    by_task: Mapping[str, tuple[str, ...]]
    warnings: tuple[str, ...] = ()
```

`read_holders` is the only function that touches git; `holders_by_task`
is a pure function of a task id sequence and a `Checkout` sequence, so
every matching rule is tested without a repository — the split
`accept.py` established.

`Holders.by_task` maps a task id to the holder strings, and an id nobody
holds is simply absent. Rendering the absence stays in `listing.py`,
beside the two columns that already render one.

## The matching rule

A branch holds a task when the task's id appears in the branch name
bounded by non-alphanumeric characters, case-insensitively:

```python
re.compile(rf"(?<![0-9A-Za-z]){task_id}(?![0-9A-Za-z])", re.IGNORECASE)
```

```text
doc/F062-show-who-holds-a-task   holds F062
feat/f062-something              holds F062        ids are case-folded,
                                                   as Roadmap.task is
fix/F013-and-F052                holds both
feat/F0620-elsewhere             holds nothing     the guard's purpose
keepclone-agent2                 holds nothing
main                             holds nothing
```

The scan runs over the roadmap's own ids rather than looking for
id-shaped tokens in a branch name: the roadmap is the authority on what
an id is, and a branch naming no known task is not this column's problem.

Every local branch counts, whatever the task's status. A `done` task with
a branch still on disk is a branch that was never deleted, and that is
worth seeing on the line rather than hiding behind the status.

## The cell

```text
keepclone-agent2:doc/F062-show-who-holds-a-task    a worktree holds it
doc/F013-conflict-copies                           no worktree does
agent1:feat/F013-x,feat/F013-x-2                   two branches, sorted
                                                   by branch name
-                                                  nobody
```

The worktree is its directory's basename, verbatim. No prefix stripping:
the shared `keepclone-` prefix is a fact about one machine's layout, and
a rule that reads well here would read as a bug in a clone laid out
differently.

No truncation, so a cell greps against a real branch name; no space, so
`awk` still counts fields. The column is padded to the widest holder,
which is what the always-on decision paid for.

## Where the column sits

Between the status and the title, in the default listing and under
`--details` alike — so the columns are milestone, id, status, holder,
then the two detail columns, then the title. The title stays last.

`--details` adds columns; this one is not one of them. The reason is the
dispatch question: "who is on this?" is asked of the default board, and a
flag the maintainer has to remember before dispatching is the failure the
task exists to fix.

## Shapes rejected on the way

| Rejected | Because |
| --- | --- |
| `git worktree list --porcelain` plus `git branch` | two calls and a join for what `for-each-ref` answers once |
| a `--holders` flag | the question is asked of the default board; a remembered flag is the defect |
| hiding the column when nothing is held | the field count would depend on the day, and a script could not rely on it |
| stripping the shared `keepclone-` prefix | reads well on one machine, wrong in any other clone |
| eliding the branch to `feat/F062-…` | a cell nobody can grep, and the ellipsis is a field-count hazard |
| dropping the column outside a repository | the field count would depend on the environment |
| showing holders only for unfinished tasks | a branch left behind after a merge is exactly what the maintainer wants to notice |
| scanning branch names for `[FTBDU][0-9]{3}` tokens | invents a second id vocabulary beside the roadmap's |
| remote branches | `origin/main` trails local `main` badly here; the refs would report merged work |
| a holder column in `gen/tasks.csv` | the CSV is committed, and this is per-checkout data — it would differ per worktree and churn the file |
| a holder field in `roadmap next --json` | `next` recommends; what to do about a held task is the maintainer's read of `status` |
| caching the git read | one subprocess per invocation, on a command that already loads 129 files |

# Files to Modify

## The tool

| File | Why |
| --- | --- |
| `bin/cairn_lib/repository.py` | `Checkout` and `branch_checkouts(root)`; the module docstring gains the new reader |
| `bin/cairn_lib/roadmap/holders.py` | new: `Holders`, `read_holders`, the matching rule and the cell |
| `bin/cairn_lib/roadmap/listing.py` | the holder column, its constants, the module docstring's field list |
| `bin/cairn_lib/roadmap/cli.py` | `_run_status` reads the holders and passes the warnings on; the command's help line |
| `bin/tests/test_listing.py` | the column's rules, and the existing assertions that count fields |
| `bin/tests/test_holders.py` | new: the matching rule and the cell, without git |

## The documents

| File | Why |
| --- | --- |
| `bin/doc/roadmap.md` | the `status` section: the example, "four fields" -> five, the `awk` examples, a subsection on the column and its unavailable case, the structure tree |
| `bin/README.md` | `repository.py`'s line names what git is asked; it does not yet include which branch is checked out where |
| `doc/roadmap/00-RULES.md` | record the branch convention the column derives from |

`00-RULES.md` gains one short section beside "Ids are allocated across
every branch and worktree": a task's branch carries its id,
`<type>/<TaskID>-<slug>`, because that is what makes the holder column
derivable. This records the convention already in use — `F060`'s plan
notes that `keepclone-agent1` and `feat/F059-…` were both used to land
work — rather than imposing a new one, and it is the intended change to
that file. No ADR governs the roadmap directory; `00-RULES.md` and
`schema.yml` do, and neither says anything this contradicts.

# Task Checklist

1. `repository.py`: `Checkout(branch, worktree)` and
   `branch_checkouts(root) -> tuple[Checkout, ...]`, one
   `git for-each-ref --format='%(refname:short)%09%(worktreepath)'
   refs/heads` call, splitting on the tab and turning an empty path into
   `None`. Extend the module docstring's list of what git is asked.
2. `roadmap/holders.py`: `Holders`, `read_holders(root)` catching
   `CairnError` into a warning, and the pure `holders_by_task(task_ids,
   checkouts)` with the bounded case-insensitive match and the
   `<worktree>:<branch>` cell, sorted by branch name.
3. `listing.py`: the holder column after the status, in both forms;
   `_holders(task, holders)` beside `_components`, reusing
   `VALUE_SEPARATOR` and `EMPTY_CELL`; the module docstring's field list.
4. `cli.py`: `_run_status` calls `read_holders(roadmap.root)`, passes
   `holders.by_task` into `status_lines` and `holders.warnings` into
   `_report_warnings`; update the `status` help line, which spells the
   fields.
5. `bin/tests/test_holders.py`: the rule, with hand-built `Checkout`
   values and no repository — a branch with a worktree, one without, two
   branches on one task in branch order, `F0620` not matching `F062`, a
   lower-case branch matching, a branch naming two tasks, a `done` task
   still shown, and an empty result for an id nobody names.
6. `bin/tests/test_listing.py`: the column is present with `-` when the
   roadmap sits outside a repository; the unavailable warning is on
   stderr and `--quiet` suppresses it; the holder cell renders when
   holders are supplied; the columns still align. Update
   `detail_fields`, `test_the_default_listing_carries_no_detail_columns`
   and the `⚠` index assertions, which count fields by position and
   shift by one.
7. `bin/doc/roadmap.md`, then `bin/README.md`, then `00-RULES.md`.
8. The done gate below. `bin/cairn roadmap status | grep F062` is the
   end-to-end read: while this task is being worked, the branch holding
   it is checked out in this worktree, so the line names both.
9. Propose one `feat(meta)` commit message, footer `Closes F062`.

# Boundaries

* **`listing.py` stays pure.** It reads the `Roadmap` and its arguments
  and nothing else. No git call, no import of `repository`, no default
  that reaches for the current directory.
* **Nothing is written.** No lock file, no claim, no field in
  `00-meta.yml`, no cache. `roadmap` is read-only, and this column is the
  reason to keep it that way.
* **`ordering.py` is not touched.** The holder is not a sort key and not
  a filter. `--sort` keeps the keys it has, and `grep` stays the filter.
* **`overview.py` and `gen/tasks.csv` are not touched.** Per-checkout
  data in a committed artefact would churn on every worktree.
* **`ranking.py` and `reporting.py` are not touched.** `next` does not
  learn about holders; a held task is still recommendable, and saying
  otherwise would make a derived nicety load-bearing.
* **`worktree_holding` keeps its callers and its shape.** `accept.py`
  asks a different question — where is `main` — and rewriting it to sit
  on `branch_checkouts` is a refactor this task did not ask for.
* **The `⚠` marker's meaning does not change.** It judges the plan
  order; a holder says nothing about ordering.
* **No `--roadmap`-relative surprise**: the git call is made against
  `roadmap.root`, so a roadmap outside a repository degrades rather than
  reporting some other repository's branches.
* **Do not rename the agent checkouts, and do not touch
  `.githooks/`.**
* **Nothing under `frontend/` or `backend/`, and no other task's
  files.**

# Definition of done

```sh
python3 -m unittest discover -s bin/tests            # all green
bin/cairn roadmap status | wc -l                     # 129, unchanged
bin/cairn roadmap status | grep ' F062 '             # names this
                                                     # checkout and branch
bin/cairn roadmap status | awk '{print $3}' \
  | sort | uniq -c                                   # statuses, unchanged
bin/cairn roadmap status -d | head -3                # holder before the
                                                     # detail columns
bin/cairn roadmap status --roadmap /tmp ; echo $?    # the warning, and 1
                                                     # only from the loader
grep -c "worktreepath" bin/cairn_lib/repository.py   # 1 — one git read
grep -n "import" bin/cairn_lib/roadmap/listing.py    # no repository
bin/cairn task check ; echo $?                       # "no findings", 0
```

The `--roadmap /tmp` line is the degradation read: `/tmp` is not a
roadmap, so the loader fails first. Run it against a directory holding a
copy of one task and a milestone to see the board print with `-` in every
holder cell and the unavailable warning on stderr — which is what the
new test in `test_listing.py` asserts, and the reason the check is a test
rather than a command here.

# Risks

| Risk | What would show it |
| --- | --- |
| The added column shifts the fields every existing test counts by position | it does, in three tests in `test_listing.py`; they are in the checklist, and `awk '{print $3}'` on the real board is in the done gate |
| The column widens the default line past a terminal | the width is the widest holder, and a holder exists only while work is in flight; the always-on decision was taken with the 45-character example in view |
| A git older than 2.19 does not know `%(worktreepath)` | `fatal: unknown field name`, exit 128, the same `CairnError` path as no repository — the board prints with `-` and a warning |
| The subprocess fails slowly on a network filesystem and `status` feels slow | it is one `for-each-ref` against local refs; if it ever matters, the fix is a flag, not a cache |
| A task id appears in a branch by accident | the bounded match is the guard, and it is a test; a branch deliberately naming a task it does not implement is a naming problem, not a tool problem |
| Two tasks' ids in one branch name both claim it | correct, and the tested behaviour: the branch names both, so both lines show it |
| The temporary roadmaps the existing tests use now emit a warning | expected; the `--quiet` test asserts silence and stays green because the warning goes through `_report_warnings` |
