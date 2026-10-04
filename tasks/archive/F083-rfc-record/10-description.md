# Give a question for the maintainer a record of its own, the RFC

# Abstract

What a lead asks the maintainer has no home. It sits in the chat, in
memory files that are deleted later, and in task text the maintainer
should not have to read. Leads count and report it by hand, and get it
wrong. An RFC is a small record in the store for one such question, its
options and its answer, and the maintainer's list is computed from them.

# Context

The design is in the note `cairn: doc/design-notes/2026-10-04-agency-and-evidence.md`, section "Settled: an RFC is the record
between a lead and the maintainer". It holds the fields, their types,
the states and the layout. Read it first; this task builds it and
decides nothing in it again.

What the note settles, in short:

```yaml
record:   its own directory in the store, beside tasks/; a typed header
          read against a schema, and a prose body
id:       RFC<n>, allocated the way task ids are (every branch and
          working tree)
states:   draft, proposed, accepted, rejected, superseded, stale,
          withdrawn; a closed set, no time limits
strict:   state, a reviewer's kind (human, agent), role (required,
          optional) and verdict (pending, questions, accept, reject)
soft:     signals and perspectives come from a vocabulary; a word not
          in it is a warning
across:   accepted needs an answer and every required reviewer's
          accept; 2-3 options is the default, under 2 or over 4 warns
not_adr:  an ADR is a lasting rule and one possible result of an RFC
```

The note names the seven states but not the moves between them, and
puts `blocks:` on the RFC rather than a field on the task. The flow is
the maintainer's RFC status flow, set by the lead in `30-plan.md`'s
veto table; "a task can name the RFC it waits for" is the RFC's
`blocks:`, a default in the same table.

A human reviewer's comment holds their own words. They may contain
quotation marks, so the header stores them as a YAML block (`|`), which
needs no escaping.

# Goal

The maintainer runs one command and sees the questions that wait for
them, each in the same layout, counted by the tool. A task can name the
RFC it waits for.

# Acceptance Criteria

- roady creates an RFC with the next free id, and a checker reads every
  RFC against the schema: the closed sets are errors, the vocabulary
  and the number of options are warnings, and the rules across fields
  hold.
- A state changes only along the flow in the note; any other change is
  refused.
- One command lists the proposed RFCs whose human reviewer has not
  answered, one line each, with how many tasks each blocks.
- One command shows an RFC in the note's fixed layout: title, why, the
  counts of blocked tasks and related records (no ids), the reviewers,
  the options with the recommendation marked.
- An RFC accepted without a human reviewer shows that in the layout.
- The reference page and the toolbox say which command answers which
  question, and say in two sentences how an RFC differs from an ADR.

# Evidence

- Four lead sessions, reported in
  `cairn: doc/design-notes/2026-10-04-agency-and-evidence/`: a lead
  wrote "Every decision on the board is answered" with 4 open; "26
  tasks filed" where the store shows 44; decisions answered over nine
  days from a file kept in a screenshots folder.
- The maintainer overviews work with `roady roadmap status -d | grep`.
