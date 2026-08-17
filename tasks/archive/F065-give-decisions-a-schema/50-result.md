# Result

## Commit

```
doc(adr): give the decisions a schema they can be checked against

31 decisions and 4 principles held their relationships in prose bullets
and eight relation words, so nothing could ask which decisions bind a
file, what refines what, or whether an agent may change one on its own.
Status conflated whether a decision stands with whether the code does
it, area lived only in the index, and the principles carried `derives:`
— a reverse edge naming tasks that never knew about it.

Every record now opens with typed frontmatter: id, kind, area, `status`
split from `built`, a `rationale` whose claims say what kind of claim
they are, the alternatives that were rejected, the edges, and `binds`
globs saying what the record governs. The bodies are unchanged bar the
deleted header block, a `## Relations` paragraph on the six records
whose relationship carried a nuance four edges cannot hold, and two
links added to sentences that already stated the relationship they now
carry as an edge.

Reverse edges are never written. `Refined by` moved onto the record
that argues it, a superseded record names no successor, and the
principles' `derives:` became `derives_from:` on the eleven tasks it
listed — the end that actually changes.

The four rules that were in CLAUDE.md are in doc/adr/00-RULES.md with
what this task settles beside them: the record shape, why there are
exactly four edges, and the rule that an edge exists only where a
sentence in the record shows it — which departs from the 2026-08-17
design note, and says so.

Closes F065
```

## Summary

The decision graph existed; nothing could read it. This makes it data
without moving any of the reasoning out of prose.

Three things arrive: a schema for both kinds of record, a vocabulary for
`area` with its open-source projection, and a rules file that governs the
two directories. Then 31 ADRs and 4 principles are migrated onto the
schema, and the one reverse edge in the corpus is turned around.

Where to look, in order of how much judgement is in it:

```yaml
judgement:  "rationale[] and binds[] on 31 records -- the kind of each
             claim decides what an agent may do with the record"
curated:    "derives_from on four records, and left off three that were
             candidates; doc/adr/00-RULES.md"
mechanical: "the header block -> frontmatter mapping, and derives_from
             on eleven task metas"
```

## Changes

| File | What it now does |
| --- | --- |
| `doc/areas.yml` | **new** — seven `area` values, each with a definition and a `projection: system \| process`, plus the rule that only the maintainer adds one |
| `doc/adr/schema.yml` | **new** — the record schema for both kinds: fields, claims and their three types, alternatives, the four edges and why four |
| `doc/adr/00-RULES.md` | **new** — governs `doc/adr/` and `doc/principles/`: the four editing rules from `CLAUDE.md`, the shape, the edges, no reverse edges, the sentence rule and its departure from the design note, and how agent authority follows from `rationale[].kind` |
| `doc/adr/0001…0031.md` | 31 records: frontmatter added, header block deleted, `## Relations` on six, one link added on two |
| `doc/adr/README.md` | points at the rules, the schema and the vocabulary; says the table is a hand-kept view until `F066` generates it, and that its Status column renders two fields |
| `doc/principles/P001…P004.md` | `derives:` removed; the "32 decisions" count corrected in P001 and P004 |
| `doc/principles/README.md` | points at the schema and the rules; drops "arrives with task F065"; says why a principle names no task |
| `doc/roadmap/schema.yml` | `derives_from` as an optional task field |
| `doc/roadmap/task-meta.schema.json` | the same field, with a record-id pattern — the file is `additionalProperties: false`, so without it every touched meta turns red in an editor |
| `00-meta.yml` of T021, F059, F060, F061, F064, F065, F066, F068, F069, F070, D012 | `derives_from`, and nothing else |
| `doc/roadmap/skills/task-execute.md` | the `adr:` destination names the rules file and what it applies to; `never: modify another task` gains the qualifier this task needed |
| `CLAUDE.md` | § "Decisions (ADRs)" is two pointers |

What the frontmatter carries, per record:

```yaml
id, kind, title, area, status, decided, rationale[], alternatives[], binds[]
built + built_note                      # decisions only
revised[], refines, depends_on, supersedes, derives_from, detail[]
```

`status` and `built` are split because they are orthogonal. Of the 31
decisions: 24 accepted and fully built, 4 accepted and partial, 2 accepted
and unbuilt, and 1 superseded that shipped.

### The edges, after migration

Eight relation words became four. `Mirrors` (0028, 0030), `Constrains`
(0031) and `Revises` (0019) are `refines`; `Relates to` (0029 → 0018) is
`depends_on`; `Refined by` on ADR-0012 is gone as data and is now
ADR-0028's `refines`. Six records carry a `## Relations` paragraph holding
the nuance the bare edge cannot: ADR-0026, 0027, 0028, 0029, 0030, 0031.

`derives_from: [ADR-0001]` sits on four records — ADR-0005, ADR-0012,
ADR-0016 and ADR-0019. Two already cited ADR-0001; two already stated the
property in a sentence, and that sentence gained a link rather than a
neighbour. ADR-0002, ADR-0011 and ADR-0024 were candidates and were left
out; `40-log.md` says why for each, and ADR-0002 argues against the edge
in its own words.

**ADR-0001 stays a decision.** It has a rejected alternative — a server
that can read content — and a concrete rule, which is decision-shaped. Its
r3 is a `preference` owned by the maintainer, so an agent must escalate
rather than re-derive it, which is the authority a principle would have
given it anyway.

## Tests

No code changed, so no Flutter and no Gradle. The plan's gate, from the
repository root:

```yaml
bin/cairn task check:              "no findings"
bin/cairn roadmap status:          "exit 0"
python3 -m unittest bin/tests:     "374 tests, OK"
check_records.py (scratchpad):     "35 records, 0 problems, exit 0"
frontmatter on every record:       "silent"
reverse or retired edge as data:   "nothing"
prose header block surviving:      "nothing"
CLAUDE.md keeps a pointer:         "0 occurrences of the old rule, 1 of
                                    doc/adr/00-RULES.md"
```

`check_records.py` parses all 35 records with PyYAML and fails on: a
missing or unknown field, `kind` disagreeing with the directory, an id
disagreeing with the filename, an `area` outside `doc/areas.yml`, an edge
naming a record that does not exist or itself, a cycle in `refines` or
`depends_on`, a duplicate or missing rationale id, a claim kind outside
the three, a `preference` with no owner, `built` missing on a decision or
present on a principle, `partial` with no `built_note`, a `binds` glob
matching no path in the repository, a `detail` path that does not exist,
and `superseded` on a record nothing supersedes or `accepted` on one
something does. It is not committed; the checker is `F066`'s.

Checked by hand, because no gate can:

- **Every deleted line in the diff.** Filtering the deletions down to
  what is not a header bullet or a re-added H1 leaves exactly four
  intentional prose edits and the `derives:` blocks. No body bullet was
  eaten in ADR-0008, ADR-0022 or ADR-0028, which was the risk.
- **Every `preference` claim** — 13 of them, across 12 records — read
  against "is this one you would want to be asked about". Product calls
  (the 90-day threshold, no escrow, history as a requirement, never
  losing a side of a fork), not engineering conclusions.
- **Every `empirical` claim** names what was measured or observed: ~1.5 KB
  and ~43 KB per note, ~590 ms for Argon2id, 0.7.0 three years stale,
  five feature tables read by the queue, a package cycle in `auth/`.
- **The widest `binds` globs.** Two records bind a whole component tree —
  ADR-0001 and ADR-0025, both of which genuinely govern one — and the
  rest name a slice, a file or a document.

## Documentation

`doc/adr/00-RULES.md` is where the long-lived knowledge landed: it is the
file a future agent reads before writing a decision down. `CLAUDE.md`
keeps two pointers, `doc/adr/README.md` and `doc/principles/README.md`
point at the schema and the vocabulary, and `task-execute` now sends a
decision that outlives its task here rather than into a task description.

Deliberately left alone:

```yaml
doc/architecture.md and the component docs:
  "no decision changed, only its form. CLAUDE.md's same-pass rule is
   about a changed decision."
doc/design-notes/2026-08-17-agent-workflow.md:
  "dated, and it stands. The departure from its no-backfill line is
   recorded in doc/adr/00-RULES.md, pointing back at it."
the ADR index table:
  "hand-kept, as it was. Rewriting it is F066's, which generates it."
README.md at the repository root:
  "it indexes what a reader of the project needs; a schema and a rules
   file are maintainer-facing and are reached from the ADR index."
F066's and F067's descriptions:
  "they say '32 records' too, and they are other tasks."
```

## Follow-up

```yaml
revised_is_header_only:
  "Seven records list revision dates in frontmatter because their header
   did; seventeen more have dated ## Revisions entries and no `revised:`.
   Harvesting them duplicates a list that is already two screens below,
   in a field nothing reads yet; worth doing only if `cairn adr` grows a
   query that wants the axis."

three_derives_from_edges_not_written:
  "ADR-0002, ADR-0011 and ADR-0024 rest on ADR-0001 in substance. Each
   would need reasoning written to carry the edge, so each is a decision
   for the maintainer rather than for a migration."

principles_have_no_edges:
  "P003 says a guard is P001 applied to instructions, and P004 and P001
   call each other 'the same argument'. Those are refines edges the
   sentence rule would allow; the plan's step 3 asked only for the schema,
   so none was added."

the_index_table_is_hand_kept:
  "Every fact in it now exists in frontmatter. Until F066 generates it,
   adding a record means editing two files."

no_record_binds_the_backend_docs:
  "`binds` names code and normative documents; the component architecture
   docs are mostly reached through `detail`. Whether F069's `cairn
   context` wants them in `binds` is its question to answer."
```

## Friction

```yaml
the_gate_glob_predates_this_task:
  "The plan's own frontmatter check is `for f in doc/adr/0*.md`, which
   matches the doc/adr/00-RULES.md the same plan asks for and reports it
   as missing frontmatter. Run with `[0-9][0-9][0-9][0-9]-*.md`. F066
   will write this glob into a command."

three_passes_over_31_files_versus_one_write:
  "The checklist separates the mechanical migration, the judgement half
   and derives_from into three passes, which is right about attention and
   expensive as three edits per file. Each pass ran as a reading over the
   whole corpus and the file was written once; 93 edits would each have
   been a chance to eat a line."

built_had_no_honest_value_for_a_superseded_record:
  "`built` is required on decisions and ADR-0017 is superseded. Neither
   full nor none is true of it. `partial` plus a note works, but the
   schema does not say what the field means once a decision no longer
   stands."

modify_another_task_needed_an_exception_before_it_could_be_kept:
  "The plan authorises eleven `derives_from` fields on other tasks, five
   of them archived, against task-execute's `never: modify another task`.
   The line now carries its qualifier — but the plan was written before
   the line could permit it, so the two disagreed while the work ran."
```
