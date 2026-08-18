# Plan — Re-file the traps beside what they are about

# Analysis

The format is finished and empty. `F069` shipped
`doc/architecture/traps/schema.yml`, the markdown walk
(`bin/cairn_lib/arch/traps.py`), the `traps` group in `arch check`
(`bin/cairn_lib/arch/checking.py:519`) and the `traps` section of
`cairn context`. `F070` made drift a failing check. Nothing writes an
entry, so `context` answers `none bind this path` for every query and
`arch check` reports nothing in the group. That is this task's whole
surface: **content, not code.**

What is there today, counted:

```yaml
doc/architecture/things-that-bit-us.md:            4 bullets
frontend/doc/architecture/things-that-bit-us.md:  34 bullets
backend/doc/architecture/things-that-bit-us.md:    9 bullets
total:                                            47
```

Applying the filter — *would someone who does not know this write wrong
code?* — and the placement rule — *beside its subject* — to all 47 gives
a result the task did not anticipate: **every entry has a subject page,
so all three global files empty out.** Two entries are dropped as
duplicates of a decision, one splits in two, and the remaining 45 land on
sixteen existing pages. Nothing is left that belongs to no page, so the
"global file for cross-cutting traps" concept retires with them.

The three pages are also linked from prose, not only from the indexes:
`frontend/doc/architecture/editor-screen.md` links five times and
`frontend/doc/architecture/testing.md` twice. In every one of those seven
cases the trap being pointed at lands **on the page doing the pointing**,
so the cross-file link becomes a same-page anchor.

Two destination pages already carry a trap's content in their own prose:

* `backend/doc/architecture/persistence.md` §"Five details that are load
  bearing" states the `bigserial` argument near-verbatim under
  *Sequence allocation* and *The advisory lock*. That entry is not moved;
  the existing prose is given a heading and a binding.
* `frontend/doc/architecture/editor-screen.md` narrates the *consequence*
  of five keyboard traps while the bullets hold the *mechanism*. Those
  are complementary, not duplicate: the page keeps its argument and gains
  the trap beside it.

# Implementation Strategy

One pass per destination page, not one pass per source file. For each
trap: write the heading as a claim, the fenced `yaml` block with `binds:`,
then the bullet's prose with its lead reworded so the heading is not
repeated in the first sentence. The prose is preserved otherwise —
this is a re-filing, not a rewrite.

**Shapes rejected on the way:**

```yaml
keep the three pages as signposts:
  rejected: >-
    A page holding no entries, describing where entries are not.
    doc/architecture.md would keep a row pointing at nothing.

one trap per file, ADR-shaped:
  rejected: >-
    traps/schema.yml already rejected it by name. It moves the trap
    away from the subject, which is the failure this task repairs.

leave the executor to judge each entry:
  rejected: >-
    47 judgement calls is 47 chances to drift. The table below is the
    judgement, settled with the maintainer on 2026-08-18.

interleave every trap next to the paragraph it belongs to:
  rejected_except_for: editor-screen.md
  why: >-
    Only editor-screen.md has topical H2s that already point at the
    entries. Elsewhere the pages have no section structure to slot
    into, so a trap appends as a new H2.
```

**Heading level.** A trap is an H2 (`## <claim>`) appended to its
destination page, except on `editor-screen.md` and `account-records.md`
and `outbox.md` and `editor.md` and `backend/.../persistence.md`, where
it goes under the named existing section as an H3.

**Anchors.** `context` builds the anchor the way a renderer does:
lowercased, backticks and asterisks dropped, remaining punctuation
dropped, spaces to hyphens. Headings carrying code spans are fine; the
anchor simply loses the backticks.

# The routing table

Every one of the 47 bullets, its verdict, where it goes and what it
binds. `move` means the prose is preserved; `drop` means it is deleted
because a record already holds it. This table is the task — an executor
that follows it has no judgement left to make.

## `doc/architecture/things-that-bit-us.md` (4) — page deleted

| # | Entry | Verdict | Destination | `binds:` |
|---|---|---|---|---|
| R1 | `DateTime.toIso8601String()` omits the offset for local times | move, retired | `doc/architecture/wire-contract.md`, new H2 at the end | `frontend/lib/sync/**`, `backend/src/main/kotlin/com/keepclone/backend/sync/**` |
| R2 | `bigserial` assigns before commit and does not roll back | merge | `backend/doc/architecture/persistence.md` — the bullet is deleted; the existing *Sequence allocation* and *The advisory lock* leads become `###` headings and the second gains the block | `backend/src/main/kotlin/com/keepclone/backend/sync/**`, `backend/src/main/resources/db/migration/**` |
| R3 | A nearby timestamp is not the timestamp | move | `doc/architecture/deletion.md`, new H2 at the end | `frontend/lib/notes/domain/**`, `frontend/lib/notes/data/**` |
| R4 | An unpredictable id is not an anonymous one | move | `doc/architecture/account-records.md`, H3 under `## Settings` | `frontend/lib/settings/domain/**`, `frontend/lib/core/crypto/**` |

R1 is kept rather than dropped on the strength of `traps/schema.yml`'s
own carve-out: *"The one exception is a trap retired by an ADR, and that
sentence belongs in the prose, where the reader who is about to
reintroduce the mistake will read it."* Its prose keeps the
ADR-0012 sentence.

## `backend/doc/architecture/things-that-bit-us.md` (9) — page deleted

| # | Entry | Verdict | Destination | `binds:` |
|---|---|---|---|---|
| B1 | Spring Boot 4 split its starters per technology | move | `backend/doc/architecture/conventions.md`, H2 | `backend/build.gradle.kts` |
| B2 | Boot 4 ships Jackson 3 | move | `backend/doc/architecture/conventions.md`, H2 | `backend/build.gradle.kts`, `backend/src/main/kotlin/com/keepclone/backend/**` |
| B3 | Testcontainers 2.0 renamed its artifacts | move | `backend/doc/architecture/conventions.md`, H2 | `backend/build.gradle.kts`, `backend/src/test/kotlin/com/keepclone/backend/support/**` |
| B4 | `pg_advisory_xact_lock` returns `void` | move | `backend/doc/architecture/persistence.md`, H2 after the five details | `backend/src/main/kotlin/com/keepclone/backend/sync/**` |
| B5 | A servlet filter is outside `@RestControllerAdvice`'s reach | move | `backend/doc/architecture/api.md`, H2 | `backend/src/main/kotlin/com/keepclone/backend/server/**`, `backend/src/main/kotlin/com/keepclone/backend/config/**` |
| B6 | Jackson's `SNAKE_CASE` renames bean properties, not map keys | move | `backend/doc/architecture/api.md`, H2 | `backend/src/main/kotlin/com/keepclone/backend/server/**`, `backend/src/main/kotlin/com/keepclone/backend/config/**` |
| B7 | pgjdbc will not hand you an `Instant` for a `timestamptz` | move | `backend/doc/architecture/persistence.md`, H2 | `backend/src/main/kotlin/com/keepclone/backend/sync/**`, `backend/src/main/kotlin/com/keepclone/backend/account/**` |
| B8 | Cascading validation into a list needs a compiler flag | move | `backend/doc/architecture/api.md`, H2 | `backend/build.gradle.kts`, `backend/src/main/kotlin/com/keepclone/backend/server/**` |
| B9 | Constructor injection in a test class wants `@Autowired` on the constructor | move | `backend/doc/architecture/testing.md`, H2 | `backend/src/test/kotlin/com/keepclone/backend/**` |

## `frontend/doc/architecture/things-that-bit-us.md` (34) — page deleted

| # | Entry | Verdict | Destination | `binds:` |
|---|---|---|---|---|
| F1 | Flutter/AGP version matters | **drop** | ADR-0010 holds it; the pin is the decision, not a trap | — |
| F2 | `Document.blank(withInitialText: false)` has zero nodes | move | `frontend/doc/architecture/editor.md`, H3 under `## EditorSession` | `frontend/lib/notes/domain/editor_session.dart` |
| F3 | Generated output lives in `lib/_gen/` | move | `frontend/doc/architecture/layers.md`, H2 at the end | `frontend/build.yaml` |
| F4 | A drift stream re-runs on any write to the tables it reads | move | `frontend/doc/architecture/persistence.md`, H2 | `frontend/lib/database/**`, `frontend/lib/notes/data/**` |
| F5 | A drift `textEnum` column needs its enum imported by `app_database.dart` | move | `frontend/doc/architecture/persistence.md`, H2 | `frontend/lib/database/**` |
| F6 | `String.compareTo` sorts by UTF-16 code unit | move | `frontend/doc/architecture/labels.md`, H2 | `frontend/lib/core/util/name_order.dart`, `frontend/lib/notes/domain/**` |
| F7 | `AppLifecycleState.paused` does not exist outside iOS and Android | move | `frontend/doc/architecture/outbox.md`, H3 under `## Leaving the foreground` | `frontend/lib/core/lifecycle/**` |
| F8 | You cannot reconcile against the outbox | move | `frontend/doc/architecture/outbox.md`, H3 under `## What this device owes itself` | `frontend/lib/sync/**` |
| F9 | Dart's own exceptions quote the payload that broke them | move | `frontend/doc/architecture/sync-engine.md`, H2 | `frontend/lib/sync/domain/**` |
| F10 | A drift transaction travels by `Zone` | move | `frontend/doc/architecture/persistence.md`, H2 | `frontend/lib/core/transactor.dart`, `frontend/lib/sync/data/**` |
| F11 | A transaction around each helper is not a transaction around the operation | move | `frontend/doc/architecture/persistence.md`, H2 | `frontend/lib/core/transactor.dart`, `frontend/lib/notes/domain/**` |
| F12 | A `pull` whose cursor does not advance is an infinite loop | move | `frontend/doc/architecture/sync-engine.md`, H2 | `frontend/lib/sync/domain/sync_engine.dart` |
| F13 | Argon2id's `p` must stay 1 | **drop** | ADR-0020 holds both the parameters and the "measure in the runtime you ship" lesson, near-verbatim | — |
| F14 | `await subscription.cancel()` never resumes under a fake clock | move | `frontend/doc/architecture/testing.md`, H2 | `frontend/test/**`, `frontend/lib/sync/domain/sync_scheduler.dart`, `frontend/lib/notes/domain/editor_session.dart` |
| F15 | `await service.watchSomething().first` deadlocks a widget test | move | `frontend/doc/architecture/testing.md`, H2 | `frontend/test/**` |
| F16 | A hung widget test used to look identical to a slow one | move | `frontend/doc/architecture/testing.md`, H2 | `frontend/test/flutter_test_config.dart` |
| F17 | A backgrounded app does not finish a route transition | move | `frontend/doc/architecture/testing.md`, H2 | `frontend/test/support/**`, `frontend/test/app_test.dart` |
| F18a | `flutter_test` hides a widget test's real network calls | **split**, move | `frontend/doc/architecture/testing.md`, H2 | `frontend/test/**` |
| F18b | The binding's `HttpOverrides` reaches every file in the suite | **split**, move | `frontend/doc/architecture/testing.md`, H2 | `frontend/test/integration/**` |
| F19 | An Argon2 tag length is an input, not a window | move | `frontend/doc/architecture/keys.md`, H2 | `frontend/lib/core/crypto/**` |
| F20 | Argon2id never completes inside `testWidgets` | move | `frontend/doc/architecture/testing.md`, H2 | `frontend/test/**`, `frontend/lib/core/crypto/**` |
| F21 | AppFlowy does not re-show the keyboard for an unchanged `TextEditingValue` | move | `editor-screen.md`, H3 under `## A tap always brings the keyboard back` | `frontend/lib/notes/presentation/note_editor/**` |
| F22 | A `Scaffold` hides the keyboard from its own body | move | `editor-screen.md`, H3 under `## A tap always brings the keyboard back` | `frontend/lib/notes/presentation/note_editor/**` |
| F23 | A `Scaffold` never lifts its `bottomNavigationBar` over the keyboard | move | `editor-screen.md`, H3 under `## The editor's bottom bar` | `frontend/lib/notes/presentation/note_editor/**` |
| F24 | A test host cannot fail for that | move, **reword the heading to stand alone**: *The test host always builds AppFlowy's desktop selection service* | `frontend/doc/architecture/testing.md`, H2 | `frontend/test/notes/**` |
| F25 | `editable: false` does not keep the IME shut | move | `editor-screen.md`, H3 under `## A note that refuses edits keeps the keyboard down` | `frontend/lib/notes/presentation/note_editor/**` |
| F26 | A test host reports `TargetPlatform.android` | move | `frontend/doc/architecture/testing.md`, H2 | `frontend/test/**` |
| F27 | Letting a `TextField` wrap changes the key on the keyboard | move | `editor-screen.md`, H3 under `### The title wraps, and its key moves on to the body` | `frontend/lib/notes/presentation/note_editor/**` |
| F28 | A programmatically placed caret is not scrolled into view | move | `editor-screen.md`, H3 under `### The title wraps, and its key moves on to the body` | `frontend/lib/notes/presentation/note_editor/**` |
| F29 | `EditorStyle.padding` is per block, not around the document | move | `editor-screen.md`, H3 under `### Every line sits at one pitch` | `frontend/lib/notes/presentation/note_editor/note_editor_style.dart` |
| F30 | An `IconButton` renders its icon 12 pixels in | move | `frontend/doc/architecture/labels.md`, H2 | `frontend/lib/notes/presentation/labels/**` |
| F31 | A `Chip`'s outline is layout, not paint | move | `frontend/doc/architecture/notes-list.md`, H2 | `frontend/lib/notes/presentation/notes_list/layout/**` |
| F32 | A `SliverGrid`'s scroll extent is already exact if its layout's is | move | `frontend/doc/architecture/notes-list.md`, H2 | `frontend/lib/notes/presentation/notes_list/layout/**` |
| F33 | `notes.updated_at` is not the note's *content* version | move | `frontend/doc/architecture/editor.md`, H3 under `## Two domains, one document editor` | `frontend/lib/database/**`, `frontend/lib/notes/presentation/notes_list/**` |
| F34 | A widget test measures a card against the test window | move | `frontend/doc/architecture/testing.md`, H2 | `frontend/test/notes/**` |

**Result: 46 traps, 2 drops.** 47 bullets, minus F1 and F13, plus the
F18 split, minus R2 which merges into prose that already exists — 45 new
`trap:` blocks written plus 1 attached to existing prose.

**Every glob above was checked against `git ls-files` with cairn's own
matcher; all 36 distinct globs match at least one tracked file.** One
that does not, and why F3 binds `build.yaml` instead: `frontend/lib/_gen/**`
is generated and gitignored, so a trap binding it would be an `arch check`
finding on the day it was written.

# Files to Modify

## Deleted (3)

| File | Why |
|---|---|
| `doc/architecture/things-that-bit-us.md` | every entry re-filed |
| `frontend/doc/architecture/things-that-bit-us.md` | every entry re-filed |
| `backend/doc/architecture/things-that-bit-us.md` | every entry re-filed |

## Destinations (16)

| File | Traps |
|---|---|
| `doc/architecture/wire-contract.md` | R1 |
| `doc/architecture/deletion.md` | R3 |
| `doc/architecture/account-records.md` | R4 |
| `backend/doc/architecture/persistence.md` | R2 (merged), B4, B7 |
| `backend/doc/architecture/conventions.md` | B1, B2, B3 |
| `backend/doc/architecture/api.md` | B5, B6, B8 |
| `backend/doc/architecture/testing.md` | B9 |
| `frontend/doc/architecture/editor.md` | F2, F33 |
| `frontend/doc/architecture/layers.md` | F3 |
| `frontend/doc/architecture/persistence.md` | F4, F5, F10, F11 |
| `frontend/doc/architecture/labels.md` | F6, F30 |
| `frontend/doc/architecture/outbox.md` | F7, F8 |
| `frontend/doc/architecture/sync-engine.md` | F9, F12 |
| `frontend/doc/architecture/testing.md` | F14–F18b, F20, F24, F26, F34 |
| `frontend/doc/architecture/keys.md` | F19 |
| `frontend/doc/architecture/editor-screen.md` | F21, F22, F23, F25, F27, F28, F29 |
| `frontend/doc/architecture/notes-list.md` | F31, F32 |

## The concept retires (8)

Every place that describes a "things that bit us" file, or promises the
entries later:

| File | Change |
|---|---|
| `doc/architecture.md:30` | drop the index row |
| `frontend/doc/architecture.md:55` | drop the index row |
| `backend/doc/architecture.md:20` | drop the index row |
| `backend/CLAUDE.md:118-125` | §"Things that will trip you up" — keep the three symptoms, repoint at `conventions.md` and `bin/cairn context` |
| `CLAUDE.md:138-140` | "Document the surprise" — replace the "both architecture docs have a section" sentence with the trap format and `bin/cairn context` |
| `doc/roadmap/instructions.md:284-287` | the routing rule: drop "The global 'things that bit us' files are for cross-cutting traps only", name the trap format instead (**AC-5**) |
| `doc/roadmap/skills/task-execute.md:138-141` | the same sentence in `architecture_doc.where` |
| `doc/architecture/traps/schema.yml` | `description` — delete the "The format lands with F069, the entries with D012" paragraph; `placement` — the three files are gone, so placement is "beside its subject" with no fallback |

## Reference pages that state the empty corpus (2)

| File | Change |
|---|---|
| `bin/doc/context.md:150-158` | "Every trap answers `none bind this path` today" is no longer true |
| `bin/doc/arch.md:164-166, 180-181` | "before `D012` writes the first entry" / "Over today's corpus this group reports nothing" |

## Inline links that become anchors (2)

| File | Change |
|---|---|
| `frontend/doc/architecture/editor-screen.md:43, 99, 172, 180, 206` | five `[things-that-bit-us.md](...)` links whose targets now sit on this page — each becomes a `#anchor` link to the trap below it |
| `frontend/doc/architecture/testing.md:13, 26` | two links, same treatment |

# Task Checklist

1. Read `doc/architecture/traps/schema.yml` end to end. It is the format
   and this task is the first thing to be checked against it.
2. **Root, 4 entries.** Write R1, R3, R4 into their destinations; merge
   R2 into `backend/doc/architecture/persistence.md` by heading the two
   existing leads and attaching the block to *The advisory lock*. Delete
   `doc/architecture/things-that-bit-us.md`. Run `bin/cairn arch check`.
3. **Backend, 9 entries.** Write B1–B9. Delete
   `backend/doc/architecture/things-that-bit-us.md`. Run `arch check`.
4. **Frontend, 32 traps from 34 bullets.** Write them page by page in the
   table's order. Delete `frontend/doc/architecture/things-that-bit-us.md`.
   Run `arch check`.
5. Rewire the seven inline links in `editor-screen.md` and `testing.md`
   to same-page anchors, and confirm each anchor against the heading it
   points at.
6. Drop the three index rows; update `backend/CLAUDE.md` and `CLAUDE.md`.
7. **AC-5.** Re-read the routing rule in `doc/roadmap/instructions.md`
   against what this task actually did, correct it, and mirror the
   correction in `doc/roadmap/skills/task-execute.md`.
8. Correct `doc/architecture/traps/schema.yml`, `bin/doc/context.md` and
   `bin/doc/arch.md` — three pages that describe a corpus that no longer
   exists.
9. Run the done gate below.
10. Write `50-result.md`. It records the two drops and the one merge with
    the reasoning, and any row of the table the work had to deviate from.

# Boundaries

**Do not touch `bin/cairn_lib/`.** The format, the walk, the check and
`context` all shipped in `F069`/`F070` and are not this task's to change.
If an entry cannot be expressed in the format, that is a finding for
`50-result.md`, not a code change. In particular `traps.py`'s fence
nesting and `checking.py`'s `_trap_rules` stay exactly as they are.

**Do not edit anything under `doc/roadmap/tasks/archive/`.** Twelve
archived tasks name `things-that-bit-us.md` in their logs, plans and
results. Those are records of what happened, and they were true when
written. A log is append-only and an archived task is closed.

**Do not edit `doc/design-notes/`.** `2026-08-17-agent-workflow.md:177`
is where this task came from. A design note records the thinking as it
was; it is not kept current.

**Do not rewrite the prose of a trap beyond its lead sentence.** These
entries were paid for in debugging time. Reword only enough that the
heading is not repeated in the first sentence, and reword F24's heading
so it stands without the bullet that used to precede it. Everything else
moves verbatim, including the `B0xx`/`F0xx` task references in the prose.

**Do not delete a destination page's own prose to make room.**
`editor-screen.md` narrates the consequence of five of these traps and
`backend/.../persistence.md` argues the sequence design. The page keeps
its argument; the trap is added beside it. R2 is the one exception, and
it is a merge rather than a deletion.

**Do not bind a trap to the document holding it.** `traps/schema.yml`
names this: the question `context` answers is "what governs this path?",
and a trap binding its own page answers it for the one reader who had
already found it. Every glob in the table binds code.

**Do not add a `trap:` block to a file outside `doc/`, `frontend/doc/`,
`backend/doc/`, `bin/doc/`.** `arch check` reports it as misplaced, and
correctly.

**No code, no tests, no ADRs.** This task moves documentation. F1 and
F13 are dropped *because* ADR-0010 and ADR-0020 already hold them —
neither ADR is edited to absorb anything.

# Definition of done

```sh
# The format's own gate: every block parses, is headed, binds a tracked
# path, and sits where something looks for it.
bin/cairn arch check                     # no findings

# 46 traps written, plus the one example in bin/doc/context.md.
grep -rn "^trap:$" --include=*.md doc frontend/doc backend/doc bin/doc \
  | grep -v "^doc/roadmap/tasks/" | wc -l          # 47

# The three pages are gone, and nothing outside the archive still links
# to them.
git ls-files | grep things-that-bit-us                          # nothing
grep -rn "things-that-bit-us\|things that bit us" \
  --include=*.md --include=*.yml . \
  | grep -v "^./doc/roadmap/tasks/" \
  | grep -v "^./doc/design-notes/"                              # nothing

# No forward reference to this task survives outside the archive.
grep -rn "D012" --include=*.md --include=*.yml . \
  | grep -v "^./doc/roadmap/tasks/" \
  | grep -v "^./doc/design-notes/"                              # nothing

# The section that was empty now answers.
bin/cairn context frontend/lib/notes/presentation/note_editor/note_editor_screen.dart
bin/cairn context frontend/test/notes                 # both list traps
bin/cairn context backend/src/main/kotlin/com/keepclone/backend/server

# The roadmap tree agrees with itself, and the decisions still hold.
bin/cairn task check
bin/cairn adr check
```

No Dart or Kotlin changes, so neither suite is in this gate.

# Risks

| Risk | What would show it |
|---|---|
| A heading's anchor does not match the link written to it — punctuation dropped differently than assumed | The seven rewired links in `editor-screen.md` / `testing.md`. Check each against `_anchor()` in `bin/cairn_lib/arch/traps.py`: backticks and asterisks dropped, then all non-word non-space non-hyphen characters, then spaces to hyphens. |
| A trap's prose contains a fenced block, and the fence swallows the rest of the section | `_body()` tracks fences, so this is safe — but a trap whose prose quotes the trap format itself would register a second block. None of the 47 do; keep it that way. |
| Ten traps on `frontend/doc/architecture/testing.md` bury the page's own two rules | Read the page top to bottom afterwards. The two rules stay at the top; the traps are the detail below, which is what the existing links already promised. |
| R2's merge quietly duplicates the argument now in two shapes on one page | Read §"Five details that are load-bearing" as a whole after the edit. The bullet's content is already there — only the heading and the binding are new. |
| `arch check` passes while a trap binds something too broad to be useful — `backend/src/main/kotlin/com/keepclone/backend/**` for B2 | Deliberate: Jackson 3 is a stack-wide fact and every Kotlin file that serialises is its subject. It is the only whole-component glob in the table. |
| The two drops lose something the ADR does not actually say | Before deleting, diff F1's prose against ADR-0010 and F13's against ADR-0020 §"the benchmark harness". If a sentence is not in the ADR, it moves rather than dies — and `50-result.md` says which. |
