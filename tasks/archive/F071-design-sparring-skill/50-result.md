# Result

## Commit

```text
doc(meta): spar over a design and leave the records behind

The thinking that produced a decision had no artefact: the terminal
held the argument, the repository held only what it decided, and the
next session rebuilt the frame. `design-sparring.md` is the sixth
skill in the roadmap's skills directory and the only one that is not
a task's lifecycle.

It runs as a session script. It opens with the affected scope drawn
from the slice registry and tagged with its type, argues two to four
options as variants of that same diagram with their costs, and closes
in one pass into a principle or a decision, the tasks that follow,
and a design note whose Outcome links them and says what stayed open.

The notation is one line per diagram kind plus three rules, not a
specification: what survives without a toolchain is naming the type
and holding one arrow shape at one meaning. Product and architecture
stay one skill, separated per claim rather than per session, because
that is the granularity at which who settles it actually changes —
and the crossing between them is named out loud.

CLAUDE.md and doc/roadmap/00-RULES.md stop enumerating five task
activities, so the directory and the pages describing it agree.

Closes F071
```

## Summary

One new skill and two one-line corrections. No command, no Python, no
schema: the deliverable is the skill's text, and its quality is the whole
task.

The shape it copies is the five siblings' — purpose, `Scope`, what to
read, numbered steps, what it leaves behind — with one section that is
not a step, because product and architecture govern all four steps rather
than being a phase of them.

## Changes

```yaml
doc/roadmap/skills/design-sparring.md:
  new, 177 lines. Purpose and the transition `an idea → a diagram →
  options → records`; Scope; what to read, `bin/cairn context` first and
  doc/toolbox.md last; the Product and architecture section; four steps —
  draw the current state, options as diagram variants, decide or
  escalate, close in one pass; Output

CLAUDE.md:
  the skills bullet no longer lists five task activities. It names the
  five as activities and design-sparring.md as the session upstream of
  them. The Interaction section is untouched

doc/roadmap/00-RULES.md:
  one row in the header block, `arguing_a_design:`, so a reader of the
  roadmap's own rules learns the directory holds a skill that is not
  task lifecycle

doc/roadmap/tasks/<id>-<slug>/:
  status, log, this file
```

The notation table is fixed at four rows — `CD`, `OD`, `SD`, `SC` — each
with the question it answers and what its lines mean, and three rules
around it: the question picks the kind, one arrow shape keeps one meaning
for the session, and a line the table does not fix follows UML and says
what it means in a clause.

## Tests

Documentation only; the plan's done gate names no suite and the frontend
and backend gates do not apply. Every mechanical check in it was run:

```text
ls doc/roadmap/skills/*.md | wc -l            6
awk '!/^\|/ && length > 80' <skill>           nothing
bin/cairn context <skill>                     binds P001, P002
grep "creating, preparing, executing, …"      nothing in CLAUDE.md
grep -rn design-sparring CLAUDE.md 00-RULES   both, one line each
grep -cE '^## [0-9]' <skill>                  4
grep -n crossing <skill>                      the rule, and an example
grep -n 'CD\|OD\|SD\|SC' <skill>              the notation table
bin/cairn task check                          no findings
bin/cairn adr check, bin/cairn arch check     no findings (the hook runs
                                              both and neither is in the
                                              gate)
```

The two judgement checks the plan names were held to by hand: the file
reads in the order a session runs rather than as a specification, and it
restates no rule that lives in `doc/adr/00-RULES.md`,
`doc/design-notes/00-RULES.md` or `task-create` — each is named and
pointed at, and `rationale` appears once, as the field the escalation
ladder is keyed on.

## Documentation

The skill is the documentation. Two pages that enumerate its directory
were corrected in the same pass.

Deliberately left alone:

```yaml
doc/toolbox.md:      ships commands; this task adds none
bin/**:              no generator. The agent reads the registry and draws
the five siblings:   untouched, and their shared shape not refactored
2026-08-17 note:     dated, and it already lists F071 in its Outcome
no ADR, no principle: a work instruction is not a decision record, and
                     what was settled here is in that note
```

## Follow-up

* Whether product and architecture sparring stay one skill is the
  `still_open` line in `doc/design-notes/2026-08-17-agent-workflow.md`,
  and it is answered after real sessions rather than here.
* A diagram asked for repeatedly at the same scope is what would earn a
  generator — the way `dart_cd` is parked. Nothing to do until it recurs.
* The skill's `Version: **1.0**` will move once its outputs have been
  seen; the five siblings are at 2.0 for the same reason.

## Friction

* The gate's last line reads `git status --short  # 4 paths, no more`,
  but executing any task writes `40-log.md` and `50-result.md`, so a tree
  that satisfies the plan shows six. The intent is clear from the four it
  names; the count is not checkable as written.
* The plan targets 120-160 lines and the risk table names 200 as the
  failure. Two numbers for one property, and the one in `Files to Modify`
  is the one that reads like a boundary while the one in `Risks` is the
  one with a stated consequence.
