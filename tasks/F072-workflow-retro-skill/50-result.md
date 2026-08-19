# Result — One friction inbox, and a skill that judges it with a memory

# Commit

Four repositories, one commit each. cairn carries the footer; the others
name the id in the body without a keyword.

**cairn** (23 files)

```text
feat(meta): give friction an inbox, and a pass that remembers

Friction was a section of 50-result.md, and a result is handover: read
once by the reviewer, gone by the time anybody could tell whether an
item recurs. Only an executing agent had a home for it at all — an
observation made while preparing had no file to go in.

It goes to one inbox per project now, outside every checkout, one file
per activity that hit it. `cairn friction list` prints what the ledger
has not judged, verbatim and oldest first, and judges nothing itself;
workflow-retro is the pass that does, with the ledger as the memory
that keeps a dismissal from being re-argued every time.

Closes F072
```

**keepclone**

```text
doc(meta): say where friction goes, and record it here

The rule is stated once, in CLAUDE.md, pointing at cairn's rules page
for the shape: record what got in the way, never judge it from inside
the task, and say in chat which it was. The inbox itself is a sibling
directory, named in .cairn/cairn.yml, so every worktree shares one.

Part of F072.
```

**cairn-roadmap** (22 files) and **keepclone-roadmap** (4 files)

```text
doc(roadmap): take friction out of the result and into the inbox

A result is handover, read once; a dismissal has to outlive it. The
recommended sections lose Friction, the workflow's "knowledge that
leaves the task" gains it, and the 19 archived results carrying a
section give it up — one copy each, now in the project's inbox.

Part of F072.
```

# Summary

Friction stops being a section of `50-result.md` and becomes an inbox of
its own: one directory per project, outside every checkout, holding one
report per activity that hit friction and one ledger remembering what a
pass has already decided.

Three things make it work. The **rules page** in cairn says what a
report is and who may write one, and it is the only place the shape is
written down. The **command** — `cairn friction list` — prints what the
ledger has not judged, verbatim and oldest first, and does nothing else:
no clustering, no filtering by opinion, no writes. The **skill**,
`workflow-retro`, is the half that judges, with P003's ladder for the
order of the answer and the ledger for the memory that stops every local
annoyance being re-litigated.

The 20 archived Friction sections were imported and removed, leaving one
copy of each. Nothing in them was judged: this task ships the machine,
and the first pass is the maintainer's.

# Changes

**cairn** — the format, the command, the skill

```yaml
doc/friction/00-RULES.md:    new. what a report is, who writes one, who
                             judges it, what the ledger holds
bin/cairn_lib/friction/:     new group — cli, loading, listing, model
                             and its own errors module
bin/cairn_lib/configuration.py: friction.store, the one key with no
                             default; resolved, because it points out of
                             the repository
bin/cairn_lib/cli.py:        the group joins the tree
skills/workflow-retro.md:    new. the session script: collect, count
                             origins, decide by the ladder, propose,
                             apply, write the memory
doc/principles/P003-…:       the sentence naming 50-result.md now names
                             the inbox; binds gains the three paths
doc/reference/friction.md:   new, the fifth reference page
doc/toolbox.md, README.md:   the question, the two rows, the tree
CLAUDE.md:                   the recording rule, for cairn's own work
roady/skills/task-execute.md: the Friction row and its paragraph go
roady/bin/roady_lib/roadmap/cli.py: its "future command" example was
                             `roadmap friction`, which is cairn's now
```

**keepclone**

```yaml
.cairn/cairn.yml:  friction.store — ../keepclone-friction
CLAUDE.md:         the rule, stated once, pointing at cairn's page
doc/toolbox.md:    the question, routed to cairn's toolbox
```

**both roadmap stores** — identical edits, because the documents are

```yaml
schema.yml:       recommended_sections loses Friction
instructions.md:  the result's sections lose it; "two kinds of knowledge
                  leave the log" becomes three, and the third is
                  friction and where it goes
00-RULES.md:      "Changing this workflow" points at the inbox
tasks/archive/…:  20 results lose their Friction section and nothing
                  else — 19 in cairn-roadmap, 1 in keepclone-roadmap
```

**the two stores, outside every checkout**

```yaml
../cairn-friction:      ledger.yml + reports/, 19 imported
../keepclone-friction:  ledger.yml + reports/, 1 imported
```

# Tests

```text
cairn    python3 -m unittest discover -s bin/tests    356 tests, OK
roady    python3 -m unittest discover -s bin/tests    366 tests, OK
cairn    bin/cairn adr check                          no findings
keepclone ../cairn/bin/cairn adr check                no findings
keepclone ../cairn/bin/cairn arch check               no findings
both stores  roady task check                         no findings
```

`test_friction.py` is 25 tests over a temporary store per test — the
store is outside every checkout, so there is no fixture project to point
at and a temporary directory *is* the shape the command reads. Two of
them carry the design rather than a behaviour: a body comes back as it
was written, whatever markup it carries, and a ledger full of verdicts
changes nothing about what is listed.

The gate, run in cairn:

```text
bin/cairn friction list --paths | wc -l        20
bin/cairn friction list | tail -1              20 pending, 0 judged
bin/cairn friction list --all --paths | wc -l  20
grep -c '^judged: \[\]' "$(bin/cairn friction store)/ledger.yml"    1
grep -n 50-result doc/principles/P003-*.md     nothing
awk '!/^\|/ && length > 80' skills/workflow-retro.md   nothing
```

Nineteen of those twenty are the import; the twentieth is this session's
own report, filed under the rule this task ships. In
`../keepclone-friction` the same three lines read 1.

In the stores, `grep -l '^#\+ Friction' tasks/archive/*/50-result.md`
counted 19 and 1 before the migration and nothing after it.

The migration diffed each report's body against the section still in the
result **before** removing it; a mismatch would have stopped the step.
None did.

No Flutter and no Gradle gate: this task changes nothing the product
builds, and its plan says not to run them.

# Documentation

`doc/friction/00-RULES.md` is the shape, and the only place it is
written down — the skill names it, `CLAUDE.md` points at it, and neither
restates it. `doc/reference/friction.md` says how the two commands work;
`doc/toolbox.md` says why you would reach for them.

P003 was corrected, not re-decided: one sentence and three `binds`
globs. Its rationale, alternatives and decision are untouched.

# Follow-up

* **The first pass has not been run.** 21 reports are pending across
  the two inboxes and none are judged. It is the maintainer's, with approval, and the item in
  eight origins — a done-gate line that cannot fail, cannot run, or
  contradicts its own checklist — is what it will start on.
* **A report is written by hand**, five lines of frontmatter and a
  bullet. Deliberate: if the shape is got wrong twice, P003 says build
  the command then and not before.
* **`passes/` does not exist yet** in either store. The first pass that
  changes something creates it.
* **Nothing enforces the chat line.** "Say which it was, or `friction:
  none`" is prose in `CLAUDE.md`, and prose is the bottom rung. If it
  stops being said, that is itself friction and the next pass will have
  the evidence.
