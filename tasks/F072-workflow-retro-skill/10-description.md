# Judge the friction, across tasks, with a memory

# Abstract

An executing agent records what got in its way; nothing decides whether it
was worth changing.

# Context

Batch 1 gave `50-result.md` a **Friction** section, deliberately as
observation only. The reason for the split is that the agent that hit the
friction has the evidence but the wrong context — it is deep in one task,
it cannot see whether this recurs, and it has an interest in moving on.

The judgement needs the opposite: several tasks at once, no stake in any of
them, and a memory of what has already been dismissed. Without that memory,
every local annoyance gets re-litigated and the rule book grows.

[P003](../../principles/P003-repeated-violation-becomes-a-guard.md) gives
the decision rule: an instruction violated twice stops being an
instruction. Finding the *twice* is exactly what this skill is for.

It is a skill and not a resident agent, on purpose. The maintainer already
watches five terminals; a sixth is a cost with no matching benefit. It runs
in `main`, which is idle most of the time, when they choose.

# Goal

An occasional pass that turns recurring friction into a guard, a tool or a
correction — and dismisses the rest on the record.

# Acceptance Criteria

- `cairn roadmap friction <start> [<end>]` collects the Friction sections
  from the results of tasks accepted in that commit range. `<end>` is
  optional, so an old range can be examined without everything since.
- The skill keeps its own memory of what it has already judged, so it does
  not need to be told where it left off, and a dismissed friction stays
  dismissed unless it recurs.
- For each recurring item it proposes one of: an instruction change, a
  guard, a tool, or a structural change that makes the mistake
  inexpressible — in that order of preference, per P003.
- It distinguishes what recurs from what was local, and says which is
  which rather than proposing something for everything.
- It never applies a change unasked. The maintainer approves.
- It may edit `CLAUDE.md`, the skills, `instructions.md` and the hooks —
  and nothing in the product.

# Evidence

The maintainer on 2026-08-17, on wanting the executing agent to report
rather than propose, and on this being work they currently do by hand
alongside product review.
