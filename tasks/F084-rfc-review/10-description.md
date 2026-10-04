# Review an RFC from the project's perspectives before it reaches the maintainer

# Abstract

When a lead is unsure, it has two ways out today: decide alone, or ask
the maintainer. In four reported sessions every "for the maintainer"
from a reviewer became the lead's own decision. A review of the RFC by
a fresh agent, from perspectives the project writes down, gives a third
way: the maintainer sees only what two independent agents could not
settle.

# Context

Designed in `cairn: doc/design-notes/2026-10-04-agency-and-evidence.md`. In short:

```yaml
perspective: a short file in the project saying what that perspective
             cares about: user, engineering, cost (the cost of delay
             too), vision. It changes only through an RFC the
             maintainer reviews
signals:     a vocabulary, one line each: users affected, hard to undo,
             wide scope, a written rule broken, direction. Indicators
             for the lead's judgement, not rules
review:      one fresh agent per RFC reads the RFC and the files of the
             perspectives chosen for it, and writes one reviewer row
             each (kind: agent). One agent per perspective stays
             possible later without changing the record
escalation:  reviewers who cannot agree: the lead adds the maintainer
             as a required reviewer
```

The same model under several instruction files is less independent than
it looks, which is why this starts with one agent. Whether reviews stay
is decided by a count, not by an opinion.

Decided in preparation, as defaults open to veto (`30-plan.md`):
perspective files are `doc/perspectives/<name>.md` in the project
repository; the lead names an RFC's perspectives by adding pending agent
rows, and the review agent fills them through `roady rfc review`, which
never writes a human's row; the count is `roady rfc outcomes`. No
perspective file is written for cairn itself: a project's first set
comes through an RFC the maintainer reviews.

# Goal

A lead that decides something with a signal present has its reasoning
checked by an agent that did not write it, cheaply, and the maintainer
is asked only when that check fails or a required human review is due.

# Acceptance Criteria

- A skill `rfc-review` says how one agent reviews an RFC from the
  perspectives named in it; only that agent loads it.
- The store or project holds the vocabulary of signals and of
  perspectives where the checker (F083) reads them, and the fixture
  project carries example perspective files.
- A command counts, across the RFCs, how often a review changed the
  outcome (a reject, or an answer that differs from the
  recommendation), for the workflow retro.
- The reference page says where a project puts its perspective files
  and how one is changed.
- Added on the maintainer's decision of 2026-10-04: a human's reviewer
  row says who recorded it; a command of its own writes a human's
  verdict; one command lists every verdict recorded in a human's name;
  the reference says this is a trace and not a lock.

# Evidence

- `cairn: doc/design-notes/2026-10-04-agency-and-evidence/`: in all four
  lead sessions, reviewers' "for the maintainer" was decided by the
  lead (3, 4, 3 and 5 cases); no reviewer ever reported its confidence.
