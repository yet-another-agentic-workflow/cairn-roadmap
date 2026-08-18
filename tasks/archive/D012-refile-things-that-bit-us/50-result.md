# Result — Re-file the traps beside what they are about

## Commit

```text
doc(meta): re-file the traps beside what they are about

The three "things that bit us" pages were loaded by every agent and
needed by almost none: 47 bullets in one place, found only by opening
the file. Each one now sits on the page its subject already has, under
a heading that states the claim and a trap: block naming the code it is
about, so bin/cairn context <path> hands a reader the traps aimed at
the file they are changing.

Two bullets are dropped because ADR-0010 and ADR-0020 already hold
them, one splits in two, and one merges into prose that argued it
already. The three pages are deleted and the concept retires with
them — there is no global file left to fall back on, which is what the
routing rule in instructions.md, task-execute.md and both CLAUDE.md
files now say.

Closes D012
```

## Summary

`F069` shipped the trap format and `F070` made it a failing check; both
had nothing to read. This task is the content: 47 traps written into 17
architecture pages, the three collection pages deleted, and every
document that described them corrected.

A reviewer deciding where to look:

```yaml
the traps themselves:  17 architecture pages, +877/-474 lines overall
the judgement calls:   40-log.md — four rows of the routing table changed
the concept retiring:  CLAUDE.md, backend/CLAUDE.md, instructions.md,
                       task-execute.md, traps/schema.yml, three indexes
the corrected claims:  bin/doc/context.md, bin/doc/arch.md — both said
                       the corpus was empty
```

## Changes

**The three pages are gone.** `doc/architecture/things-that-bit-us.md`
(4 bullets), `backend/doc/architecture/things-that-bit-us.md` (9) and
`frontend/doc/architecture/things-that-bit-us.md` (34).

**47 traps, on 17 pages.**

| Page | Traps |
|---|---|
| `frontend/doc/architecture/testing.md` | 10 |
| `frontend/doc/architecture/editor-screen.md` | 7 |
| `frontend/doc/architecture/persistence.md` | 4 |
| `backend/doc/architecture/api.md` | 3 |
| `backend/doc/architecture/conventions.md` | 3 |
| `backend/doc/architecture/persistence.md` | 3 |
| `frontend/doc/architecture/editor.md`, `labels.md`, `layers.md`, `notes-list.md`, `outbox.md`, `sync-engine.md` | 2 each |
| `frontend/doc/architecture/keys.md`, `backend/doc/architecture/testing.md`, `doc/architecture/account-records.md`, `deletion.md`, `wire-contract.md` | 1 each |

**Two bullets did not become traps.** `F13` (Argon2id's `p`) is dropped:
ADR-0020 §"the benchmark harness" holds the parameters, the spawned
lanes, the `flutter_test` hang, web's missing `Isolate.spawn` and the
general lesson. `F1` (the AGP floor) was routed as a drop and moved
instead — ADR-0010 decides *that* toolchains are pinned and never says
which, so the `device_info_plus` floor that fixes AGP 8.3.2 / Gradle 8.4
/ Flutter 3.32.0 is now a trap on `layers.md`. `R2` (`bigserial`) merged
into `backend/doc/architecture/persistence.md`, whose §"Five details"
argued it already; `F18` split in two.

**Nine cross-file links became same-page references.** Seven from the
plan's count (`editor-screen.md` ×5, `testing.md` ×2) are now `#anchor`
links, each verified against `_anchor()` in `bin/cairn_lib/arch/traps.py`.
Eight more sat inside moved prose, pointing at the page the bullet was
landing on; those became plain references or were dropped.

**The concept retires in eight places.** The three architecture index
rows are gone — the root index already carries a trap-format row, and
the two component indexes gained a paragraph naming where their traps
now live. `CLAUDE.md` §"Document the surprise" and `backend/CLAUDE.md`
§"Things that will trip you up" describe the format and
`bin/cairn context` instead of a file. `doc/roadmap/instructions.md` and
`doc/roadmap/skills/task-execute.md` carry the corrected routing rule
(**AC-5**): beside its subject, as a heading plus a `trap:` block, with
no global file to fall back on and the binding on the code rather than
the page. `doc/architecture/traps/schema.yml` loses the "the entries
land with `D012`" paragraph and its `placement` fallback.

**Two reference pages stated an empty corpus.** `bin/doc/context.md`
said every trap answers `none bind this path`; `bin/doc/arch.md` said
the group reports nothing because none had been written. Both now
describe the corpus that exists, without a count that would go stale on
the next task.

## Tests

No Dart or Kotlin changed, so neither suite is in this task's gate. What
ran:

```yaml
bin/cairn arch check:  no findings   # every block parses, is headed,
                                     # binds a tracked path, is placed
bin/cairn task check:  no findings
bin/cairn adr check:   no findings
```

```yaml
trap blocks outside tasks/:  48       # 47 traps + the quoted example in
                                      # bin/doc/context.md; the gate says
                                      # 47 because it assumed 46 traps
things-that-bit-us references:  none outside tasks/ and design-notes/
D012 references:  one — the v0 milestone's membership row, which
                  task-execute forbids editing
git ls-files | grep things-that-bit-us:  this task's own directory only
```

The three `bin/cairn context` queries the gate names all answer:

```text
frontend/lib/notes/presentation/note_editor/note_editor_screen.dart  6 traps
frontend/test/notes                                                  7 traps
backend/src/main/kotlin/com/keepclone/backend/server                 4 traps
```

Anchors: the seven rewired links were checked programmatically against
`_anchor()` — all seven resolve to a heading on their own page.

## Documentation

This task *is* documentation; the list is under Changes. What was
deliberately left alone:

* **`doc/roadmap/tasks/archive/`** — twelve archived tasks name the
  deleted pages in logs, plans and results. Those were true when
  written.
* **`doc/design-notes/2026-08-17-agent-workflow.md`** — the note this
  task came from. A design note is not kept current.
* **`doc/roadmap/milestones/v0-workflow-and-tooling/meta.yml`** — a
  milestone's `meta.yml` is not `task-execute`'s to edit.
* **`bin/cairn_lib/`** — the boundary. Nothing in the format needed
  changing to express 47 traps.
* **ADR-0010 and ADR-0020** — neither was edited to absorb a dropped
  bullet.

## Follow-up

* **`layers.md` is carrying the client's build traps because no page
  owns the build.** `lib/_gen/` and the AGP floor are both there, and
  "Layers and modules" is not what either is about. A short
  `frontend/doc/architecture/build.md` would be the honest home.
* **`frontend/doc/architecture/testing.md` is now 10 traps long.** The
  page's two rules still open it and the traps are the detail below,
  which is what its links already promised — but it is the page most
  likely to want splitting next.
* **A trap has no way to say it is retired.** `R1` is kept on
  `wire-contract.md` under `traps/schema.yml`'s carve-out, with the
  ADR-0012 sentence in its prose. That works, and it is the only
  mechanism there is.

## Friction

* **The gate's greps cannot pass as written**, in three separate ways —
  the task directory's own name, the milestone membership row, and
  `grep -v "^./..."` filters that match nothing because the shell here
  resolves `grep` to `ugrep`, which prints paths without the `./` prefix.
  A gate whose failure mode is "everything matches" reads as a
  catastrophe for a minute before it reads as a filter bug. `40-log.md`
  has the detail.
* **The routing table settled placement but not heading level.** It says
  H3 for every `editor-screen.md` entry while naming `###` sections as
  the destination for three of them; H4 is the only level that nests. A
  table that decides placement is worth one more column.
* **Re-wrapping is invisible work with a real cost.** Turning a bold
  lead into a heading re-flows the paragraph under it, and a doc diff
  that should be four lines becomes forty. The word-diff is the only way
  to review it.
* **The plan's own risk table did the work the routing table could
  not.** Two of the four deviations were caught by it — the R2-shaped
  duplicate and F1's missing sentence in ADR-0010 — not by reading the
  table. A verdict of `drop` next to a risk row saying "check whether
  this really is a drop" is a decision that had not been made yet.
