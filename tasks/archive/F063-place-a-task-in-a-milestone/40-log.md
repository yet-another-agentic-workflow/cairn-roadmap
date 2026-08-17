# Log — F063

## The plan claimed a warning that does not exist

The plan said `load_roadmap` reports a task naming an unknown milestone
through its own warnings, so `disagreements` need not. It does not:
`_check_task` looks at the status, the directory name and the
description, and neither loader ever compares a task's `milestone:`
against the milestones it read. Nothing anywhere reported it.

Adding the warning to the loader was not an option — the Boundaries put
`bin/cairn_lib/roadmap/**` out of reach, and correctly, since it reads.
So the check took the case: `names v9; no milestone has that id`. It is
the extreme of the direction the check already covers, it costs one
branch, and it keeps the writer and the checker agreeing — `place` also
refuses a milestone the roadmap does not have.

The plan is corrected where it said otherwise.

## A refusal that made the command unable to fix what the check found

The first `insert` refused an id the list already held, as the plan
asked. That is right for the pure function and wrong for the command
built on it: the state where a milestone lists a task whose own file has
moved on is exactly what the new check reports, and `place` would have
refused to repair it. The list a task is joining is now always removed
from first, so the position asked for wins, and a reorder stopped being
a case of its own — it is one file, edited twice.

## Composing the texts before writing any of them

The plan's write order — old list, new list, field — is kept, but every
text is now computed before the first write. Otherwise an anchor the
target list does not carry raises *after* the id has already been taken
out of the old list, which is a half-finished move rather than a
refusal, and the group's stated property is that a refusal leaves the
repository as it found it. The plan's reasoning about partial states
still holds for the case it was written for: a write that fails on I/O.

## Where two things live, against the plan's file list

`Position` is in `milestone_list.py`, which the plan's checklist said
and its file list contradicted. `insert` takes one, and a pure module
cannot import the writer that would otherwise own it.

`Refusal` moved out of `accept.py` into `refusal.py`, which the plan did
not name. `errors.py` carries the reasoning already: a type two modules
use, and neither of them its owner, gets a module of its own.

## Why argparse does not carry the missing-position refusal

A required mutually exclusive group would have refused a missing
position for free, with argparse's own message and exit code 2. It is
unusable here because `--milestone none` has to work *without* a
position flag. The group stays, not required, for the refusal argparse
does carry — two positions at once — and the missing one is written by
hand, which also lets it say why the question is not skippable.

## T006 and T007

Cleared through `bin/cairn task place <ID> --milestone none`, the first
real exercise of the command. Both printed `v1 did not list <ID>`, which
is the note the plan's risk list asked for: the field changed, the list
had nothing to remove, and silence there would have read as a command
that did nothing.
