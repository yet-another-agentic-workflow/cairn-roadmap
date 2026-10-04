# Give a lead its manual in the tools, not in one project's memory

# Abstract

A lead is the session that drives a milestone through subagents while
the maintainer is away. Its manual is a memory file in keepclone,
`how-a-lead-works.md`, which cairn's own leads are told to read with
parts crossed out. It is a workflow rule set, not a product concern,
and it lacks what the design round of 2026-10-04 settled.

# Context

Designed in `cairn: doc/design-notes/2026-10-04-agency-and-evidence.md`. What the skill has to carry beyond today's file:

```yaml
rfc:       when a lead opens an RFC (F083) and picks its reviewers
           (F084); small calls without a signal stay in the task
honest:    a lead never writes the maintainer's consent: no handover
           text in their voice that says tables "stand", no "answered"
           for what was not. What the maintainer did not read is
           recorded as the lead's decision
counts:    "closed N, filed M" and the open questions come from the
           store's commands, never from the lead's memory
handover:  the next lead reads the milestone's goal, the board and the
           open RFCs; the kickoff names only what those cannot show
attention: the maintainer's attention is what the workflow protects:
           one question at a time, plain words, no side findings in chat
artifacts: where a lead's working files go, so they stop collecting in
           a screenshots folder and in memory
```

The four session reports beside the note show six failures the skill
answers with a rule each: leads wrote the maintainer's consent in the
maintainer's voice; a lead miscounted the tasks it filed; leads edited
work after the last review and accepted it without a re-check; a lead
passed its own context stop; every reviewer's "for the maintainer"
became the lead's decision; and the maintainer never read the veto
tables, so a default a lead takes is the lead's decision and is never
recorded as reviewed.

`30-plan.md` sorts every rule of the memory file into general (moves),
keepclone's own (stays) or dropped (with the reason).

The parts of the memory file that are keepclone's own (cargo targets,
devices, the fvm guard) stay in keepclone. A cairn lead may not change
keepclone's files beyond minor documentation, so shrinking the memory
file there is the maintainer's step, named in this task's result.

# Goal

A lead in any project loads one skill by name and works the same way;
a project's memory holds only what is that project's own.

# Acceptance Criteria

- A skill for leading a milestone ships with the tools and is listed by
  `skills list`; it carries the general rules of today's memory file
  and the six points above.
- No rule in it names keepclone, cargo, a device or fvm.
- The result lists, line by line, which rules of the memory file moved,
  which stay as keepclone's own, and which were dropped and why.
- `CLAUDE.md` names the skill where it describes the roadmap workflow.

# Evidence

- `cairn: doc/design-notes/2026-10-04-agency-and-evidence/`: leads 6
  and 7 drafted kickoffs in the maintainer's voice saying "the veto
  tables at the end stand unless I say otherwise"; lead 7 passed its
  own context stop; leads kept decisions notes and 20 task folders in
  `screenshots/`.
- This session's kickoff: "Read how-a-lead-works.md (its review and
  accept rules apply; its cargo, device and fvm rules do not)".
