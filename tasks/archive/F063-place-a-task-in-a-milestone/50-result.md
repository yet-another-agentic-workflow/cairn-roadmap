# Result — F063

## Commit

```text
feat(meta): place a task in a milestone and in its order together

A task's milestone lived in 00-meta.yml and its position in the
milestone's tasks: list, and nothing wrote either. A hand edit
updated one of them, so the two files drifted apart silently — a task
naming v1 that v1 does not list is invisible to the milestone's
sequence and present on the board. Two tasks stood that way.

cairn task place writes both, refuses a milestone with no position —
the order outranks every score, and it is the half that gets skipped
— and takes a task out of the plan with --milestone none. Every write
is a line edit, so the section comments recording why an order is
what it is survive. task check gains a fourth rule reporting the two
files disagreeing in either direction, and the pre-commit hook
carries it.

Closes F063
```

## Summary

One command writes a task's milestone and its position in that
milestone's `tasks:` order, and one check reports them disagreeing.

The command refuses a milestone without a position, because the order
outranks `ICE` and is the half nothing prompts for. `--milestone` is
optional, so a position flag alone reorders inside the milestone the
task already names; `--milestone none` clears the field and takes the id
out of the list. Every write is a line edit anchored on a list entry,
which is what keeps `v0`'s six section comments attached to the blocks
they label.

Reviewers should look at `placement.py` — the split between what refuses,
what plans and what writes — and at `milestone_list.py`, which is where
the comments either survive or do not.

## Changes

```yaml
bin/cairn_lib/task/fields.py:
  renamed from status.py. set_field writes one top-level scalar as a
  line edit, text_with_field returns what it would write without
  writing, set_status is the named wrapper accept calls.
bin/cairn_lib/task/milestone_list.py:
  new, pure. Position, entries, insert and remove over a top-level
  `tasks:` block. Insertion is anchored on an entry, copies that
  entry's indentation, and refuses an anchor the list does not carry,
  an id it already holds, an inline list and a file with no single
  top-level `tasks:` key.
bin/cairn_lib/task/placement.py:
  new. refusals over the loaded roadmap, plan reading the files and
  returning the text each is to hold, perform writing them, and
  disagreements reporting both directions of the fourth rule.
bin/cairn_lib/task/refusal.py:
  new. Refusal, moved out of accept.py now that two commands answer
  with one.
bin/cairn_lib/task/accept.py:
  imports set_status from fields and Refusal from its own module.
bin/cairn_lib/task/__init__.py:
  the group makes four changes now, not three.
bin/cairn_lib/task/cli.py:
  the place command and its four position flags, report_placement,
  the fourth kind in report_findings and in what it says to do
  instead, and accept's three verbs called through their module now
  that place has three of the same name.
bin/tests/test_task.py:
  the line edits against literal YAML, the refusals and the writes
  against temporary roadmaps, both directions of the check, the
  reporting, the CLI's refusal paths, and a read-only backstop over
  this repository.
doc/roadmap/tasks/archive/<id>-<slug>/00-meta.yml:
  T006 and T007 no longer name v1, which v1 never listed. Cleared
  through the new command.
```

## Tests

```text
python3 -m unittest discover -s bin/tests      374 tests, all green
bin/cairn task check                           no findings, exit 0
bin/cairn roadmap status | head -5             the board still loads
bin/cairn task place --help                    names the four flags
bin/cairn task place F014 --milestone v2       refused, exit 2, and no
                                               milestone file changed
grep -c '^\s*#' v0's meta.yml                  6, as before
```

By hand, in this repository: `place D011 --milestone v0 --first` moved
one line in `v0`'s list, left its six comments where they were, and was
reverted. `place T006 --milestone none` and the same for T007 are the
two data fixes, and they are in the diff.

66 of the 374 tests are new.

## Documentation

```yaml
bin/doc/task.md:
  a `task place` section — the refusals, the anchoring rules, the
  order of the writes; the three rules became four; the check's four
  kinds of finding; the module list and the two paragraphs about the
  split; the tests paragraph.
bin/README.md:
  place named among the commands that exist, in the hook paragraph,
  in the exit codes and in the backstops.
doc/roadmap/00-RULES.md:
  "Milestone and order change together" gained the flags, the
  refusals, the line-edit guarantee and both directions of the check.
doc/roadmap/instructions.md:
  a milestone change names the command; assigning one in the backlog
  now says "and its place in that milestone's order".
doc/roadmap/skills/task-create.md, task-split.md, task-update.md:
  the hand edit of a `tasks:` list became the command in all three.
doc/roadmap/schema.yml:
  deliberately untouched. No new field and no changed type —
  `milestone: string|null` and `tasks: list<string>` are exactly what
  place writes.
doc/roadmap/milestones/*/meta.yml:
  deliberately untouched. v0 through v5 keep the order they had;
  T006 and T007 were never listed, so clearing them changed no list.
```

## Follow-up

- `roadmap status` has no view of a milestone's order as a sequence.
  `place` makes the order writable, and reading it back is still a
  `grep` of the milestone's file.
- The check reports a milestone listing an id no task carries, and
  `place` cannot clear that entry: there is no task to name it by.
  Removing a stale id is still a hand edit.

## Friction

- The plan asserted that `load_roadmap` warns about a task naming a
  milestone that does not exist. It does not, and nothing else did
  either. The claim read as a fact about the code and was one sentence
  in a section about something else; it took a grep of every
  `warnings.append` in the tool to find out. Preparation that names a
  behaviour the plan then relies on is worth checking at the point it
  is written, not at the point it is used.
- The plan's "Where the writing lives" block and its "Task Checklist"
  disagreed about which module owns `Position`. Two lists of the same
  decision, written in different sections, drift the same way the two
  milestone files do.
- `bin/cairn task path <ID>` was the only way to reach T006's and
  T007's files, because the working set is scanned for path
  references and a task directory cannot be written down. That worked
  exactly as intended — it is recorded because it is the first time
  the rule and the tooling met in a task that had to edit another
  task's file.
