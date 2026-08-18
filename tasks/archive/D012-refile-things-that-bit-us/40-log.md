# Log — Re-file the traps beside what they are about

## Four rows of the routing table did not survive contact

**F7 is a merge, not a move.** `outbox.md` §"Leaving the foreground"
already argued the entry almost sentence for sentence — `paused` is iOS
and Android only, `detached` adds the web, `hidden` is what every
platform reaches, a desktop close reaches none of them and needs
`didRequestAppExit`. Writing the bullet in beside it would have put one
argument on one page twice, which is the failure the plan names as a risk
for `R2`. So it got `R2`'s treatment: the existing lead became the
heading, the block attached to it, and the lead sentence was reworded so
the heading is not repeated. The plan's Analysis counted two pages that
already carried a trap's content; there were three.

**F1 moved rather than died.** The plan's risk row is what caught it:
*"before deleting, diff F1's prose against ADR-0010 ... if a sentence is
not in the ADR, it moves rather than dies."* ADR-0010 decides that
toolchains are pinned in the repository and says nothing about *which* —
no AGP 8.3, no `device_info_plus`, no Flutter 3.32.0. The floor is the
part that was paid for in debugging time, so it is now a trap on
`layers.md`, the one client page that already carries a build-config
trap. F13 is a clean drop: ADR-0020 carries the parameters, the spawned
lanes, the `flutter_test` hang, web's missing `Isolate.spawn` and the
"measure in the runtime you ship" lesson, all of it. **That makes 47
traps, not 46**, and the gate's `# 47` line reads 48.

**F27, F28 and F29 are H4s.** Their named sections — `### The title
wraps` and `### Every line sits at one pitch` — are themselves H3s on
`editor-screen.md`, so an H3 would have been a sibling that ends the
section rather than a heading inside it. The format takes a heading at
any level, so nesting costs nothing.

**R2's heading is a claim, not the bare lead.** `traps/schema.yml` says
the title "has to read as a claim on its own — not 'Theming'", and *The
advisory lock* is exactly the shape it rejects; it reads *The advisory
lock makes sequence order equal commit order* instead. While there, all
five leads under §"Five details that are load-bearing" became `###`
rather than only the two the table named — two headings and three bold
leads in one five-item section is a page that looks half-edited.

## Eight self-links, not seven

The plan counted the seven `things-that-bit-us.md` links in
`editor-screen.md` and `testing.md`. Eight more turned up *inside* moved
prose, where a bullet pointed at the page it was about to land on: `B8` →
`api.md`, `F8` and `F7` → `outbox.md`, `F31` → `notes-list.md`, `F33` →
`editor.md`, and `F21`, `F25`, `F27` → `editor-screen.md`. A link from a
page to itself says nothing, so each became a plain reference ("as
above", "the neighbouring trap") or was dropped. The task-reference
citations in the same sentences — `B013`, `B015`, `F051` — stayed.

## The gate's greps cannot pass as written

Two of them match things that are not defects and one is filtered wrong:

* `git ls-files | grep things-that-bit-us` matches this task's own
  directory, which is named after the pages it deletes.
* `grep -rn "D012" ... | grep -v tasks | grep -v design-notes` matches
  `doc/roadmap/milestones/v0-workflow-and-tooling/meta.yml`, where `D012`
  is a membership row. Editing a milestone's `meta.yml` is on
  `task-execute`'s `never` list, so that line stays.
* The `grep -v "^./..."` filters assume GNU grep's `./` prefix. The shell
  here resolves `grep` to `ugrep`, which prints paths without it, so both
  filters match nothing and the gate looks catastrophically failed. Run
  the gate with `command grep`.
