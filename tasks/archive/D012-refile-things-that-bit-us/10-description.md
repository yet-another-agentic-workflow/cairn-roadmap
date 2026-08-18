# Re-file the traps beside what they are about

# Abstract

A single "things that bit us" file is loaded by every agent and relevant to
almost none of them.

# Context

The convention works — tasks do write into these files, and they do get
read. It does not scale: as entries accumulate, every agent pays for all of
them to benefit from one, and the ones that matter get harder to find, not
easier.

`instructions.md` now carries the routing rule and the filter. What it
cannot do is apply them to what is already written, or make a trap findable
by anything other than reading the file it is in.

The filter is deliberately narrow: *would someone who does not know this
write wrong code?* Of three findings recorded during `F056`, one passes
clearly — `AppBar` applies `surfaceTint` at elevation 3, so a shared colour
role is not a shared colour — one passes marginally, and one is evidence
for a decision rather than a trap.

Applying both rules to all 47 existing entries during preparation gave an
answer the task did not assume: **every entry has a subject page.** Two are
duplicates of a decision already recorded, one splits in two, and the other
45 land on sixteen existing architecture pages. Nothing is left that
belongs to no page, so the three global files — and the "cross-cutting
trap" fallback they existed for — go with them. `30-plan.md` carries the
verdict for each entry.

# Goal

Traps sit beside their subject, carry a binding, and surface through
`cairn context` rather than through a hopeful read.

# Acceptance Criteria

- Each existing entry is either moved beside its subject, promoted to a
  decision, or dropped — with the filter applied and the judgement stated.
- The three "things that bit us" pages are deleted, and every place that
  described one — the three architecture indexes, `CLAUDE.md`,
  `backend/CLAUDE.md`, `traps/schema.yml` — says what replaced them.
- Each trap carries `binds:` path globs, so `cairn context` surfaces it.
- Every reference page that states the corpus is empty — `bin/doc/arch.md`,
  `bin/doc/context.md` — is corrected.
- The routing rule in `instructions.md` is checked against the result and
  corrected if the practice diverged from it.

# Evidence

The maintainer on 2026-08-17: *"wenn solche details alle in things that bit
us stehen, dann ist das noise, weil die meisten agenten das nicht brauchen
werden."* The existing indexes describe the global file as *"Cross-cutting
traps worth knowing before you repeat one."*
