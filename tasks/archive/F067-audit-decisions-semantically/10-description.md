# Audit the decisions for contradictions, and remember the verdicts

# Abstract

`adr check` proves the graph is well-formed. Nothing asks whether the
decisions actually agree with each other.

# Context

The maintainer's framing: `fvm flutter test` is to code what this would be
to decisions — a suite that says whether the body of settled decisions is
still coherent. The deterministic half is `F066`'s `check`. This is the
half that needs meaning, and therefore a model.

Judging meaning is not something a command can do, so the work splits at
the seam this repository already uses for friction: **`cairn adr audit`
says what has to be judged and what already was, and a skill does the
judging** ([P001](../../principles/P001-tool-narrows-agent-argues.md)).
The verdicts go in a ledger beside the records, so an unchanged record is
not re-argued and a dismissal does not come back every pass.

The original sketch had the command narrow to *suspect pairs* — records
sharing a `binds` glob or an `area` with no edge between them. Measured
against keepclone's real corpus on 2026-08-19, that heuristic does not
earn its place yet:

```yaml
records:              31 decisions, 465 pairs
same area, no edge:  178      # 18 of 31 records are 'system'; it does not narrow
binds overlap:        81
full prose:      ~55k tokens  # the whole corpus fits one read
```

More decisively, `binds` and the edges were added after most of the
records were written, so a filter built on them is built on the least
trustworthy field in the corpus — and the gaps in it are themselves worth
finding. So the first version reads everything, and the ledger records
`scope: all` as the selection it used. A narrower scope is a later change
to one field, not a redesign.

# Goal

An occasional deep pass that finds where the decisions disagree, that
does not re-reason over what has not changed, and that leaves the
metadata better than it found it.

# Acceptance Criteria

- `cairn adr audit` reports, deterministically and without a model: every
  record it would hand over, the standing verdicts, which of those have
  gone **stale** because a record they name has changed, and which records
  no pass has read. It takes `--json` like every command in the group.
- A verdict is keyed by the records it names and the content hash each of
  them had when it was judged. A verdict whose records are unchanged is
  current; any change to one makes it stale. This is what "remember" means
  here, and it holds for a dismissal as much as for a finding.
- The ledger is `audit-ledger.yml` beside the records, tracked in the
  repository whose decisions it judges. Its shape is written once, in
  `doc/adr/00-RULES.md`, beside the record format.
- **No command in the `adr` group writes.** cairn reads the ledger; the
  skill writes it. `doc/reference/adr.md` says "not a cache" today and is
  amended to say which half of that survives.
- A skill, `skills/adr-audit.md`, is the pass: it reads what `audit` hands
  over, judges it, and separates a **contradiction** from a **tension**
  worth a human look from a **metadata gap** — naming the claims involved,
  not the records as a whole.
- The skill may add a missing `binds` glob or a missing edge, and only
  after the maintainer approves it. It never edits a title, a claim, an
  alternative, a status or a record's prose: changing what a decision says
  is a decision, and that is the maintainer's.
- Each pass records what it cost — how many records it read, and the wall
  clock — in the ledger, so "run it often" is a decision with a price on
  it rather than a feeling.

# Evidence

Requested by the maintainer on 2026-08-17: *"'adr check' … soll eher die
semantische konsistenz prüfen"*, framed explicitly as the test suite for
decisions. The shape was settled with the maintainer on 2026-08-19,
against the measurement above.
