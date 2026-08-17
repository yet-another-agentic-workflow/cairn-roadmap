# Plan — F063

# Analysis

## The two files, and what already reads them

A task's milestone is one line in its `00-meta.yml`. Its position is one
line in `doc/roadmap/milestones/<id>-<slug>/meta.yml`, under `tasks:`.
Nothing writes either today, and `Roadmap.position_in_milestone`
(`bin/cairn_lib/roadmap/model.py`) already reads both — so ranking,
`roadmap status --sort milestone` and `roadmap next` need no change. This
task adds a writer and a check, not a model.

## The precedent for writing a roadmap file

`bin/cairn_lib/task/status.py` is the only thing in the tool that writes a
roadmap file's *content*, and it does so as a line edit over a regex
anchored at column zero. Its docstring says why: a PyYAML round trip
reflows every `>-` block scalar, loses field order, and touches twenty
lines to change one.

That reasoning binds here twice over. `v0`'s `tasks:` list carries six
section comments — *"# the daily toil, in the order it stops hurting"* —
which are the record of why the order is what it is, and PyYAML would
delete them silently. Every write in this task is a line edit.

## What the group already does with a decision

`accept.py` and `tiers.py` set the split this follows: a reader, pure
functions of what it read, and one writer. Every refusal is answered
before the first write, which is what makes "a refusal leaves the
repository as it found it" a property of the order rather than of a
rollback.

## The state of the data

```text
$ 129 tasks, 6 milestones, every task carries a milestone
T006  deprecated  names v1;  v1 does not list it
T007  deprecated  names v1;  v1 does not list it
```

Both were dropped from `v1`'s run order when they were deprecated and kept
the field. They are the only two findings the new check has in this
repository, and clearing them is part of this task — decided with the
maintainer on 2026-08-17: the check gets no exception for a terminal
status, because `milestone: v1` on a deprecated task claims a plan that
does not contain it, and git history keeps the record.

Only `v0` has comments inside `tasks:`. Every milestone has exactly one
top-level `tasks:` key, and in every file it is the last key, so the list
runs to the end of file.

# Implementation Strategy

## The command

```text
cairn task place <ID> [--milestone <v|none>] (--after <ID> | --before <ID>
                                             | --first | --last)
```

Four decisions, all settled with the maintainer on 2026-08-17:

```yaml
no_position_flag: >-
  refuse, naming the four flags, exit 2. The task exists because the
  position is the half most easily skipped; a default of "append" is
  that skip made invisible, and --last is one word away.
milestone_optional: >-
  a position flag alone reorders inside the milestone the task already
  names. Reordering is the same decision, and re-typing the milestone
  invites a typo that silently moves a task. A task naming no
  milestone, with no --milestone, is refused.
the_check: >-
  a fourth rule inside `task check`, so the pre-commit hook carries it.
  A mid-edit tree where the two files disagree is exactly what that
  hook exists to catch, and no new command shape is invented.
terminal_statuses: >-
  no exception. Every status is checked, and T006 and T007 are cleared
  in this task.
```

## Where the writing lives

`roadmap/` states in its own docstring that nothing there writes, and
`task/status.py` already writes a roadmap file from the `task/` group. So
all three new modules go under `bin/cairn_lib/task/`.

```text
fields.py          set_field(path, key, value); set_status wraps it
milestone_list.py  Position; insert(text, id, position) / remove — pure
placement.py       Placement, refusals(), plan(), perform(),
                   disagreements()
refusal.py         Refusal, which accept and place both answer with
```

`Position` sits beside the functions that take it, and `refusal.py`
follows `errors.py`'s own reasoning: two modules use it and neither is
the other's owner.

`status.py` is renamed to `fields.py` rather than gaining a second regex
beside it. The module's subject is "one top-level scalar field, as a line
edit" the moment `milestone:` needs the same treatment, and a file called
`status.py` that writes `milestone:` is a name that lies. `set_status`
stays as the named wrapper `accept.py` calls, so `accept.py` changes by
one import line.

`milestone_list.py` is `str -> str` and touches no disk, so comment
preservation, indentation and the anchor rules are tested against literal
YAML with no repository at all — the same split `path_references` and
`refusals` already have.

## The line edits, precisely

```text
--after F026    insert directly below the "  - F026" line
--before F026   insert directly above the "  - F026" line
--first         insert directly above the first "  - <ID>" line
--last          insert directly below the last "  - <ID>" line
```

Anchoring on entries rather than on the `tasks:` key is what keeps `v0`'s
comments attached to the block each one labels: a leading section comment
stays above `--first`'s insertion, and `--after F026` lands above a comment
that follows F026, which is the comment for the next section.

Indentation is copied from the entry the insertion is anchored to, so the
file's own style is preserved rather than a constant being assumed. An
empty `tasks:` list has no entry to anchor on: every position flag then
means the same thing, and the id is written as the first entry under the
key at two spaces.

`remove` deletes the one `  - <ID>` line and nothing around it. A comment
left labelling a section that is now empty is the maintainer's to tidy; a
tool that guessed which comments belong to which entry would be the YAML
round trip by another route.

## The order of the writes

Every refusal is answered first, and every new text is composed before
the first file is written — the list edits are pure, so an anchor the
target list does not carry fails while nothing is on disk yet. Then, in
this order:

```text
1. remove the id from the old milestone's list   (when it moves or unplaces)
2. insert the id into the new milestone's list   (unless --milestone none)
3. write the milestone field in 00-meta.yml
```

The field goes last on purpose: after step 1 alone the task still names the
old milestone that no longer lists it, and after step 2 alone it names the
old milestone while the new one lists it. **Both intermediate states are
findings the new check reports**, so a write that fails part-way leaves a
tree the hook refuses rather than one that looks correct. Nothing rolls
back — `accept.py`'s reasoning, that code running after something already
went wrong is code nobody has run.

## The check

`disagreements(roadmap)` is a pure function of the loaded roadmap and
returns both directions, ordered by task id:

```text
T006: names v1; v1 does not list it
F014: names v9; no milestone has that id
F014: v2 lists it; the task names v3
F999: v2 lists it; no task has that id
```

The third line is a milestone listing a task that names another, the
fourth one naming an id no task carries. The second is a task naming a
milestone that does not exist: nothing else in the tool reports it —
`load_roadmap` checks a task's status, its directory name and its
description, and neither loader looks at the milestone a task names — and
`roadmap/` is out of bounds here, so this check is where it belongs.

`report_findings` in `cli.py` gains a fourth block on stdout and a fourth
sentence on stderr, naming `task place` as the fix — the shape the other
three already have.

## Rejected on the way

```yaml
PyYAML round trip:
  rejected: deletes v0's six section comments and reflows every >- scalar.
a separate `roadmap check` command:
  rejected: >-
    a new command the planned tree does not have, and a check nothing
    runs before a commit is a check nobody runs.
inserting relative to the `tasks:` key rather than to an entry:
  rejected: >-
    --first would land above v0's leading section comment, detaching the
    comment from the block it labels.
skipping cancelled and deprecated tasks in the check:
  rejected: >-
    a permanent exception in a check whose value is that it has none.
    Two rows of data are cheaper than a rule with a carve-out.
`place` staging its writes:
  rejected: 00-RULES.md — the tooling does not touch the index, and
    `organize`'s staged rename is the one exception, for a reason that
    does not apply here.
```

# Files to Modify

```yaml
bin/cairn_lib/task/status.py:
  renamed to fields.py; set_field(path, key, value) generalises the
  regex, set_status becomes its wrapper
bin/cairn_lib/task/milestone_list.py:
  new; Position, and pure insert/remove over a top-level `tasks:` block
bin/cairn_lib/task/placement.py:
  new; Placement, Write, Disagreement, refusals, plan, perform,
  disagreements
bin/cairn_lib/task/refusal.py:
  new; Refusal, moved out of accept.py now that two modules answer with
  one
bin/cairn_lib/task/accept.py:
  the import, status.py -> fields.py, and Refusal out to its own module
bin/cairn_lib/task/cli.py:
  _add_place_command, _run_place, report_placement; report_findings and
  _say_what_to_do_instead gain the fourth kind
bin/tests/test_task.py:
  test classes for the three new modules, the CLI refusals, and a
  read-only backstop over this repository
doc/roadmap/milestones/v1-make-it-usable/meta.yml:
  unchanged — it never listed T006 or T007; named here so the choice is
  visible
bin/doc/task.md:
  the command table, "the three rules" -> four, a `## task place`
  section, the structure list, the tests paragraph
bin/README.md:
  the "exist today" line under the command tree
doc/roadmap/00-RULES.md:
  "Milestone and order change together" gains the refusal and the check
doc/roadmap/instructions.md:
  "milestone changes" under Updating Metadata names the command
doc/roadmap/skills/task-create.md:
  step 3's hand edit becomes `cairn task place`
doc/roadmap/skills/task-split.md:
  "Add the new tasks to the milestone's `tasks:` list" becomes the
  command
doc/roadmap/skills/task-update.md:
  milestone placement names the command
```

The two data fixes are `00-meta.yml` under T006 and T007; resolve them
with `bin/cairn task path T006`.

# Task Checklist

1. Rename `status.py` to `fields.py`; add `set_field`, keep `set_status`
   as its wrapper, update `accept.py`'s import and the existing tests.
2. Write `milestone_list.py`: `insert`, `remove`, `Position`, and the
   refusals for an anchor the list does not carry and an id it already
   holds.
3. Write `placement.py`: `Placement`, `refusals`, `plan`, `perform`,
   `disagreements`.
4. Add `place` to `cli.py`; extend `report_findings` and
   `_say_what_to_do_instead` with the fourth kind.
5. Tests for each of the three modules, the CLI's refusal paths, and the
   read-only backstop that asserts this repository has no disagreement.
6. Clear `milestone:` on T006 and T007 — through `bin/cairn task place
   T006 --milestone none`, which is also the first real exercise of the
   command.
7. Update `bin/doc/task.md`, `bin/README.md`, `doc/roadmap/00-RULES.md`,
   `doc/roadmap/instructions.md` and the three skills.
8. `bin/cairn task check` clean; the full suite green.

# Boundaries

```yaml
do_not_touch:
  bin/cairn_lib/roadmap/**: >-
    it reads. `position_in_milestone`, `ranking.py` and `ordering.py`
    already read both files correctly and this task adds no field —
    if one of them needs changing, the model was misread.
  doc/roadmap/schema.yml: >-
    no new field and no changed type. `milestone: string|null` and
    `tasks: list<string>` are exactly what `place` writes.
  the `tasks:` order of any milestone: >-
    v0 through v5 keep the sequence they have, comments included. The
    only list edit this task makes is none — T006 and T007 were never
    listed.
  bin/cairn_lib/guard/**: a different hook, and it shares no code.
  frontend/, backend/: this task touches neither side of the wire.
must_not_change:
  set_status's behaviour: >-
    accept.py depends on it returning the previous value and refusing a
    file without exactly one top-level `status:` line. Generalising the
    regex must not relax either.
  task check's exit codes: >-
    0 no findings, 2 findings, 1 could not run. The fourth kind is a
    finding, so it exits 2 like the other three.
  the index: >-
    `place` stages nothing. 00-RULES.md; `organize`'s staged rename is
    the one exception and its reason does not apply here.
scope_stops_at:
  a `--dry-run` on place: >-
    not in the acceptance criteria. `accept` has one because it amends a
    commit; `place` edits two files a `git diff` shows.
  tidying orphaned comments: >-
    a comment left labelling an emptied section is the maintainer's.
  a milestone that does not exist: refused, never created.
```

# Definition of done

```sh
python3 -m unittest discover -s bin/tests          # all green
bin/cairn task check                               # no findings, exit 0
bin/cairn roadmap status | head -5                 # the board still loads

# the four flags, against a scratch roadmap, not this one:
bin/cairn task place --help                        # names --after/--before/--first/--last

# the refusal, in this repository, writes nothing:
bin/cairn task place F014 --milestone v2 ; echo $?  # names the four flags, 2
git status --porcelain                              # empty

# the comments survive:
grep -c '^\s*#' doc/roadmap/milestones/v0-workflow-and-tooling/meta.yml   # 6

# the two findings are cleared:
grep -h '^milestone:' "$(bin/cairn task path T006)/00-meta.yml" \
                      "$(bin/cairn task path T007)/00-meta.yml"
                                                    # "milestone:" twice, no value
```

# Risks

```yaml
- risk: the line edit corrupts a milestone file that is not shaped like
    the six here.
  shows_as: a `tasks:` block with a different indent, an inline list, or
    two top-level `tasks:` keys.
  answer: refuse, as `set_status` does, naming the file and what it
    found. A test asserts each refusal.
- risk: renaming status.py breaks accept, which is the tool's only
    destructive command.
  shows_as: the accept tests, which drive `perform` against a temporary
    `git init` tree.
  answer: the rename lands in step 1 with the suite green before
    anything else is written.
- risk: the fourth check rule blocks commits in the other two worktrees
    the moment it merges.
  shows_as: agents on keepclone-agent2 and keepclone-agent3 hitting the
    hook on unrelated commits.
  answer: T006 and T007 are the only findings in the repository today,
    and this task clears them. Step 8 is the gate.
- risk: `--milestone none` on a task no milestone lists writes nothing
    and reports nothing.
  shows_as: silence where a confirmation was expected.
  answer: report the field it cleared and say the list did not carry the
    id, rather than treating a no-op as a failure.
```
