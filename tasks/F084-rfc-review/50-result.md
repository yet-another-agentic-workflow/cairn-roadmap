# F084 — result

## Commit

Committed on branch `feat/F084-rfc-review` in the cairn repository, cut
from e310145, as the lead asked. Tip: 5a385e1.

```text
ab08754 feat(rfc): let an agent review an rfc from the project's perspectives
8e5498e feat(rfc): give the reviewing agent one short skill to follow
fffb8fd doc(rfc): say where perspectives live and how a review is counted
5a385e1 feat(rfc): record a verdict in a human's name, and say who wrote it   (Closes F084)
```

Store changes, uncommitted, for the lead to commit and mirror (the
commit names F084 in its body, without a keyword):

```text
rfcs/vocabulary.yml   new: the five signals and five perspectives
00-RULES.md           rfc review, rfc outcomes, rfc verdict, rfc signed
                      in the RFC section and in the writers list
schema.yml            rfc -> reviewer -> optional_fields -> recorded_by
```

Proposed store commit message:

```text
chore(roadmap): give rfcs a vocabulary and name the review writers

The store's RFCs now have the ten words rfc check compares, the
rules name rfc review and rfc verdict among the writers, and a
reviewer row may say who recorded it. Part of F084.
```

## Summary

A lead that is unsure had two ways out: decide alone, or ask the
maintainer. Now an RFC can be reviewed by one fresh agent from the
perspectives the project writes down, and the review is a record:

- `roady rfc perspective <name>`: where the project's file for one
  perspective is (`doc/perspectives/<name>.md` in the repository).
- `roady rfc review <ID>`: an agent's verdict, comment and date written
  into the pending agent row the lead added; never a human's row, never
  a filled row; commits the RFC's directory alone.
- `roady rfc outcomes`: per reviewed RFC, `changed` or `unchanged`, and
  `N reviewed · M changed`.
- The skill `rfc-review` (54 lines): one agent, one RFC, one numbered
  answer per question of each perspective file.
- Phase 7 (added by the lead): `recorded_by` on a reviewer row, `roady
  rfc verdict` for a human's row, `roady rfc signed`, and `rfc show`
  printing who recorded a human's verdict.

Where to look first: `roady/bin/roady_lib/rfc/rows.py` (the one
writer that re-emits YAML, and its read-back proof), then
`review.py` and `verdict.py` (which row each may fill).

## Acceptance Criteria

| Criterion | Evidence | What it showed, and on the base |
| --------- | -------- | ------------------------------- |
| A skill `rfc-review` says how one agent reviews an RFC from the perspectives named in it; only that agent loads it | `roady skills list` lists `rfc-review`; test_skills.py `TheReviewSkillTest` (listed, at most 60 lines, no `/` and no task id, names `rfc show`, `rfc path`, `rfc perspective`, `rfc review`, forbids a human's row); mutations M25-M27; `git grep rfc-review` at the tip | 54 lines. On the base `skills list` shows six task skills and no `rfc-review`; `git grep rfc-review` on e310145 finds 0 lines. At the tip every mention is the skill itself, its tests, or a page saying the reviewing agent follows it; `roadmap next` does not report it |
| The vocabulary where F083's checker reads it; example perspective files in the fixture | `roady/bin/roady rfc check` in cairn; test_rfc_perspective.py `TheVocabularyTest`, `TheFixtureFilesTest`, `WhereTheFileIsTest`; M21, M22, M01-M03 | In cairn, on the base: "note: rfcs/vocabulary.yml is not there; signals and perspectives are not compared". Now: no note, "0 RFCs read". In a fixture-schema store the ten words give 0 warnings and `urgent` / `security` still warn. Four files, each `# <name>`, 2-4 lines of "Cares about", 3-5 numbered questions; `rfc perspective` finds them and names them when a name has none. On the base `rfc perspective` is "invalid choice" |
| A command counts how often a review changed the outcome | test_rfc_outcomes.py, 4 tests over 11 RFCs; M16-M20 | No agent row or only pending: not counted. Agent reject: changed. Answer other than recommendation: changed. Both: counted once, both named. Accept or questions with the same answer or none: unchanged. Human reject alone: unchanged. Unreadable header named on stderr, the rest counted, nothing written. On the base `rfc outcomes` is "invalid choice" |
| The reference says where a project puts its perspective files and how one is changed | Reading of roady/doc/reference/rfc.md, sections "Perspectives", "Reviews", "rfc outcomes" | It says: `doc/perspectives/<name>.md` from the repository root; the three-part shape; "A perspective changes only through an RFC whose required reviewer is the maintainer, `kind: human`"; "No tool enforces this"; a project's first set comes the same way; "changed" defined in a table exactly as `outcomes.py` computes it; "It reads the headers as they are now. That makes it a lower bound". None of these sections exist on the base |

Plan claims for `rfc review` (phase 3), test_rfc_review.py, 22 tests,
mutations M04-M15, M23, M24:

- fills exactly one pending row with the verdict, the comment and
  today's date (the test accepts the date before or after the run, so
  midnight cannot fail it);
- each refusal exits 2, prints nothing on stdout, and leaves both files,
  HEAD and `git status` unchanged: `pending`, `maybe`, an empty comment,
  an unknown perspective (naming the pending agent rows), two pending
  rows, each of the five states other than draft and proposed, an RFC
  with an error after the write;
- a human's row is refused for each of its four verdicts; with a human
  and an agent row of one perspective, the agent's is filled and the
  human's unchanged;
- a second review of a filled row is refused and the earlier `reject`
  stays;
- on a hand-written header (comments, a quoted title, a folded `why`, a
  human's block comment with quotes and an em dash, a blank line and a
  comment after the block) every line outside the `reviewers:` block is
  byte for byte the same, the other rows read back equal, the human's
  words read back equal, and a comment with quotes, a colon, `#` and
  line breaks reads back as given;
- the commit holds `00-meta.yml` and `10-body.md` of that RFC only;
  another RFC's staged file stays staged and its unstaged edit stays
  unstaged; `carried` and `left nothing` are printed;
- after the write `rfc check` reports `0 errors, 0 warnings`.

## Phase 7: verdicts in a human's name

Added by the lead on the maintainer's decision of 2026-10-04.
test_rfc_verdict.py, 22 tests through the real entry point; mutations
M28-M43.

| Asked for | Evidence | What it showed |
| --------- | -------- | -------------- |
| a. `recorded_by` on a row; a human verdict without it is an error; agent rows do not need it | `RecordedByIsCheckedTest`; M28-M31, M43 | a human `questions` without it: "reviewers[1] is a human's questions with no recorded_by; say who wrote it", 1 error. A pending human row, an agent's `reject`, and a human `reject` with it: 0 errors. A store whose schema lacks the key: 0 errors (see Follow-up). Fixture RFC004 now carries `recorded_by: lead`; without it test_rfc_check fails |
| b. `rfc verdict`, human rows only, commits that RFC alone, subject says in whose name and by whom, words kept | `TheWriterTest`, `TheWriterRefusesTest`; M32-M36, M42 | fills verdict, date, `recorded_by`; prints `pending -> accept, recorded by lead`. Subject: `chore(roadmap): record maintainer verdict on RFC001 in a human's name, by lead`. Commit holds that RFC's `00-meta.yml` only; another RFC's staged and unstaged edits stay. Words with `"`, `:`, `#` and two line breaks read back equal, and `rfc show` prints the `#` line. Refused, exit 2, nothing written: an agent's row, a perspective with no row, two human rows, an empty `--recorded-by`, `pending`, an accepted RFC. `rfc review` still refuses the human's row |
| c. `rfc show` prints who recorded a human verdict | `ShowSaysWhoRecordedItTest`; M37, M38 | `maintainer (human)  required  accept 2026-10-04, recorded by lead`; an agent's row never shows it |
| d. `rfc signed` | `SignedTest`; M39-M41 | three human verdicts on two RFCs, newest first, with `chose B` on the accepted RFC's accept only, and `recorded by`; pending human rows and agent rows not listed; none prints one line and leaves `git status` empty |
| e. Reference page and toolbox | rfc.md sections "What `human` in a record guarantees", "rfc verdict", "rfc signed"; toolbox rows; test_toolbox.py | The paragraph says `human` is "a trace, not a lock", what it guarantees and that it does not prove a person typed the row. test_toolbox.py fails without the two rows (it did, before they were written) |

On the base `rfc verdict` and `rfc signed` are "invalid choice".

## Changes

```text
roady/bin/roady_lib/rfc/
  perspectives.py  new: the perspective directory, one file's path, or
                   the refusal naming the files there are
  rows.py          new: the rules every verdict meets, the reviewers
                   block rewritten and read back, the commit
  review.py        new: which pending agent row an agent's review fills
  verdict.py       new: which human row a verdict in a human's name fills
  outcomes.py      new: reviewed and changed, as functions of headers
  signed.py        new: every human verdict, newest first
  cli.py           perspective, review, outcomes, verdict, signed
  checking.py      AGENT, PENDING, RECORDED_BY; the recorded_by rule
  flow.py          errors_as(changed RFC), used by errors_after and rows
  layout.py        ", recorded by <who>" on a human's verdict
  loading.py       reviewer_of public; reads recorded_by
  model.py         Reviewer.recorded_by
  waiting.py       PENDING from checking
  __init__.py      the group's docstring names the new commands
roady/bin/roady_lib/documents.py   emit and Block: block style for text
roady/skills/rfc-review.md         the skill, 54 lines
roady/bin/tests/
  test_rfc_review.py, test_rfc_outcomes.py, test_rfc_perspective.py,
  test_rfc_verdict.py              new
  test_skills.py                   TheReviewSkillTest
  test_roadmap_option.py           the five commands' minimal arguments
  rfc_store.py                     human_accept()
  test_rfc_state.py, test_rfc_check.py, test_rfc_show.py
                                   human verdicts carry recorded_by
  project/doc/perspectives/        user, engineering, cost, vision
  project/doc/roadmap/schema.yml   recorded_by
  project/doc/roadmap/rfcs/RFC004-share-a-note/00-meta.yml
                                   recorded_by: lead
roady/doc/reference/rfc.md         perspectives, reviews, the vocabulary
                                   words, five commands, `human`
roady/doc/reference/skills.md      not only task procedures; examples
roady/doc/toolbox.md               five rows; the skills row
roady/README.md                    command tree, exit codes, skills row
roady/CLAUDE.md                    the writers list
```

## Tests

| Check | Result |
| ----- | ------ |
| roady suite, `uv run --python 3.11 --with pyyaml -m unittest discover -s bin/tests` from roady/ | 841 tests OK (base 778 OK) |
| cairn suite, the same from the root | 645 tests OK (base 645 OK) |
| `bin/cairn adr check` | no findings |
| `roady/bin/roady rfc check` in cairn | `0 RFCs read: 0 errors, 0 warnings`, no vocabulary note (base: the note) |
| mutations | 43 distinct, each made a test fail; 13 re-run after the code moved to rows.py, all failed again (40-log.md) |
| by hand | a review on a git copy of the fixture: the diff was the filled row's three new lines and the changed verdict line |

The pre-commit hook ran both suites on each of the four commits; all
passed.

## Documentation

Updated: rfc.md, skills.md, toolbox.md, README.md, roady/CLAUDE.md, the
store's 00-RULES.md (uncommitted). Left alone: cairn's CLAUDE.md
("`roady/skills/` has the task activities") is F085's (row 15); cairn's
`workflow-retro` skill (row 16). No perspective file was written for
cairn or keepclone (row 13).

## Follow-up

- keepclone's mirrored `00-RULES.md` (and its schema.yml, if its RFCs
  are to carry `recorded_by`) differ from cairn's until mirrored.
- A store whose schema has no `recorded_by` is not asked for it by the
  checker. Such a store's human verdicts stay unchecked until its
  schema gains the key; the lead may want to add it to keepclone's
  store when mirroring.
- `workflow-retro` does not run `rfc outcomes` yet (row 16).
- cairn's CLAUDE.md still says `roady/skills/` has the task activities
  (row 15, F085).
- The lead's skill should carry the rule "read the exact row back to
  the maintainer and write it only after their yes" (the maintainer's
  decision, item 1); not written here.

## Steps the lead took over

- `roady task start` and `roady task review`: not run; the status is
  the lead's.
- The commit: made on the task branch in this worktree; never pushed
  or merged.
- The store edits: made in the store, left uncommitted for the lead.
