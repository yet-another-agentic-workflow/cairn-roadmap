# Plan

## Analysis

**What the records look like today.** 31 ADRs (`doc/adr/0001…0031.md`; the
"32" in this task, in P004 and in the design note counts `README.md` and is
wrong) and 4 principles. Every ADR opens with an H1 and a bullet block:

```markdown
# ADR-0030: A version arriving under a live editor is held, not applied

- **Status:** Accepted, built
- **Decided:** 2026-08-12
- **Refines:** [ADR-0027](...) (settles what its §5 left open), [ADR-0016](...)
- **Depends on:** [ADR-0028](...), [ADR-0011](...)
- **Mirrors:** [ADR-0024](...), for a different reason — see the cost below
- **Detail:** [`doc/architecture.md`](../architecture.md), ...
```

Eight relation words are in use across the corpus: `Refines`, `Refined by`
(ADR-0012 — a reverse edge), `Depends on`, `Supersedes`, `Revises`
(ADR-0019), `Mirrors` (ADR-0028, ADR-0030), `Constrains` (ADR-0031),
`Relates to` (ADR-0029). Plus `Detail:` on most and `Implementation:` on
ADR-0015.

`Status` conflates two facts — whether the decision stands, and whether the
code does it yet — with a trailing clause for the deferred part. `Decided`
carries revision dates in parentheses. `Area` lives only in the index
table, not in the record.

**What the target format already is.** P001–P004 were written in it
deliberately, before the schema, and are the reference. They carry `id`,
`kind`, `title`, `area`, `status`, `decided`, `rationale[]`,
`alternatives[]`, `binds[]` — and `derives:`, which is a reverse edge and
is the one thing about them that has to change.

**Who consumes this.** `F066` (`cairn adr for|graph|rests-on|check`),
`F069` (`cairn context <path>`), `F067` (semantic audit). None exist yet.
This task produces data and rules only; every command is F066's.

**Where the rules live today.** `CLAUDE.md` § "Decisions (ADRs)" holds the
four editing rules. `doc/adr/README.md` explains `Area` and `Status` in
prose. `doc/design-notes/00-RULES.md` is the model for the rules file this
task adds — and, by its own §Afterwards, is not to be edited to stay
current.

---

## Implementation Strategy

### The record shape

One markdown file per record, frontmatter at the top, prose body unchanged
below. A record may have a **sibling directory of the same name** for
detail and evidence; it holds no metadata, it is optional, and none is
created by this task.

```yaml
id:           ADR-0030 | P004              # required
kind:         decision | principle         # required
title:        string                       # required
area:         a value from doc/areas.yml   # required
status:       accepted | superseded        # required
built:        full | partial | none        # required on decisions only
built_note:   string                       # optional; names the missing part
decided:      YYYY-MM-DD                   # required
revised:      [YYYY-MM-DD, ...]            # optional
rationale:    [{id, kind, claim, evidence?, owner?}]   # required, >= 1
alternatives: [{name, rejected_because}]   # required, may be empty
refines:      [record id]                  # optional
depends_on:   [record id]                  # optional
supersedes:   [record id]                  # optional
derives_from: [record id]                  # optional
binds:        [path glob]                  # required
detail:       [repo-relative doc path]     # optional
```

`status` and `built` are split because they are orthogonal, and a single
enum would need ~20 values that nothing can filter. `superseded` names no
successor — that is the reverse of `supersedes` and is computed.

### Migrating the header block

Mechanical, one record at a time. The header bullet block is deleted; every
fact in it lands in frontmatter.

| Header today | Becomes |
| --- | --- |
| `Status: Accepted, built` | `status: accepted`, `built: full` |
| `Status: Accepted, not built` | `status: accepted`, `built: none` |
| `Status: Accepted, partly built; <clause>` | `built: partial`, `built_note` |
| `Status: Accepted, built; <clause>` | `built: partial` + note if the clause names an unbuilt part (0016, 0020, 0021); `full` + note if it only qualifies scope (0022) |
| `Status: Superseded by ADR-00NN` | `status: superseded`; the edge is written on the successor only |
| `Decided: D (revised D2, D3)` | `decided: D`, `revised: [D2, D3]` |
| `Refines:` | `refines:` |
| `Depends on:` | `depends_on:` |
| `Supersedes:` | `supersedes:` |
| `Refined by:` (0012 → 0028) | deleted; add `ADR-0012` to **ADR-0028**'s `refines` |
| `Mirrors:` (0028, 0030 → 0024) | `refines` |
| `Constrains:` (0031 → 0015) | `refines` |
| `Revises:` (0019 → 0003, 0004) | `refines` |
| `Relates to:` (0029 → 0018) | `depends_on` — 0018 reserved the header 0029 uses |
| `Detail:` | `detail:` |
| `Implementation:` (0015) | `binds` |

`refines` is wide on purpose: it means *this record adds reasoning that has
to be read together with the other one*, whatever the shape of the addition
— mirroring, constraining, widening, revising. The shape that was in the
relation word is not lost, it moves into the body (below).

### Where the nuance goes

Several header bullets carry a clause the four edges cannot hold:
*"settles what its §5 left open"*, *"mirrors it, for a different reason —
see the cost below"*, *"the editor keeps the document, so a card's preview
is a stored string"*. Edges stay bare ids; the clause becomes a short
`## Relations` paragraph at the end of the body:

```markdown
## Relations

Refines ADR-0027 by settling what its §5 left open, and ADR-0016 by naming
the window deferred assembly opens. It mirrors ADR-0024 for a different
reason — see the cost above.
```

Only records whose header actually carried a clause get one. A record whose
header was bare ids gains nothing.

### `rationale[]` — the part that is judgement

Each record's own argument, broken into 2–5 claims. Each is a claim the
record already makes; none is invented. The `kind` decides agent authority,
so it is the field to get right:

```yaml
logical:    follows from another decision, or from the structure of the
            problem — no measurement would change it
empirical:  rests on a measurement, an observation of this code, or a
            framework's actual behaviour. Add `evidence:` where a
            document or file shows it
preference: rests on taste, product judgement or the maintainer's call.
            Add `owner: user`
```

If an ADR argues one thing, record one claim. A record with five bland
claims is worse than one with two sharp ones.

### `binds[]`

Repo-relative globs for what the record governs — the code it constrains
and the documents that describe it normatively. Sources, in order: paths
the body names, the `Detail` links, the slice the decision is about.

```yaml
prefer:  frontend/lib/notes/**        # a directory that will still exist
avoid:   frontend/**                  # matches everything, narrows nothing
never:   a glob that matches no path today
```

### `derives_from[]` — the sentence rule

An edge exists **only where a sentence in the record shows it**. The
sentence may already be in the body, or be written in the same pass, and it
may only state a relationship the record already argues. An edge that would
need new reasoning is left out and reported in Follow-up.

Known candidates: ADR-0016 and ADR-0019 already cite ADR-0001 in their
bodies — those two are edges today. ADR-0002, 0005, 0011, 0012 and 0024
rest on ADR-0001 in substance but do not cite it; each gets an edge only if
one sentence, drawn from what that ADR already argues, carries it.

**No ADR gets a `derives_from` to a principle.** All 31 predate P001–P004
by weeks; an edge there would be invented history.

### The principles, and `derives:`

P001–P004 come onto the final schema (`built` is decision-only and is not
added). Their `derives:` field is a reverse edge and goes. The forward
edge moves onto the tasks it names — the end that actually changes:

```yaml
P001 → T021, F061, F066, F069, F070
P002 → F059, F060, D012
P003 → T021, F064
P004 → F065, F068
```

Each of those tasks gains `derives_from: [P00N]` in its `00-meta.yml`
(T021 gets both P001 and P003), and `doc/roadmap/schema.yml` plus
`doc/roadmap/task-meta.schema.json` gain the optional field. The JSON
schema has `additionalProperties: false`, so the field must be added there
or every one of those metas turns red in an editor.

Five of those tasks are `done` and sit in the archive. Adding one
declarative field to a finished task's metadata is not a rewrite of its
history, but it does collide with `task-execute`'s `never: modify another
task` — so that line gains a qualifier naming the plan as the only thing
that may authorise it.

### The rules file

`doc/adr/00-RULES.md`, modelled on `doc/design-notes/00-RULES.md`. It
carries the four rules currently in `CLAUDE.md` (never change one in
isolation; argue it before writing it down; superseding is bi-directional
in prose; update the architecture docs in the same pass), plus what this
task settles: the record shape, the four edges and why there are four, the
no-reverse-edge rule and where the reverse is computed (`F066`), the
sentence rule for edges, and the rule for adding an `area`.

It names the 2026-08-17 design note as the thing it departs from on
backfilling, and says why: the note's objection was auditability, and a
required sentence answers it. The note itself is **not edited** — by its
own rules it records what was thought on that date.

`CLAUDE.md` keeps a pointer and nothing else.

### Shapes rejected on the way

```yaml
directory per record:   32 directories for an evidence need that does not
                        exist; P004's own step 4 says storage moves last
eight typed edges:      relates_to is a junk drawer, revises overlaps
                        refines — two edges nobody applies consistently
edges with notes:       the note belongs to the reader, not the filter; a
                        union type in every consumer for prose
ADR-0001 to a principle: it has a rejected alternative and a concrete rule.
                        What made it look like a frame was that nothing
                        could express what rests on it — the edges now can
committing the checker:  that is F066's `cairn adr check`
```

---

## Files to Modify

| File | Why |
| --- | --- |
| `doc/areas.yml` | **new** — the `area` vocabulary: each value with its definition and its `projection: system \| process`, plus the rule that only the maintainer adds one |
| `doc/adr/schema.yml` | **new** — the record schema above, for both kinds, prose descriptions per field as `doc/roadmap/schema.yml` does |
| `doc/adr/00-RULES.md` | **new** — the rules that govern the directory |
| `doc/adr/0001…0031.md` | 31 records: frontmatter added, header block deleted, `## Relations` where nuance existed, at most one sentence per new edge |
| `doc/adr/README.md` | point at the schema and the rules; say the table is hand-kept until F066 generates it |
| `doc/principles/P001…P004.md` | onto the final schema; `derives:` removed |
| `doc/principles/README.md` | "The record format" points at the schema; drop "arrives with task F065" |
| `doc/roadmap/schema.yml` | `derives_from` as an optional task field |
| `doc/roadmap/task-meta.schema.json` | the same field, or the metas below fail validation |
| `00-meta.yml` of T021, F059, F060, F061, F064, F065, F066, F068, F069, F070, D012 | `derives_from`, and nothing else |
| `doc/roadmap/skills/task-execute.md` | the `adr:` destination names the record shape and the rules file; `never: modify another task` gains its qualifier |
| `CLAUDE.md` | § "Decisions (ADRs)" shrinks to a pointer |

---

## Task Checklist

1. Write `doc/areas.yml` from the seven values in use (system, auth,
   encryption, client, backend, build, process), each with a definition and
   a projection.
2. Write `doc/adr/schema.yml`.
3. Bring P001–P004 onto it; drop `derives:`. Four records, and the format
   is proven before 31 more depend on it.
4. Migrate the 31 ADRs, header block → frontmatter, using the mapping
   table. `area` comes from the index's Area column, lowercased.
5. Second pass over the same 31 for `rationale[]` and `binds[]` — the
   judgement half, separated from the mechanical one on purpose.
6. Third pass for `derives_from`, sentence rule enforced. Add `ADR-0012`
   to ADR-0028's `refines` (the deleted reverse edge).
7. Add `## Relations` where a header clause carried nuance.
8. `derives_from` onto the 11 task metas; add the field to
   `doc/roadmap/schema.yml` and `doc/roadmap/task-meta.schema.json` first.
9. Write `doc/adr/00-RULES.md`; strip `CLAUDE.md` to a pointer; update both
   index READMEs.
10. Update `task-execute.md`.
11. Correct the "32 records" count to 31 in the records this task already
    edits (P004's r2 claim, this task's own description).
12. Run the done gate.

---

## Boundaries

```yaml
no_decision_changes:
  "The migration changes the form of the records, never their content. No
   status moves off `accepted`, no reasoning is rewritten, no ADR is
   renumbered, renamed, moved or deleted. ADR-0001 stays ADR-0001 and stays
   a decision."

prose_bodies_are_intact:
  "Three edits are permitted to a body and no others: delete the header
   bullet block, add one `## Relations` paragraph, add at most one sentence
   per new `derives_from` edge. Bodies contain bold bullets that look like
   header bullets — ADR-0008's revision note, ADR-0022's `A module builds
   its own parts`, ADR-0028's `A fork.` / `A permanent rejection.` Only the
   block between the H1 and the first paragraph is the header."

no_reverse_edges:
  "`refined_by`, `superseded_by`, `derives` and any other inverse never
   appear as data. F066 computes them. `status: superseded` names nobody."

no_tooling:
  "No command, no validator, no script under `bin/`. `cairn adr check` is
   F066's whole reason to exist. The gate's checker lives in the scratchpad
   and is not committed."

no_architecture_edits:
  "`doc/architecture.md` and the component architecture docs are not
   touched. CLAUDE.md's rule to update them in the same pass applies to a
   changed decision, and none changes here."

no_other_tasks:
  "The 11 task metas listed above, and only those, and only the
   `derives_from` field in them. No status, no scores, no description."

design_note_untouched:
  "`doc/design-notes/2026-08-17-agent-workflow.md` is dated and stands. The
   departure from its no-backfill line is recorded in `doc/adr/00-RULES.md`,
   pointing back at it."

no_new_area_values:
  "Seven values exist. If a record fits none, take the closest and say so
   in `50-result.md` — an agent proposes a value, it never adds one."
```

---

## Definition of done

No code changes, so no Flutter and no Gradle. Run from the repository root.

```sh
# every record starts with frontmatter
for f in doc/adr/0*.md doc/principles/P0*.md; do
  head -1 "$f" | grep -qx -- '---' || echo "no frontmatter: $f"; done   # silent

# no reverse or retired edge survives as data
grep -rnE '^(refined_by|superseded_by|mirrors|constrains|relates_to|revises|derives):' \
  doc/adr doc/principles                                                # nothing

# no prose header block survives
grep -rnE '^- \*\*(Status|Decided|Refines|Refined by|Depends on|Supersedes|Revises|Mirrors|Constrains|Relates to|Detail|Implementation):\*\*' \
  doc/adr doc/principles                                                # nothing

# CLAUDE.md keeps a pointer and nothing else
grep -c 'Never change an ADR in isolation' CLAUDE.md                    # 0
grep -c 'doc/adr/00-RULES.md' CLAUDE.md                                 # >= 1

# the roadmap still parses, and the tree is consistent
bin/cairn task check
bin/cairn roadmap status > /dev/null
python3 -m unittest discover -s bin/tests

# the records themselves — scratchpad script, not committed
python3 "$SCRATCH/check_records.py"                                     # exit 0
```

`check_records.py` parses every record's frontmatter with PyYAML (5.4.1 is
installed) and exits non-zero on any of:

```yaml
- a required field missing, or an unknown field present
- `kind` disagreeing with the directory
- an `area` not in doc/areas.yml
- an edge naming a record that does not exist
- a cycle in refines or depends_on
- a duplicate or missing rationale id, or a kind outside the three
- a `binds` glob matching no path in the repository
- `status: superseded` on a record nothing supersedes, or an accepted
  record that something supersedes
```

---

## Risks

| Risk | What would show it |
| --- | --- |
| A `rationale[].kind` typed wrong silently changes what an agent may do — a `preference` recorded as `logical` invites an agent to re-derive the maintainer's call | Read every `preference` claim: is it one you would want to be asked about? Read every `empirical` claim: does it name what was measured or observed? |
| `derives_from` backfilled behind a sentence written to justify it, which is the failure the design note warned about | Each new sentence must be traceable to reasoning already in that body. If the reviewer cannot find the support, the edge is wrong |
| The header-block deletion eats a body bullet in ADR-0008, 0022 or 0028 | Diff review: no bullet below the first paragraph disappears |
| `binds` globs so wide they narrow nothing, which quietly defeats F066 and F069 | The gate rejects globs matching nothing; read the widest entries by hand |
| Scope drifts into F066 because a checker is useful | Nothing new under `bin/` in the diff |
| 31 records × three passes is long enough to lose consistency between the first and the last | The gate is mechanical and runs over all of them; run it before the second pass finishes, not only at the end |
