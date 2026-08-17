# Log

## `read_holders` needs the ids, so it takes them

The plan's diagram writes `read_holders(roadmap.root)`, but `Holders.by_task`
is keyed by task id and the roadmap is the authority on what an id is, so the
function cannot build the mapping from a root alone. It takes
`read_holders(root, task_ids)`. The alternative — handing it the whole
`Roadmap` — was rejected: `holders.py` then knows the model for no gain, and
the pure `holders_by_task(task_ids, checkouts)` beneath it stays id-based
either way.

## A fourth test counted fields by position

The plan named three assertions in `test_listing.py` that shift by one.
`test_ordering.py:test_the_marker_judges_the_plan_and_not_the_view` reads
`--details` output by index too, and was the only failure the plan did not
predict. Any test asserting `split()[n]` on `status` output is a caller of
the field order; there is no other list of them than the suite itself.

## The degradation read is only reachable through a test

`bin/cairn roadmap status --roadmap /tmp` never reaches the holder column:
the loader refuses `/tmp` first, exits 1, and nothing is printed. Checked by
hand against a copy of one task and one milestone outside a repository, which
prints the board with `-` in every holder cell, the unavailable warning on
stderr, and exit 0 — the behaviour `test_listing.py` asserts.
