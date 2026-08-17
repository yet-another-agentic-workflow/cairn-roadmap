# Result

## Commit

```text
feat(meta): say who is holding a task on the board

`roadmap status` showed a task as ready while an agent had been building
it for an hour: three worktrees share one `.git`, and the board only
learned about the work once it was merged. The maintainer dispatches by
reading that board, so the one thing it could not show was the one thing
needed to dispatch safely.

The branches already carry the answer. `<type>/<TaskID>-<slug>` names the
task, and git knows which worktree has each branch checked out, so a
holder column is derived from one `for-each-ref` with nothing recorded
and no claim to go stale. Locking was rejected for the same reason.

Closes F062
```

## Summary

`bin/cairn roadmap status` gains a holder column between the status and
the title, in the default listing and under `--details` alike. A cell is
`<worktree directory>:<branch>`, the branch alone when no worktree holds
it, and `-` when no branch names the task — so every line keeps the same
field count and `awk` still works.

The reviewer's question is where git is read: `listing.py` stays pure and
is handed a mapping, `roadmap/holders.py` makes the one call, and
`repository.py` owns the git command as it owns every other one.

## Changes

| File | What it now does |
| --- | --- |
| `bin/cairn_lib/repository.py` | `Checkout(branch, worktree)` and `branch_checkouts(root)`: one `for-each-ref` over `refs/heads`, branch and holding worktree per line, `None` when no worktree holds it |
| `bin/cairn_lib/roadmap/holders.py` | new. `read_holders(root, task_ids)` is the only git reader and turns a `CairnError` into a warning; `holders_by_task` is pure — the bounded case-insensitive id match, the cell, branch-name order |
| `bin/cairn_lib/roadmap/listing.py` | renders the holder column from the mapping it is handed, reusing `VALUE_SEPARATOR` and `EMPTY_CELL`; imports nothing new beyond `Mapping` |
| `bin/cairn_lib/roadmap/cli.py` | `_run_status` reads the holders against `roadmap.root`, passes them to the listing and their warnings to `_report_warnings`; the `status` help line spells the new field |
| `bin/tests/test_holders.py` | new. The matching rule and the cell, with hand-built `Checkout` values and no repository |
| `bin/tests/test_listing.py` | the column's rules end to end, and the assertions that count fields by position |
| `bin/tests/test_ordering.py` | one `--details` assertion that counts fields by position |
| `bin/doc/roadmap.md` | the `status` section: the examples, five fields, an `awk` recipe, a subsection on the column and its unavailable case, `holders.py` in the structure tree |
| `bin/README.md` | `repository.py` now also reads which branch is checked out where |
| `doc/roadmap/00-RULES.md` | records the branch convention the column derives from |
| `doc/roadmap/ROADMAP.md` | its one-line description of `status` named four fields |

## Tests

```text
python3 -m unittest discover -s bin/tests      181 tests, OK
bin/cairn roadmap status | wc -l               129, unchanged
bin/cairn roadmap status | grep ' F062 '       keepclone-agent3:feat/F062-…
bin/cairn roadmap status | awk '{print $3}'    55 backlog, 67 done, 4 ready,
  | sort | uniq -c                             2 deprecated, 1 in-progress
bin/cairn roadmap status -d | head -3          holder before the details
grep -c worktreepath bin/cairn_lib/repository.py   1
grep -n import bin/cairn_lib/roadmap/listing.py    no repository
bin/cairn task check                           no findings, 0
```

Checked by hand, because no command reaches it: a roadmap directory
outside a git repository prints the board with `-` in every holder cell,
the unavailable warning on stderr, and exit 0. `--roadmap /tmp` does not
show this — the loader refuses `/tmp` before the column is built.

19 new tests: 11 in `test_holders.py` for the matching rule and the cell,
8 in `test_listing.py` for the column, its position and the degraded
case.

## Documentation

Updated: `bin/doc/roadmap.md`, `bin/README.md`, `doc/roadmap/00-RULES.md`,
`doc/roadmap/ROADMAP.md`.

Left alone deliberately: no ADR — no decision here outlives the tool, and
none of the recorded ones speaks to the roadmap directory. No architecture
doc: the holder is a fact about `bin/`, and `bin/doc/roadmap.md` is where
`bin/` is described.

## Follow-up

* `worktree_holding` in `repository.py` answers the same question for one
  branch by parsing the worktree porcelain. It could now sit on
  `branch_checkouts` and drop its own parser; the plan ruled that out of
  scope, and `accept.py` is its only caller.
* Nothing tells the maintainer that a `done` task still has a branch on
  disk; the column shows it, but only to a reader who looks.

## Friction

* The plan listed the tests that count fields by position and missed one
  in another file. Adding a column to `status` breaks any test asserting
  `split()[n]` on its output, and the suite is the only index of those.
* The plan's own done gate contains a command that cannot demonstrate what
  it is there for (`--roadmap /tmp`), and says so three paragraphs later.
  The check that works needs a fixture the gate cannot express as a line
  of shell.
