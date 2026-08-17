# Log

## The plan's three passes became three readings and one write per file

`30-plan.md` §Task Checklist separates the mechanical migration (step 4)
from the judgement half (step 5) and from `derives_from` (step 6), because
the three want different attention. They still do — but each pass ran over
the whole corpus as a *reading*, and the file was written once with the
frontmatter complete. Editing 31 files three times produces the same
result through 93 edits, each of which can eat a line.

The gate ran between the readings rather than only at the end, which is
what the plan's risk table actually asked for.

## `revised:` carries what the header carried, and nothing more

The mapping table maps `Decided: D (revised D2, D3)` onto `decided` +
`revised`. Seven ADRs carry that parenthetical; seventeen more have dated
`## Revisions` entries their header never listed — ADR-0001 has one,
ADR-0018 has eight.

Harvesting those into `revised:` was rejected. It would duplicate a dated
list that already exists two screens below, in a field nothing has asked
for yet, and put it in two places to keep in step — which is what P002 is
about. What the frontmatter needs to be true about is `decided`, and that
is exact. Left as follow-up in case `cairn adr` ever wants the axis.

## `## Relations` sits before `## Revisions`, not at the end of the file

The plan says "at the end of the body". Taken literally that puts the
relation nuance below a dated revision log which on ADR-0018 is 260 lines
long, where nobody reads it. It goes at the end of the record's own
argument instead — after "Cost accepted" / "To change", before the
revisions. Six records have one: ADR-0026, 0027, 0028, 0029, 0030, 0031.

## ADR-0017's `built:` had no honest single value

`built` is required on decisions and the field means "does the code do
this". ADR-0017 was superseded within the day, and its own blockquote
splits it: the local label model shipped and survives, the deferred sync
question was answered by ADR-0018 rather than by this record. `partial`
plus a `built_note` saying which half is the only reading that is not
false. `full` would claim the deferral shipped; `none` would deny the
labels table exists.

## Two backfill candidates earned an edge; one argues the opposite

`derives_from: [ADR-0001]` ended up on four records. ADR-0016 and ADR-0019
already cite ADR-0001 and were edges the moment the field existed.

ADR-0005 and ADR-0012 each already carried a sentence stating the property
— *"the server stores it without opening it"*, *"the server still never
looks inside"* — so what was added is a link inside that sentence, not a
sentence. Nothing new is claimed.

The other three were left out:

```yaml
ADR-0002: "argues the opposite. 'The two questions are independent; see
           ADR-0005' is the record refusing this edge in its own words."
ADR-0011: "settled by bandwidth and retained history, in its own §Why.
           Server blindness appears once, as a secondary 'against that'
           about a discriminator column."
ADR-0024: "argues from the cursor being forward-only. Nothing in it turns
           on what the server can read."
```

Each would have needed a sentence written to carry the edge, which is the
failure the design note warned about.

## The sentence rule was applied to `derives_from` only

The criterion — an edge exists only where a sentence in the record shows it
— reads as a rule about all four edges, and it is a *necessary* condition
rather than a sufficient one. Applied as a sufficient one it would produce
roughly a hundred edges: every body cites its neighbours, so ADR-0006 would
gain `depends_on: [ADR-0002]`, ADR-0013 four more, and so on.

So `refines`, `depends_on` and `supersedes` come from the header block that
was already curated, plus the one reverse edge moved from ADR-0012 onto
ADR-0028. `derives_from` is the field the pass added, and it is the one the
rule gates.

## The gate's frontmatter glob predates the rules file this task adds

`for f in doc/adr/0*.md` now matches `doc/adr/00-RULES.md`, which has no
frontmatter and should not. The gate was run with
`doc/adr/[0-9][0-9][0-9][0-9]-*.md`, which is what it meant. Worth knowing
before `F066` writes the same glob into a command.
