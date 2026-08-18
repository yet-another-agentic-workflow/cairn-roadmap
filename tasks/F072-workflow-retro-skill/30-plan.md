# Plan — One friction inbox, and a skill that judges it with a memory

# Analysis

Today friction is a section of `50-result.md`, named in five places:
roady's `instructions.md` (the recommended sections), its `schema.yml`
(`recommended_sections`), `skills/task-execute.md` (the output block and
the paragraph under it), its `00-RULES.md` ("Changing this workflow"), and
P003's prose, which says the executing agent records friction there.

Seventeen archived results carry one; 63 do not, because the section only
exists from batch 1. The formats vary — sixteen `## Friction`, one
`# Friction`, bullets with `*` and with `-`, bold leads, and one YAML
block — which settles that a collector extracts sections **verbatim** and
never parses items.

What the sections actually say, counted by distinct origin:

```yaml
"a done-gate line that cannot fail, cannot run, or contradicts its
 own checklist":                     F058 F059 F061 F062 F068 F071 D011 D012
"a check cannot see a file until git can":               F059 F068
"two lists of one decision in different sections drift": F063 D012
everything else:                     one origin each
```

The plan does not judge those. They are named because they are the data
the machine will be pointed at on its first run, and because the first of
them is a gate line that cannot fail — which this plan's own gate has to
avoid being.

After T024 the work spans three repositories:

```yaml
cairn:             the command, the skill, the format, P003's correction
cairn/roady:       the four documents that name the result's section
keepclone:         the CLAUDE.md rule and the store path in cairn.yml
keepclone-roadmap: the 17 archived results the sections come out of
```

The store itself is outside every checkout — three to five worktrees share
one project, and an in-tree store either silos per worktree or has to be
tracked.

# Implementation Strategy

Four moves, in this order, because each one's gate depends on the one
before it.

**1. The format, in cairn.** `doc/friction/00-RULES.md` says what a report
is, who writes one, who judges it, and what the ledger holds. It is the
page `CLAUDE.md` points at, and it is the only place the shape is written
down.

```text
<store>/reports/<skill>-<origin>.md
---
skill:  task-execute            # the skill that was running, or `session`
origin: F071                    # a task id, or a date when there is none
date:   2026-08-18
---

* what happened, as observation. Never a proposal.
```

One file per `(skill, origin)`; a second session on the same pair appends
to it. No file when there was no friction.

```yaml
<store>/ledger.yml
version: "1.0"
judged:  [task-execute-F058, task-execute-F059]   # report ids, not items
items:
  - slug:       gate-line-that-cannot-fail
    seen_in:    [F058, F059, F061, F062, F068, F071, D011, D012]
    verdict:    acted            # or: dismissed
    action:     "task-prepare § Definition of done: a gate line must
                 distinguish the two states"
    reason:     ""               # why, when dismissed
    revisit_if: ""               # what would reopen it
    pass:       2026-08-18-gate-lines
```

`judged` is the memory of where the last pass stopped; `items` is the
memory of what was decided. They are separate because a verdict is per
item and one item spans many reports — which is also why reports are never
moved or rewritten once judged.

**2. The command, in cairn.** `cairn friction list` computes reports on
disk minus `judged`, and prints them oldest first:

```text
task-execute-F059   2026-08-16   <store>/reports/task-execute-F059.md

* The plan's inventory of contradicting documents came from prose. …

11 pending, 6 judged
```

`--all` includes judged reports, `--paths` prints paths only. It reads the
store named in `cairn.yml`, writes nothing, and clusters nothing: "the
same friction phrased differently" is semantic, and per P001 that is the
agent's half. A report missing `skill` or `origin`, and a `judged` entry
naming a report that is gone, are warnings on stderr — stdout stays the
answer. Nothing pending is exit 0; it is an answer, not a failure.

**3. The skill, in cairn.** `skills/workflow-retro.md`, in the shape its
siblings use, as a session script:

```text
collect → group and count origins → decide by P003's ladder
        → propose → apply what is approved → write the memory
```

Two rules do the load-bearing work. **Twice is the trigger**: an item in
one origin is named as local and left. And **judgement cannot be
guarded** — P003's own "where it does not apply" — so a rule of the form
"prefer X unless Y" stays prose however often it recurs.

Approved prose edits are made in the session. Anything needing code — a
hook, a cairn or roady command, a schema — becomes a roady task through
`task-create`. That boundary is what stops a retro pass from turning into
an implementation session.

**4. The migration.** One report per archived result carrying a section,
`skill: task-execute`, `origin` the task id, `date` the accept commit's
date (`git log -1 --format=%ad --date=short -- <task dir>`), body verbatim
from below the heading. Then the section and its heading come out of the
result. F060's two items are marked `(Preparation.)` in their text and
keep that marking rather than being re-filed under `task-prepare` — the
report records what was written, not a reconstruction.

Shapes rejected, and why:

```yaml
in-task 60-friction.md:            three cases in the rule, three globs
collecting from results by range:  git archaeology, breaks under rebase,
                                   and reads handover for what is not
splitting the inbox per tool:      makes the reporter judge before it may
empty "no friction" reports:       an agent required to file something
                                   finds something
a report/ → memory/ lifecycle:     a verdict is per item, not per file
`cairn friction new`:              the file is five lines of frontmatter;
                                   if the shape is got wrong twice, P003
                                   says build it then
a schema.yml for the ledger:       nothing validates it; the rules page
                                   carries the shape
an ADR:                            ADRs here are the product's
```

# Files to Modify

```yaml
cairn:
  doc/friction/00-RULES.md:      new. the format, and who may write it
  bin/cairn_lib/friction/:       new group — cli, loading, model, listing,
                                 errors. Its own errors module: a group
                                 raising another group's error reports the
                                 wrong kind of problem
  bin/tests/test_friction.py:    new
  doc/reference/friction.md:     new, the seventh reference page
  doc/toolbox.md:                a question and a row; the page's own count
                                 of reference pages moves to seven
  bin/tests/test_toolbox.py:     the reference page tuple gains friction
  skills/workflow-retro.md:      new. the session script
  doc/principles/P003-…md:       the sentence naming 50-result.md becomes
                                 the inbox; `binds` gains the friction
                                 paths. Nothing else in the record moves

cairn/roady:
  doc/instructions.md:           50-result.md's sections lose Friction;
                                 the log's "two kinds of knowledge leave
                                 the task" becomes three
  doc/schema.yml:                recommended_sections loses Friction
  doc/00-RULES.md:               "Changing this workflow" points at the
                                 inbox instead of the result
  skills/task-execute.md:        the Friction row and its paragraph go

keepclone:
  CLAUDE.md:                     a short Friction section: record it, never
                                 judge it, one file per activity, say in
                                 chat which it was — pointing at cairn's
                                 rules page for the shape
  .cairn/cairn.yml:              friction: <store path>

keepclone-roadmap:
  tasks/archive/*/50-result.md:  17 files lose their Friction section

the store (outside every checkout):
  reports/:                      17 imported files
  ledger.yml:                    version, judged: [], items: []
  passes/:                       created by the first pass, not by this task
```

# Task Checklist

1. Write `doc/friction/00-RULES.md` in cairn — the format first, because
   the command and the migration both encode it.
2. Set `friction:` in keepclone's `cairn.yml`; create the store directory
   and an empty `ledger.yml`.
3. Build the `friction` group and its tests against a temporary store.
4. Import the 17: generate each report, then diff its body against the
   section still in the result, then remove the section. Do the diff
   before the removal, not after.
5. `cairn friction list --paths | wc -l` → 17, and the ledger empty.
6. Write `skills/workflow-retro.md`.
7. Remove the section from roady's four documents and correct P003.
8. Add the `CLAUDE.md` section in keepclone.
9. Reference page, toolbox row, toolbox backstop.
10. Run the gate in each repository, then commit per T024's convention:
    one commit per repository, cairn's carrying `Closes F072`.

# Boundaries

* **Do not judge the imported friction.** This task ships the machine;
  the first pass is the maintainer's, with approval. An instruction edit
  in this diff is out of scope even when the recurrence is obvious — and
  the eight-origin gate item is the one that will be tempting.
* **The friction group is read-only.** No `new`, no `judge`, no ledger
  write. The ledger is written by the skill, by hand, like every other
  record here.
* **No clustering and no filtering in the command.** It does not read
  opinions out of the ledger beyond `judged`, and it never hides a
  dismissed item that recurred — that is the case the whole design is for.
* **One inbox.** Do not add a per-tool or per-skill subdirectory, and do
  not let a report carry a "which tool owns this" field.
* **No empty reports**, and no command that creates one.
* **P003 is corrected, not re-decided.** The sentence naming
  `50-result.md` changes and `binds` grows; `rationale`, `alternatives`
  and the decision itself are untouched.
* **The 17 archived results lose exactly their Friction section**, its
  heading, and a separator left dangling by the removal. Nothing else in
  those files is edited.
* **Nothing in the product.** No `frontend/`, no `backend/`, no product
  document.
* **The store stays outside every checkout.** Do not add it to a
  repository, and do not work around that with an ignore rule.
* **Do not restate the retro's rules in the skill.** The format lives in
  `doc/friction/00-RULES.md`; P003 carries the ladder; `task-create`
  carries how a task is made.

# Definition of done

Documentation and Python. No Flutter and no Gradle gate applies here —
this task changes nothing the product builds — and they are not to be run.

```sh
# cairn
python3 -m unittest discover -s bin/tests            # green, incl. friction
../cairn/bin/cairn friction list --paths | wc -l              # 17 before the first
                                                     # pass judges anything
../cairn/bin/cairn friction list | tail -1                    # "17 pending, 0 judged"
../cairn/bin/cairn friction list --all --paths | wc -l        # 17
grep -c "^judged: \[\]" "$(../cairn/bin/cairn friction store)" 2>/dev/null || \
  grep -c "judged" <store>/ledger.yml                # the ledger exists
ls doc/friction/00-RULES.md skills/workflow-retro.md doc/reference/friction.md
grep -n "50-result" doc/principles/P003-*.md         # nothing
awk '!/^\|/ && length > 80' skills/workflow-retro.md # nothing: prose wraps

# roady
grep -rn "Friction" doc/instructions.md doc/schema.yml doc/00-RULES.md \
        skills/task-execute.md                       # only pointers to the
                                                     # inbox, no section row
grep -n "^      - Friction" doc/schema.yml           # nothing
python3 -m unittest discover -s bin/tests            # green

# keepclone
grep -n "friction" CLAUDE.md .cairn/cairn.yml        # both name it
../cairn/../cairn/bin/cairn adr check && ../cairn/../cairn/bin/cairn arch check   # clean

# keepclone-roadmap
grep -l "^#\+ Friction" tasks/archive/*/50-result.md | wc -l    # 0
../cairn/roady/../cairn/roady/bin/roady task check                  # tree and status agree
```

Two checks are judgement and have no command: that each imported report's
body is what the result said, word for word — verified by diffing before
the section is removed, not after — and that the skill reads as a session
script rather than a specification of the format it points at.

# Risks

| Risk | What shows it |
| --- | --- |
| The gate's `17` is asserted rather than derived | It is derived: `grep -l "^#\+ Friction" tasks/archive/*/50-result.md \| wc -l` says 17 before the migration and 0 after, and the report count is the same number |
| The migration silently drops or reflows an item | The body diff runs before the section is removed; a mismatch stops the step |
| The command grows an opinion | Any read of `items:` in `friction/`; only `judged` is read |
| The skill turns into a second copy of the rules page | `grep -c "frontmatter" skills/workflow-retro.md` finds the format spelled out rather than the page named |
| A retro pass edits code because prose was not enough | The skill's boundary says code becomes a task; the pass note names the task id instead of a diff |
| Reports pile up unjudged and the pass is never run | The chat line at the end of a session is the prompt; if that stops happening, it is itself friction for the next pass |
| The store is lost with a machine | Accepted deliberately: the value is in the tools and the skills, which are in git. A lost inbox costs context, not capability |
| Three commits, and one of them never lands | T024's convention: the cairn commit carries the footer, the others name the id; the result lists all three shas |
