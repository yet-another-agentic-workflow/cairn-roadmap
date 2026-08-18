# A diagram-first sparring skill that leaves records behind

# Abstract

The strategic thinking that produces decisions has no artefact, so each
session rebuilds the frame the last one worked out.

# Context

The maintainer thinks in abstraction levels and has a background in UML and
model-based engineering, and the repository contains **zero diagrams**.
That is the widest gap between how they want to work and what the system
produces.

Two things were settled about diagrams on 2026-08-17. They are a **wire
format, not an artefact** — ASCII in the terminal, tagged with the diagram
type, refined by follow-up question rather than stored. And stability, when
the same question is asked repeatedly, comes from the structured substrate
underneath, not from saving pictures: a slice-level diagram read off
`F068`'s registry is the same every time.

UML/P is semantically the right language and has no toolchain here. What
survives without one is naming the language and being consistent inside it:
a class diagram claims structure, an object diagram one sample instance,
and an arrow's shape means something in both. The skill carries a hint at
that discipline, not a specification of it.

The other half is where the session's output goes. This is what closes the
loss the maintainer described: *"die strategischen und taktischen
überlegungen gehen darin verloren"*. A session ends in a typed record, not
in a transcript — and which record it ends in is P002 applied: a frame to
`doc/principles/`, a settled question to `doc/adr/`, the work to the
roadmap, the rest to a design note or nowhere.

Four things were settled on 2026-08-18, so nothing is left for the
executor to pick:

```yaml
where:     doc/roadmap/skills/design-sparring.md — beside the five task
           skills, invoked the same way, though it is not one of them;
           CLAUDE.md's enumeration of that directory is corrected with it
lenses:    one skill, and no lens declared per session — the separation
           is per claim, where it changes who settles it, plus the rule
           that a crossing is named out loud. Whether the two stay one
           skill is already the note's still_open line, answered after
           real sessions, not here
substrate: no generator. The agent reads the slice registry and draws;
           a repeatedly asked diagram earns a command later, the way
           dart_cd was parked
notation:  UML is the default language, because it separates structure
           from behaviour; C4 or a flow diagram where the question asks
           for one. The tag names the language when it is not UML
```

# Goal

One skill for design sparring that opens with a diagram and closes with
records.

# Acceptance Criteria

- The skill exists at `doc/roadmap/skills/design-sparring.md`, in the shape
  the five task skills use: purpose, a `Scope` block of `may`/`must_not`,
  what to read, numbered steps, and what it leaves behind.
- It marks a claim as product or architecture where that changes who
  settles it, and names the crossing when an architecture cost answers a
  product question or a product requirement justifies a structure. It does
  not declare a lens for the session, and does not ask the maintainer to
  classify a question before it is discussed.
- It opens with the current state as a diagram of the affected scope, drawn
  in the terminal and tagged with its language and type.
- It carries one line per diagram kind: the question that kind answers and
  what its lines and arrowheads mean, plus the rule that one arrow shape
  keeps one meaning for the length of a session. A line whose meaning the
  table does not fix follows UML and is named in a clause.
- Options are presented as diagram variants with their costs, two to four
  of them, ending in a recommendation.
- It closes by producing, in one pass: a principle or a decision in
  `F065`'s format, the tasks that follow, and a design note whose
  `Outcome` block links them and lists what stayed open. It points at
  `doc/adr/00-RULES.md`, `doc/design-notes/00-RULES.md` and `task-create`
  for the shapes rather than restating them.
- It states when to escalate rather than decide, derived from the
  `rationale[].kind` of the records it touches.
- Nothing is persisted that the substrate can regenerate. A diagram is not
  saved as an artefact, and mermaid appears only when a shareable one is
  asked for.
- No command and no Python: `bin/**` is untouched, and `doc/toolbox.md`
  gains no row.
- `CLAUDE.md` and `doc/roadmap/00-RULES.md` name the skill, so the
  directory's contents and the pages describing it agree.

# Evidence

`doc/design-notes/2026-08-17-agent-workflow.md`, and the absence of a
single mermaid or PlantUML diagram anywhere in `doc/`, `frontend/doc/` or
`backend/doc/` as of 2026-08-17. The four open points above were put to
the maintainer and answered on 2026-08-18.
