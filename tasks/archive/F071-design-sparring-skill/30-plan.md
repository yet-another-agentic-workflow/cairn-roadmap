# Plan — A diagram-first sparring skill that leaves records behind

# Analysis

`doc/roadmap/skills/` holds five files today, all about one task's
lifecycle: `task-create`, `task-prepare`, `task-execute`, `task-split`,
`task-update`. They share a shape that this skill copies:

```yaml
title:      "# <Name> Skill" + "Version: **N.0**"
purpose:    one or two sentences, then the transition it performs
Scope:      a yaml block of `may:` and `must_not:`
"What to read": the pages the skill depends on, doc/toolbox.md last
steps:      "## 1." … "## N.", imperative, commands where a command exists
Output:     what the skill leaves behind, and what runs next
length:     115-218 lines; task-prepare is 115, task-execute 218
```

`bin/cairn context doc/roadmap/skills/task-prepare.md` reports what governs
that directory: **P001** (tool narrows, agent argues) and **P002** (four
kinds of content, four homes). Nothing else binds it, no slice owns it, no
trap points at it.

Three facts constrain the writing:

* **P001** — anything deterministic belongs in a command. The skill must
  therefore *call* `bin/cairn context <path>`, `bin/cairn adr for <path>`
  and `bin/cairn roadmap status` rather than tell the agent to search. It
  must not instruct the agent to work out something a command answers.
* **P002** — the closing step is this principle applied. The skill routes
  its output to four homes and restates none of their rules: the shapes
  live in `doc/adr/00-RULES.md`, `doc/design-notes/00-RULES.md` and
  `task-create`.
* **`doc/adr/00-RULES.md`** already carries both halves of the closing
  step: *"Talk it through before writing it down"*, and the authority
  ladder over `rationale[].kind` — any `preference` claim escalates, else
  any `empirical` re-measures first, else the agent re-derives and
  proposes. The escalation criterion is a pointer, not a new rule.

Two pages enumerate the directory's contents and become wrong the moment a
sixth file lands:

```
CLAUDE.md:184  "…has one file each for creating, preparing, executing,
                splitting and updating a task."
doc/roadmap/00-RULES.md:7-8  the yaml block naming which skill covers
                which activity
```

`bin/cairn roadmap next` names a skill per **status**, in
`bin/cairn_lib/`; design sparring is not a status, so no code learns about
this file and none has to.

The substrate the skill draws from exists: `frontend/doc/slices/` and
`backend/doc/slices/` (`F068`), each with `owns`, `may_depend_on`,
`patterns` and `doc`, and `bin/cairn arch usage` for how heavily a port is
used. That is enough for a slice-level class diagram to come out the same
every time without anything generating it.

# Implementation Strategy

One new file plus two one-line corrections. No Python, no schema, no
command — the whole task is the skill's text, and its quality is the whole
deliverable.

The skill is written **as a session script**, in the order a session
actually runs, because that is what makes it followable under load:

```
draw the current state → options as variants → decide or escalate
                       → close in one pass
```

Three shapes were rejected on the way:

* **A lens declared per session.** The criterion said so until 2026-08-18,
  and it re-imported at session level exactly the up-front classification
  the design note rejected at skill level. Most real questions are both
  halves, so a mode is wrong as soon as one is mixed, and the declaration
  changes nothing about what happens next. What does change is who settles
  a claim — which is per claim, and is already how `rationale[].kind`
  types a decision's basis. The separation moves to that granularity, and
  the rule that earns its cost is naming the crossing.
* **A diagram-notation specification.** UML/P is semantically defined and a
  reproduction of it here would be several hundred lines nobody reads
  mid-session. What is kept is one line per kind — the question it answers,
  what its lines mean — plus the consistency rule and "when in doubt,
  follow UML and say what the line means in a clause".
* **Restating the record formats.** The ADR frontmatter, the design note's
  `Outcome` block and the task fields all have rules of their own. Copying
  them into a sixth file guarantees the copy drifts; the skill names the
  page and the command instead.

The notation table is the one place where being terse costs meaning, so it
is fixed here rather than left to the executor:

| Tag | Answers | Lines mean |
| --- | --- | --- |
| `CD` | what the structure is | association plain, composition filled diamond, generalisation hollow triangle, dependency dashed open arrow; cardinalities where they carry a claim |
| `OD` | what one concrete case looks like | links between named instances `name:Type`; no cardinalities, and never a rule |
| `SD` | what happens over time between parts | solid arrow a message, dashed arrow a return, one interaction per diagram |
| `SC` | how one component behaves | states and transitions, `event [guard] / action` |

with three rules around it: the question picks the kind, one arrow shape
keeps one meaning for the length of a session, and the tag names the
language when it is not UML (`C4 L2`, `flow`) because UML is the default
here — it is the notation that separates structure from behaviour.

# Files to Modify

```yaml
doc/roadmap/skills/design-sparring.md:
  new: the skill. Target 120-160 lines, in the shape the five siblings use

CLAUDE.md:
  line ~184: the enumeration of doc/roadmap/skills/ stops being a list of
  five task activities. It names the design-sparring skill and what it is
  for, in one clause, without touching the Interaction section above it

doc/roadmap/00-RULES.md:
  lines 7-8: one row in the header block, so a reader of the roadmap's own
  rules learns that the directory holds a skill that is not task lifecycle
```

Nothing else. `doc/toolbox.md` ships commands and gains no row; `bin/**`
and the five sibling skills are untouched.

# Task Checklist

1. Read `doc/roadmap/skills/task-prepare.md` and `task-execute.md` for the
   house shape, and `doc/adr/00-RULES.md` for the authority ladder the
   closing step points at.
2. Write `doc/roadmap/skills/design-sparring.md`:
   1. purpose, `Version: **1.0**`, and the transition
      `an idea → a diagram → options → records`.
   2. `Scope`: `may` [draw, argue, propose records, create tasks, ask the
      user]; `must_not` [implement, modify source code, write a record the
      user has not settled, save a diagram as a file, decide a `preference`
      claim].
   3. `What to read`: `bin/cairn context <path>` for the affected scope,
      the slice registries, `doc/principles/`, `doc/adr/README.md`,
      `doc/toolbox.md` last.
   4. `Product and architecture` — a short section before the steps,
      because it governs all of them rather than being a phase: a claim is
      marked as one or the other only where that changes who settles it,
      and a crossing is named in the clause that makes it. No lens is
      declared for the session.
   5. Step 1 — draw the current state from the registry, tagged. The
      notation table above, the three rules around it.
   6. Step 2 — options as diagram variants, two to four, each with its
      cost, ending in a recommendation. A cost offered as a reason to
      change what the product does is a crossing and is named as one.
   7. Step 3 — decide or escalate, by the `rationale[].kind` ladder, with
      `bin/cairn adr for <path>` as how the records are found.
   8. Step 4 — close in one pass: the record, the tasks via `task-create`,
      the note with its `Outcome`. A design note only where the session
      produced a frame; where it produced only work, the tasks are the
      whole output.
   9. `Output` — what exists afterwards, and what does not: no diagram
      file, no mermaid unless a shareable artefact was asked for.
3. Correct `CLAUDE.md`'s enumeration of the skills directory.
4. Add the row to `doc/roadmap/00-RULES.md`'s header block.
5. Run the done gate.

# Boundaries

* **No command, no Python.** `bin/**` is not touched, and no diagram
  generator is written. The maintainer settled this: the agent reads the
  registry and draws. A repeatedly requested diagram earns a task later,
  the way `dart_cd` was parked.
* **No second skills directory.** The file goes beside the five, in
  `doc/roadmap/skills/`, even though it is not a task-lifecycle skill.
  `doc/skills/` was considered and rejected in preparation.
* **Do not split product and architecture into two skills, and do not
  declare a lens per session.** The separation is per claim, where the
  authority differs. Whether the two stay one skill is already the
  `still_open` line in `doc/design-notes/2026-08-17-agent-workflow.md`
  and is answered after real sessions.
* **Do not edit that design note.** It is dated; only a factual correction
  or an `Outcome` addition is legitimate, and F071 is already listed there.
* **Do not touch the five sibling skills**, and do not refactor their
  shared shape into a template.
* **Do not rewrite `CLAUDE.md`'s Interaction section.** Its "Draw, and say
  which language you are drawing in" bullet already mandates the tag and
  stays as it is; only the skills enumeration line changes.
* **No ADR and no principle for this task.** A work instruction is not a
  decision record — what was settled here is already in the design note.
* **Do not restate the record formats.** Point at `doc/adr/00-RULES.md`,
  `doc/design-notes/00-RULES.md` and `task-create`; a copy drifts.

# Definition of done

Documentation only — no code, no test suite, no running stack. The
frontend and backend gates do not apply and are not to be run.

```sh
ls doc/roadmap/skills/*.md | wc -l                  # 6
awk '!/^\|/ && length > 80' doc/roadmap/skills/design-sparring.md
                                                    # nothing: prose wraps
                                                    # at 80, table rows may
                                                    # not and are exempt
bin/cairn context doc/roadmap/skills/design-sparring.md      # binds P001, P002

grep -n "creating, preparing, executing, splitting and updating" CLAUDE.md
                                                    # nothing: the five-item
                                                    # enumeration is gone
grep -rn "design-sparring" CLAUDE.md doc/roadmap/00-RULES.md # both name it

grep -cE "^## [0-9]" doc/roadmap/skills/design-sparring.md   # 4 steps
grep -n "crossing" doc/roadmap/skills/design-sparring.md     # the rule, and
                                                    # an example of it
grep -n "CD\|OD\|SD\|SC" doc/roadmap/skills/design-sparring.md
                                                    # the notation table

bin/cairn task check                                # tree and status agree
git status --short                                  # 4 paths, no more:
                                                    # the skill, CLAUDE.md,
                                                    # 00-RULES.md, this task
```

Two checks are judgement and have no command: that the skill reads as a
session script rather than a specification, and that it restates no rule
that already lives in `doc/adr/00-RULES.md`, `doc/design-notes/00-RULES.md`
or `task-create`.

# Risks

| Risk | What shows it |
| --- | --- |
| The skill grows into a UML specification | It passes 200 lines, or the notation table gains a second row per kind. The five siblings are the length reference |
| The closing step is copied instead of referenced | `grep -c "rationale" doc/roadmap/skills/design-sparring.md` finds the ladder spelled out rather than the rules page named |
| The enumeration in `CLAUDE.md` is corrected and `00-RULES.md` forgotten | The `grep -rn "design-sparring"` line of the gate returns one file, not two |
| Written as prose about sparring rather than as steps to run | No numbered step contains a command, and the agent following it still has to decide where to start |
| The claim marking becomes a label on every sentence | The skill marks claims it never has to settle. The rule is `only where it changes who decides`, and the crossing is the case it exists for |
| The crossing rule is stated but never shown | No example in the skill of a cost answering a product question, which is the one move a reader has to recognise mid-session |
