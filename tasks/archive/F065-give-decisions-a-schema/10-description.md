# Give decisions a schema they can be checked against

# Abstract

31 ADRs hold their relationships in prose bullets, so nothing can ask which
decisions bind a file, what refines what, or whether an agent may change
one on its own.

# Context

The graph already exists in semi-structured form. ADR-0030 carries
`Refines`, `Depends on`, `Mirrors` and `Detail` as markdown bullets, and
the index carries `Area` and `Status`. What is missing is not a store but
three things: a form a program can read, the reverse edges, and a binding
from a decision to the code it governs — `Area` has six values for 32
decisions, which is too coarse to narrow anything.

A graph database, a vector index and a logic solver were all rejected;
[P004](../../principles/P004-structure-not-storage.md) records why. The
short version: at this size retrieval is not the problem, and a solver
would need a shared vocabulary that is harder to write than the decisions.

The field that changes agent behaviour is `rationale[].kind`. A decision
usually rests on several claims of different kinds, and the authority to
change it follows from them rather than being declared:

```yaml
any preference claim: escalate
else any empirical:   re-measure first
else:                 re-derive and propose
```

Decisions made inside tasks are the second half of the problem: 75 of 111
tasks reference an ADR, and task descriptions carry headings like *"Two
decisions, settled with the user"*. That is a second, invisible decision
store, and it is where drift starts.

This task writes the schema and migrates the records. Querying them is
`F066`; nothing here validates, and nothing here is a command.

# Goal

Every decision and principle carries typed frontmatter, the 32 existing
ADRs are migrated, and a decision that outlives its task has a rule sending
it here.

# Acceptance Criteria

- A record is a single markdown file with YAML frontmatter, for both
  kinds. A record may have a sibling directory of the same name holding
  detail and evidence; that directory is optional, holds no metadata, and
  the file beside it stays the only record.
- A record carries at least: `id`, `kind` (`decision` | `principle`),
  `title`, `area`, `status`, `decided`, `rationale[]`, `alternatives[]`,
  the edges, and `binds` as path globs. Whether the code exists is a
  second field, not a value of `status`.
- `rationale[]` entries have a local `id`, a `kind` of `logical`,
  `empirical` or `preference`, a `claim`, and optionally `evidence` and
  `owner`. A claim may be referenced from another record as
  `ADR-0001#r1`.
- There are exactly four edges: `refines`, `depends_on`, `supersedes`,
  `derives_from`. `refines` is the wide one — it means this record adds
  reasoning that has to be read with the other, whatever the shape of the
  addition — so `Mirrors`, `Constrains`, `Relates to` and `Revises` become
  `refines` rather than four more edge kinds. Adding a fifth edge needs a
  stated reason, the same way `area` does.
- Reverse edges are **never written**. Each edge is recorded once, in one
  direction, and the reverse is computed. `Refined by` disappears as data,
  and `status: superseded` names no successor. The prose keeps pointing
  both ways, which is what `CLAUDE.md` already requires.
- `area` is a defined vocabulary in its own file, listing each value with
  its definition and its open-source projection, so a later split is a
  filter rather than a reorganisation. Only the maintainer adds a value;
  an agent that finds no fitting area takes the closest and says so.
- All 31 ADRs are migrated, keeping their prose bodies intact — the
  reasoning is the point and does not move into fields. Where a header
  bullet carried nuance the four edges cannot ("mirrors it, for a
  different reason"), that nuance moves into the body, not into the edge.
- **An edge exists only where a sentence in the record shows it.** The
  sentence may be one already in the body or one written in the same pass,
  and it may only state a relationship the record already argues — an edge
  needing new reasoning is left out and reported as follow-up. This
  departs from the 2026-08-17 design note, which rejected backfilling
  outright; the objection there was auditability, and a required sentence
  answers it. The rule is recorded in `doc/adr/00-RULES.md`, which names
  the note it departs from.
- **ADR-0001 stays a decision.** It was examined as a candidate principle
  — `CLAUDE.md` calls it *"the one property everything rests on"* — and
  kept: it has a rejected alternative and a concrete rule, which is
  decision-shaped. What made it look like a principle was that nothing
  could express what rests on it, and the edges now can.
- The four records in `doc/principles/` are brought onto the final schema.
  Their `derives:` field is a reverse edge and goes: the tasks it names
  carry `derives_from` instead, and the roadmap schema gains the field.
- `doc/adr/00-RULES.md` exists and carries the ADR rules currently in
  `CLAUDE.md`, which keeps only a pointer.
- `task-execute` gains the rule that a decision outliving its task becomes
  a record here rather than a paragraph in a task.

# Evidence

ADR-0030's header block, the index's `Area`/`Status` columns, and the
counts from 2026-08-17: 75 of 111 tasks reference an ADR, 72 of 111
descriptions reference another task. Recorded in
`doc/design-notes/2026-08-17-agent-workflow.md`.
