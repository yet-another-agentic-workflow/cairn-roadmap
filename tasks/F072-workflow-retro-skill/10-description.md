# Judge the friction, across tasks, with a memory

# Abstract

An executing agent records what got in its way; nothing decides whether it
was worth changing — and most activities have nowhere to record it at all.

# Context

Batch 1 gave `50-result.md` a **Friction** section, deliberately as
observation only. The reason for the split is that the agent that hit the
friction has the evidence but the wrong context — it is deep in one task,
it cannot see whether this recurs, and it has an interest in moving on.

The judgement needs the opposite: several tasks at once, no stake in any
of them, and a memory of what has already been dismissed. Without that
memory, every local annoyance gets re-litigated and the rule book grows.

[P003](../../../cairn/doc/principles/P003-repeated-violation-becomes-a-guard.md) gives
the decision rule: an instruction violated twice stops being an
instruction. Finding the *twice* is exactly what this skill is for.

It is a skill and not a resident agent, on purpose. The maintainer already
watches five terminals; a sixth is a cost with no matching benefit.

Preparation on 2026-08-18 found two things that changed the shape, both
recorded in the
[design note](../../../cairn/doc/design-notes/2026-08-18-harness-and-product-split.md):

**The result is the wrong file.** By P002's own test — who writes it, who
reads it, when it stops being true — `50-result.md` is handover, read once
by the maintainer, while friction is read later by a different reader and
a dismissal has to survive. And only the executing agent had a home at
all: F060 recorded that friction found while *preparing* has no file to go
in. So friction leaves the task and goes to one inbox per project.

**The inbox is not split per tool.** Reading the 17 recorded sections, one
item routinely names a roady skill and a cairn command at once, and the
agent writing the report cannot know which tool owns the fix. Deciding
that is the judgement, which P003 takes away from the reporter.

The evidence already exists: 17 archived results carry a Friction section,
and one item — a done-gate line that cannot fail, cannot run, or
contradicts its own checklist — appears in eight of them.

# Goal

An occasional pass that turns recurring friction into a guard, a tool or a
correction — and dismisses the rest on the record.

# Acceptance Criteria

- Friction is reported to one inbox per project: one file per activity
  that hit it, `<skill>-<origin>.md`, with frontmatter naming `skill`,
  `origin` and `date`. `origin` is a task id where there is one and a date
  otherwise; a second session on the same pair appends to the same file.
- There is **no report when there was no friction**, and every session
  that ran a skill says in chat which it was: `friction: none`, or the
  path it wrote.
- The rule is stated once, in the worked repository's `CLAUDE.md`,
  pointing at cairn's friction rules page. No skill restates it.
- `50-result.md` no longer carries a Friction section, and nothing in
  roady's instructions, schema or skills asks for one.
- `cairn friction list` prints the reports the ledger has not judged,
  verbatim, oldest first. It reads the store named in `cairn.yml`, never
  writes, and judges nothing — no clustering, no filtering by opinion.
- The skill keeps its memory in the store's `ledger.yml`: which reports
  have been judged, and one entry per item with its verdict, so it does
  not need to be told where it left off and a dismissal stays dismissed
  unless it recurs.
- For each item seen in two or more origins it proposes one of: a
  structural change, a tool, a guard, or an instruction change — in
  P003's order of preference. Items seen once are named as local.
- It never applies a change unasked. Approved prose edits — `CLAUDE.md`,
  the skills, `instructions.md`, the rules pages — are made in the
  session; anything needing code becomes a roady task.
- A pass writes a dated note only when it changed something; dismissals
  live in the ledger with their reason and what would reopen them.
- The 17 existing Friction sections are imported as reports and removed
  from the archived results, leaving one copy.
- Nothing in the product changes.

# Evidence

The maintainer on 2026-08-17, on wanting the executing agent to report
rather than propose. The 17 recorded sections, and the eight-task
recurrence, counted on 2026-08-18. The inbox's shape, its location outside
the checkout, and the removal of the result's section were settled with
the maintainer in the session of 2026-08-18.
