# F083 — result

## Commit

On branch `feat/F083-rfc-record` in the cairn worktree, on 8600218
(main after F081), committed as the lead asked (one commit per phase,
not pushed, not merged):

```text
9ecbf3e feat(rfc): read a question for the maintainer against the store's schema
3ed8b6e feat(rfc): give a new rfc the next free id and commit it alone
6e26101 feat(rfc): move an rfc only along the maintainer's flow
f71b6a3 feat(rfc): list what waits for the maintainer and show one rfc
8d2ce05 doc(rfc): say which rfc command answers which question   (Closes F083)
e310145 fix(rfc): refuse an accepted rfc whose answer is empty, and prove the rest
```

e310145 answers review round 1 and has no footer; each finding is
answered in 40-log.md, "Review round 1".

Proposed for the store, where `schema.yml` and `00-RULES.md` are edited
and left uncommitted for the lead:

```text
chore(roadmap): give the store the rfc format and its rules

schema.yml gains the rfc section roady's rfc group reads and rfcs/ in
its layout; 00-RULES.md says how an RFC is written and moved, and
names the two new writers. The roady side is F083.
```

## Steps the lead took over

- The branch base (f0659cf), and committing on the task branch.
- Every status command: no `roady task start` or `roady task review`
  was run for F083; this file and 40-log.md are uncommitted in the
  store.
- Committing the store's `schema.yml` and `00-RULES.md`, and mirroring
  them to keepclone's store (veto row 19).

## Summary

A question for the maintainer is now a record: a directory under the
store's `rfcs/`, its header read against a new `rfc:` section of the
store's `schema.yml`. A new group, `roady rfc`, has six commands:

```yaml
new:     the next free RFC id across every tree and branch; the skeleton;
         committed alone
path:    the directory of an id
check:   the header against the schema; errors exit 2, warnings exit 0
waiting: the proposed RFCs a human reviewer has not answered
show:    one RFC in the fixed layout
state:   a move along the schema's flow, refused off the flow or into an
         error; committed alone
```

Task behaviour is unchanged: `sweep` takes what a directory name claims
and defaults to the task pattern. The board never reads `rfcs/`.

Where to look first: `rfc/checking.py` (the rules), `rfc/flow.py` (the
refusals), `rfc/layout.py` (what the maintainer reads). The deviations
from the plan are in 40-log.md, "Where the work left the plan"; the
stacked options layout in `show` among them, which the lead accepted.

## Changes

```yaml
roady/bin/roady_lib/rfc/:
  __init__.py:  what the group is for, and that it does not touch the board
  errors.py:    RfcError
  schema.py:    the rfc: section as data; refuses naming a missing key
  model.py:     Rfc, Option, Reviewer, Answer, Unreadable, Records,
                Vocabulary, Finding
  loading.py:   the RFCs (an unreadable header carried), the vocabulary,
                the board's task ids from directory names
  checking.py:  every rule; the meanings of accepted, human, required,
                accept
  ids.py:       the RFC id pattern from the prefix, the sweep, next free
  new.py:       allocate and render, then the one write
  writing.py:   the pathspec commit of one RFC directory, and the
                carried/left reading
  flow.py:      plan a move, its refusals, perform it
  waiting.py:   the maintainer's list
  layout.py:    the show text
  cli.py:       the six commands
roady/bin/roady_lib/cli.py:       GROUPS gains rfc
roady/bin/roady_lib/task/ids.py:  sweep takes claimed_by, default the task pattern
roady/bin/roady_lib/task/fields.py: refusal says "a record's" field
roady/bin/tests/:
  rfc_store.py:          a temporary store from the fixture's schema
  test_rfc_check.py, test_rfc_new.py, test_rfc_state.py,
  test_rfc_show.py:      the claims of the checklist
  test_roadmap_option.py: minimal arguments for the six commands
  test_toolbox.py:       REFERENCE_PAGES gains reference/rfc.md
  project/doc/roadmap/schema.yml: the rfc section and rfcs in the layout
  project/doc/roadmap/rfcs/: vocabulary.yml and RFC001-RFC004
                         (proposed waiting; accepted by agents only;
                         draft; proposed with the human's questions)
roady/doc/reference/rfc.md: new
roady/doc/toolbox.md, roady/README.md, roady/bin/roady, roady/CLAUDE.md
store (uncommitted): schema.yml, 00-RULES.md
```

## Tests

Final runs at e310145, from the repository root:

| Check | Result |
| ----- | ------ |
| `uv run --python 3.11 --with pyyaml -m unittest discover -s bin/tests` | 645 tests, OK (baseline 645) |
| same, from `roady/` | 778 tests, OK (baseline 692; 86 new) |
| `bin/cairn adr check` | no findings, exit 0 |
| `roady/bin/roady rfc check` (cairn's store, edited schema) | `note: rfcs/vocabulary.yml is not there; signals and perspectives are not compared`, `0 RFCs read: 0 errors, 0 warnings`, exit 0 |

54 mutations of the code behind the load-bearing tests, all killed:
41 from the first run and 13 from review round 1. All 54 were run
again against e310145. The tables are in 40-log.md.

## Evidence per acceptance criterion

**1. roady creates an RFC with the next free id, and a checker reads
every RFC against the schema: closed sets are errors, vocabulary and
option count are warnings, the rules across fields hold.**

- test_rfc_new `test_the_id_is_one_past_the_highest_anywhere_and_gaps_stay`:
  RFC001 on main, RFC007 on another branch, RFC003 only in the working
  tree; `rfc new --dry-run` answers `RFC008: next free; 1 branch and 1
  working tree claim 3 ids`. Mutations N1, N2 fail it.
- `TasksAndRfcsClaimApartTest`: with `tasks/RFC042-not-a-task` and
  `rfcs/F050-not-an-rfc` present, the task sweep claims F001, F002 and
  the RFC sweep RFC009; `task new --dry-run` still gives F003. N2, N3.
- `TheSkeletonTest`: header keys equal the schema's in order; only id,
  title and `draft` are filled; body headings are the schema's. N4, N7,
  N8. `WritingTest`: dry run writes nothing (N5); a run commits only the
  two new files while a staged and an untracked file stay as they were,
  and prints `carried 00-meta.yml, 10-body.md` / `left nothing` (N6).
- test_rfc_check: state, kind, role, verdict outside their sets are
  errors and `rfc check` exits 2 (M1, M11); a signal or perspective
  outside the vocabulary is a warning and exits 0 (M2); 1 and 5
  options warn, 2-4 do not (M3); accepted without an answer, or with a
  required reviewer not at accept, is an error, with both it is not
  (M4, M5); recommendation and answer.chosen naming no option are
  errors (M6); a task id not on the board is an error, also in a store
  with no tasks (M7); an absent vocabulary compares nothing and stderr
  says so on one line (M8, M12); a comment with quotation marks in a
  `|` block loads unchanged (M9); an unreadable header is a finding and
  the next RFC is still checked (M10); a missing `10-body.md` is an
  error (R12); an id named twice in `tasks`, `blocks` or `related`
  warns and is counted once (R11a, R11b); a vocabulary key that is not
  a mapping stops the check with exit 1 (R10).
- A new RFC's commit leaves another RFC's staged and modified files as
  they were (R5a). A title with a colon, `#`, quotes and a backslash
  reads back unchanged (R7).

**2. A state changes only along the flow; any other change is
refused.**

- test_rfc_state `test_every_listed_move_is_made_and_every_other_refused`:
  all 49 pairs; listed and same-state moves exit 0 and write the
  state; the rest exit 2 with the file and HEAD unchanged (S1, S2, S5).
  `test_the_fixture_declares_the_maintainers_flow` pins the table to
  the plan's flow. proposed → stale and stale → proposed are refused,
  stale → draft is made.
- Accepting is refused, naming the rule, when there is no answer, an
  answer with an empty chosen, rationale or date (R1a, R1b), an answer
  naming no option, or a required reviewer, human or agent, not at
  accept (S3, S4, R2). Another RFC's error does not refuse this move
  (R6). A move changes only the `state:` line (S7) and commits the
  RFC's directory alone, beside another RFC's staged and modified
  files, printing carried and left (S6, R5b).

**3. One command lists the proposed RFCs whose human reviewer has not
answered, one line each, with how many tasks each blocks.**

- test_rfc_show `test_only_proposed_rfcs_a_human_has_not_answered_are_listed`:
  of seven RFCs (a draft; humans at questions, accept, reject; agents
  only; two waiting) the output is exactly
  `RFC001  blocks 2 tasks  Keep deleted notes` and
  `RFC010  blocks 1 task   Also waits` (W1, W2, W3). Nothing waiting is
  one line, exit 0.

**4. One command shows an RFC in the fixed layout: title, why, counts
without ids, reviewers, options with the recommendation marked.**

- `TheLayoutTest` on the fixture's RFC001: the parts come in the order
  title, why, counts, Reviewers, Options (W5); the counts line is
  `proposed · blocks 2 tasks · 2 related records` and matches no id
  pattern (W4, W11); `A (rec)` marks the recommendation (W6); a
  reviewer reads `maintainer (human)` (W7); both lines of a two-line
  comment print, the second under the first (W10). Long and three-line
  values print whole.

Rendered, `roady/bin/roady rfc show RFC001` in the fixture project:

```text
RFC001  Keep deleted notes for thirty days
why     Users lose notes they deleted by mistake, and nothing brings them back.
proposed · blocks 2 tasks · 2 related records

Reviewers
  maintainer (human)   required  pending
  engineering (agent)  optional  accept 2026-10-04  Storage cost is small. "Thirty days" is what the
                                                    other note apps do, so nobody has to learn it.

Options
  A (rec)  Thirty days
           gains  A note deleted by mistake comes back within a month.
           costs  Thirty days of storage for every deleted note.
  B        Forever
           gains  Nothing is ever lost.
           costs  Storage grows without bound, and "deleted" stops meaning it.
```

**5. An RFC accepted without a human reviewer shows that in the
layout.**

- `NeedsAttentionTest`: the fixture's RFC002, accepted by two agents,
  prints `Needs attention` / `accepted without a human reviewer`
  between the Reviewers and the Options (W8). No such section prints
  for an accepted RFC with a human (W9), for one with a human and an
  agent (R3), or for a proposed RFC with only agents (R4). An error
  finding is listed there; a warning is not.

**6. The reference page and the toolbox say which command answers which
question, and say in two sentences how an RFC differs from an ADR.**

- test_toolbox passes: every rfc command has a row and
  `reference/rfc.md` is linked from the toolbox.
- Read: `roady/doc/reference/rfc.md` opens with, and the toolbox's
  section "What does the maintainer owe an answer to?" carries, the two
  sentences "An RFC is a question — its options, the reviewers'
  verdicts and, once there is one, the answer — and it can stay open.
  An ADR is a lasting rule for the product, kept in the project by
  cairn, and one possible result of an RFC, which then names it in
  `becomes_artifact`." The reference page's table and each toolbox row
  say which question each command answers.

## Documentation

- New: `roady/doc/reference/rfc.md` — the record, the vocabulary, each
  command, the flow table, the checker's rules, the layout.
- Updated: `roady/doc/toolbox.md` (a section, six rows, four reference
  pages), `roady/README.md` (group table, store layout, command tree,
  structure, exit codes), `roady/bin/roady` (groups, usage, exit
  codes), `roady/CLAUDE.md` (the two writers), the store's `schema.yml`
  and `00-RULES.md` (uncommitted).
- Left alone: `instructions.md` and every cairn file, as the boundaries
  say.

## Follow-up

- keepclone's store `00-RULES.md` and `schema.yml` differ from cairn's
  until the lead or the maintainer mirrors this task's hunks (veto row
  19).
- cairn's store has no `rfcs/vocabulary.yml`; F084 fills it. Until then
  `rfc check` there compares no word and says so.
