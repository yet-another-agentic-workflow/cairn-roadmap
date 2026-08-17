# Plan

# Analysis

## What exists today

Twelve commands ship, across three groups. Nothing lists them in one
place, and nothing says what each is *for*:

```text
cairn roadmap  next | status | overview (alias: task-overview)
cairn task     new | path | organize | place | check | accept
cairn guard    bash
```

Beside them sit the commands that are not `cairn` at all and that a
maintainer or an agent runs just as often — the two toolchains, the
unittest suite, the two by-hand stack checks, and the two one-per-clone
installs. They live in `CLAUDE.md`, `README.md`, `bin/README.md` and the
component READMEs, so no single page answers "what can I run here?".

Three documents already describe parts of this surface, each by
structure rather than by question, and each of them is already the
reference for what it covers:

| Document             | Organised by | Depth |
| -------------------- | ------------ | ----- |
| `bin/README.md`      | the tool: install, tree, structure, exit codes | the tool as a whole |
| `bin/doc/roadmap.md` | group → command → behaviour | full: signatures, the seven `--sort` keys, output samples |
| `bin/doc/task.md`    | group → the four rules → command | full: what each command refuses, why an amend, what it reads |
| `bin/doc/guard.md`   | the rule, what it refuses, the harness contract | full |

Those three are good and stay as they are. What is missing above them is
front matter: a page that says which of these tools exist, why each one
exists, who should reach for it, and what a normal invocation looks like.

## What the skills do today

Four of the five roadmap skills already name their commands. The gaps
are specific:

| Skill           | Step                                   | Gap |
| --------------- | -------------------------------------- | --- |
| `task-split`    | §2 "Each gets its own id"              | names no command — an agent invents an id, which F061 exists to prevent |
| `task-split`    | §5 "Ids are unique"                    | found while executing: `task check`'s duplicate sweep is that question, across every branch and working tree |
| `task-create`   | §1 "Search before writing"             | names no command for searching the board |
| `task-execute`  | §6 "The maintainer reviews, accepts"   | never names `task accept`, so an agent cannot say what happens next |
| `task-update`   | §1 "which other tasks assume this"     | names no command for finding referencing tasks |
| all five        | anything the skill does not cover      | no pointer to a command overview, which is why `--help` gets used |

P001 binds `doc/roadmap/skills/**` and calls this out by name: *"When a
skill instructs an agent to work something out that a command could
answer, the instruction is a latent defect."* Closing these gaps is not
polish on this task; it is the principle applied.

## What settled this preparation

Six decisions, taken with the maintainer on 2026-08-17:

```yaml
scope:        every command run here, not only cairn
flag_owner:   bin/doc/*.md stays the reference and keeps every flag;
              the toolbox is front matter and enumerates nothing
planned:      unshipped commands get no row; bin/README.md keeps the planned tree
enforcement:  a reading test in bin/tests, both directions
claude_md:    the four toolchain lines stay verbatim; a link is added beside them
bin_doc:      gains one pointer line per page and loses nothing
```

Nothing here contradicts an ADR. Two principles bear on it and both are
satisfied: P001 (the deterministic half becomes a command or a check,
the judgement half stays with the reader) and P002 (this is neither
definition, workflow state, execution memory nor handover — it is
project documentation, so it belongs in `doc/`, not in a task).

P003 is the one to be careful with: it says a guard is *earned* by an
instruction being violated twice, and "a command without a row is
unshipped" has never been violated. This is why the enforcement is a
backstop test inside the existing suite — reading only, no new hook, no
harness change — matching what `bin/README.md` already describes as the
suite's job. It is not a third guard.

# Implementation Strategy

## The boundary rule, stated once

> **`doc/toolbox.md` says what exists and why you would reach for it.
> `bin/doc/*.md` says how it works.**

The toolbox never enumerates flags. It shows the invocation a person or
an agent actually types — parameters included, because an example
stripped of them teaches nothing — and then links to the page that is
the reference. `bin/doc/*.md` keeps everything it has and states once,
in its opening paragraph, that it is the reference and the toolbox is
the overview above it.

The test for any line about to be written into the toolbox: *would a
reader who already knows this tool exists need it?* If yes, it belongs
in `bin/doc/`.

```text
doc/toolbox.md      "Where does every task stand?"                  both
                    bin/cairn roadmap status --sort ice
                    bin/cairn roadmap status -d | grep '⚠'
                    why: the board without opening a file; -d shows a
                         prerequisite the plan reaches too late
                    → every flag and every sort key: bin/doc/roadmap.md

bin/doc/roadmap.md  unchanged — the signature blocks, the seven-key
                    --sort table and the output samples all stay
```

## The page

`doc/toolbox.md`, organised by question. Sections are questions a person
asks, not groups in the tree; a command appears under the question it
answers, whatever group it sits in.

```text
# The toolbox

  one paragraph: what exists and why you would reach for it; the linked
  page per row is the reference for how it works; a command without a
  row here is not shipped.

## What should I work on, and where does everything stand?
     roadmap next | roadmap status | roadmap overview

## Where is that task, and how do I make or move one?
     task new | task path | task place | task organize

## Is the board still honest?
     task check  (and --install-hook, once per clone)

## This task is reviewed — finish it
     task accept

## What will the harness refuse before it runs?
     guard bash

## Is the code still good?
     fvm dart format . | fvm dart run build_runner build | fvm flutter analyze
     fvm flutter test | ./gradlew test | python3 -m unittest discover -s bin/tests

## Does the running stack actually work?
     docker compose up --build -d | smoke_test.py | golden_path_check.py
```

Every row carries five things and stops there:

```yaml
question:  what you were trying to find out
for:       maintainer | agent | both
why:       what it saves you — for an agent row, what it would
           otherwise work out by hand
examples:  one or two invocations with their parameters, not a signature
reference: the page that documents it in full
```

**The `for: agent` rows are not decoration.** P001 is the reason they
exist: `task new` allocates an id across every branch and worktree, and
an agent reasoning that out instead gets it wrong the way F061 was
raised for. The `why` on those rows says what the agent is being spared,
because that is what makes an agent reach for the command instead of
solving it again — a command is deterministic, fast and costs no tokens,
and reasoning is none of the three.

Shapes rejected:

* **A flag reference.** That is `bin/doc/` and it already exists, in
  more depth than a second copy would keep. A page that lists every flag
  stops being readable in one sitting, which is the only thing this page
  is for.
* **A page per group, indexed.** Also `bin/doc/`. A third document
  organised by the tree answers no question the first two do not.
* **A generated page.** The audience, the `why` and the choice of
  example are judgement, not data; generating them would reproduce the
  `--help` output the evidence says agents already fall back to. P001:
  narrow with the tool, argue with the agent. The tool's half here is
  the *check*, not the prose.
* **Rows for the planned commands.** It makes "no row means unshipped"
  meaningless, and `bin/README.md` is already where the tasks adding
  them look.

## The check

`bin/tests/test_toolbox.py`, reading only:

```python
for group, command in commands(build_parser()):      # from the real tree
    assert f"bin/cairn {group} {command}" in toolbox_text

for group, command in cairn_invocations(toolbox_text):
    assert (group, command) in commands(build_parser())

for page in ("bin/doc/roadmap.md", "bin/doc/task.md", "bin/doc/guard.md"):
    assert page in toolbox_text                       # every row has a reference
```

The third assertion is what keeps the page front matter: a section that
stopped linking to its reference is a section that started being one.

Three details the executor should not rediscover:

* **The parser has to be reachable without running a command.**
  `cairn_lib/cli.py` builds it inside `_parse_arguments`. Extract
  `build_parser() -> argparse.ArgumentParser` and have
  `_parse_arguments` call it. Nothing else in that file changes.
  Rejected: parsing `--help` text, which is what `test_cairn.py` does
  for its own purpose — it would make a doc test depend on argparse's
  line wrapping.
* **Aliases are one command.** `overview` registers
  `aliases=["task-overview"]`, so `choices` maps two names to the same
  parser object. Dedupe by parser identity and require a row for the
  first name only; a row naming the alias is allowed, not required.
* **The reverse scan matches `bin/cairn <group> <command>` where both
  are bare words.** That skips `bin/cairn task --help` and stops at the
  first flag or pipe, so `bin/cairn roadmap status -d | grep '⚠'`
  yields `("roadmap", "status")`.

What the check does **not** verify, and the page says so rather than
implying coverage it does not have (P001, no silent truncation): that
the example invocations still work, and that the non-`cairn` rows do.
Those stay judgement.

# Files to Modify

| File | Why it changes |
| ---- | -------------- |
| `doc/toolbox.md` | new; the page this task is about |
| `README.md` | "Start here" gains the toolbox; the "Working in this repository" block points at it |
| `CLAUDE.md` | the Commands block keeps its four toolchain lines and gains one line naming the toolbox as the full list |
| `bin/README.md` | says the toolbox is the overview above it, and that the planned tree below is not part of it |
| `bin/doc/roadmap.md` | one header line: this page is the reference; the overview is the toolbox |
| `bin/doc/task.md` | the same line |
| `bin/doc/guard.md` | the same line |
| `bin/cairn_lib/cli.py` | extract `build_parser()` so the tree is reachable from a test |
| `bin/tests/test_toolbox.py` | new; the check |
| `doc/roadmap/skills/task-create.md` | §1 names the command that searches the board |
| `doc/roadmap/skills/task-split.md` | §2 names `bin/cairn task new`, with `--dry-run`; §5 names the check that answers "ids are unique" |
| `doc/roadmap/skills/task-execute.md` | §6 names `bin/cairn task accept <ID>` as the maintainer's step |
| `doc/roadmap/skills/task-update.md` | §1 names how to find the tasks referencing this one |
| `doc/roadmap/skills/task-prepare.md` | "What to read" gains the toolbox pointer |

All five skills gain the same one-line pointer to `doc/toolbox.md` in
their "What to read" (or equivalent) block, so that an agent needing a
command the skill does not cover has an overview to read instead of
twelve `--help` calls.

Nothing is deleted from `bin/doc/`. The three pages gain one line each.

# Task Checklist

1. Extract `build_parser()` in `bin/cairn_lib/cli.py`; run the suite and
   confirm it is still green before writing anything else.
2. Write `doc/toolbox.md`: the front-matter paragraph, the unshipped
   rule, the seven question sections, and per row the question, the
   audience, the `why`, one or two parametrised examples, and the link
   to its reference.
3. Re-read the page against its own test — *would a reader who already
   knows this tool exists need this line?* Anything that fails it moves
   to `bin/doc/` or goes.
4. Write `bin/tests/test_toolbox.py` — the forward walk, the reverse
   scan, the three reference links, alias dedupe. Watch it fail against
   a deliberately missing row, then pass.
5. Add the one-line reference statement to the header of
   `bin/doc/roadmap.md`, `bin/doc/task.md` and `bin/doc/guard.md`, and
   the overview line to `bin/README.md`.
6. Link the page from `README.md` and `CLAUDE.md`.
7. Close the five skill gaps and add the pointer line to each skill.
8. Run the done gate.

# Boundaries

* **No command, flag, alias or output changes.** This task documents the
  surface that exists. A flag that reads badly is a finding for
  `50-result.md`'s Follow-up, not an edit.
* **`bin/doc/*.md` gain one line each and lose nothing.** The signature
  blocks, the `--sort` key table, the `--details` output samples, the
  refusal lists, the exit-code table, "why an amend" and "what it
  refuses" all stay. They are the reference; this task adds the page
  above them, it does not redistribute them.
* **The toolbox enumerates no flags.** Parameters appear only inside a
  concrete example. A section that starts explaining what a flag does
  has crossed into `bin/doc/`'s half.
* **`bin/cairn_lib/cli.py` changes by exactly one extraction.** `GROUPS`,
  the `CairnError`/`OSError` path, the exit codes and `main`'s signature
  stay as they are. No group is registered, renamed or reordered.
* **Nothing else under `bin/cairn_lib/` is touched**, and neither is
  `.claude/settings.json`, `.githooks/pre-commit` or
  `bin/cairn_lib/guard/`. The two hooks are out of scope; this task adds
  a test, not a third guard.
* **`CLAUDE.md`'s four toolchain command lines stay verbatim.** They are
  in that file because agents got them wrong twice; that history is what
  produced P003 and the fvm guard. A link may be added beside them;
  they may not be replaced by one.
* **No rows for `adr`, `arch`, `context` or `roadmap friction`.** They
  are unshipped, and `bin/README.md`'s planned tree stays where it is —
  it is not moved, mirrored or summarised into the toolbox.
* **The new test reads.** It must not write `doc/toolbox.md`, must not
  invoke `task new`, `task organize`, `task place` or `task accept`, and
  must not shell out to git. `bin/README.md` states why every backstop
  in this suite reads; this one is no exception.
* **`doc/roadmap/instructions.md`, `00-RULES.md` and `schema.yml` are not
  edited.** The skills change; the workflow they implement does not.
* **No task file outside this task is touched.**

# Definition of done

This task changes no Dart and no Kotlin, so neither toolchain suite is
in the gate.

```sh
python3 -m unittest discover -s bin/tests   # all green, test_toolbox included
bin/cairn task check                         # exit 0
bin/cairn roadmap status | head -1           # the tool still runs

test -f doc/toolbox.md
grep -c 'doc/toolbox.md' README.md CLAUDE.md bin/README.md   # each at least 1
grep -l 'doc/toolbox.md' doc/roadmap/skills/*.md | wc -l     # 5

grep -c 'bin/doc/' doc/toolbox.md            # at least 3: one per reference page
git diff --stat bin/doc/                     # 3 files, 3 insertions, 0 deletions

grep -n 'task new'    doc/roadmap/skills/task-split.md       # returns a line
grep -n 'task accept' doc/roadmap/skills/task-execute.md     # returns a line
grep -n 'cairn adr\|cairn arch\|cairn context\|roadmap friction' doc/toolbox.md
                                             # returns nothing
```

The `git diff --stat bin/doc/` line is the boundary read as a gate: the
reference pages gain a sentence and lose nothing. The last line is the
unshipped rule read the other way — a planned command that reached the
page would mean a row no longer implies a shipped command.

# Risks

| Risk | What would show it | Mitigation |
| ---- | ------------------ | ---------- |
| The page drifts into being a second reference | rows grow flag lists and paragraphs; it stops being readable in one sitting | the boundary sentence is on the page, checklist step 3 re-reads against it, and the diff-stat gate proves nothing moved out of `bin/doc/` |
| The walk uses argparse internals (`_actions`, `_SubParsersAction`, `choices`) | the suite breaks on a Python upgrade, not on a doc change | one helper, one place, named so the next reader knows where to look; there is no public alternative that does not parse help text |
| The alias `task-overview` is counted as a second command | the test demands a row for a name the page deliberately does not carry | dedupe by parser identity; canonical name only |
| The `why` column becomes a restatement of the title | rows read "task path: prints the task path" and teach nothing | the agent rows are the test of it: if the `why` does not name what the agent would otherwise do by hand, it is not written yet |
| An example goes stale against a flag that changed | the invocation fails when someone copies it | accepted and stated on the page; the check covers existence of a row, not that its examples still run |
| CLAUDE.md and the toolbox disagree about the toolchain commands | two lists, one edited | CLAUDE.md keeps the four lines it owns and defers everything else; the toolbox repeats those four and says which file is the one agents load every turn |
