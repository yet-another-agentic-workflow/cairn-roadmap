# F083 — log

Executed under a lead. The lead set the branch base (f0659cf), the
commits on the task branch, and took over every status command; see
50-result.md.

## Assumptions, checked before the first edit

- No file under roady/ mentions RFCs: holds. "No file in cairn's store
  mentions RFCs": broken, but only literally. The task records of F081,
  F083, F084 and F085 mention them; no schema, rule or tool file does.
  Nothing to adapt.
- cairn's store has no rfcs/ and no `rfc:` key; nor has the fixture's:
  holds.
- task/ids.py claims names through `task_id_in` (one letter, then
  digits) and `sweep` has no parameter for it: holds.
- task/cli.py exports report_committed and report_left;
  transition.titled_message exists: holds.
- fields.set_field raises TaskError with "a task's" in its message:
  holds (the no-line refusal; the two-line one says "the task's").
- roady_lib/cli.py GROUPS holds three groups: holds.
- test_toolbox.py REFERENCE_PAGES lists three pages: holds.
- `bin/cairn context` fails with "declares no registries": holds.
- keepclone's store schema.yml differs from cairn's: holds, but not
  for the reason given. Neither says `cairn task` where the other says
  `roady task`; both say `roady task` three times. They differ in the
  components vocabulary (keepclone's has core, mobile, web, ...). Read
  only; nothing done with it.

## Baseline, before the first edit

- cairn suite: 645 tests, OK.
- roady suite: 692 tests, OK.
- `bin/cairn adr check`: "No findings", exit 0.
- `roady/bin/roady rfc check`: argparse refuses, "invalid choice:
  'rfc'", exit 2.

## Where the work left the plan

- The schema shape differs from the plan's sketch in three places, all
  to keep the meaning in data: `flow:` holds a `description:` and the
  states under `moves:`; a field compared against the vocabulary says
  so with `vocabulary: signals` (or `perspectives`) instead of a type
  named `list<signal>`; a structure (option, reviewer, answer) is found
  by the type that names it, `list<option>`, `answer|null`.
- The checker has four errors veto row 11 does not list: a list field
  that is not a list, a single value that is a list or a mapping, a
  structure that is not a mapping, and an empty `id`. Without them a
  header of the wrong shape would crash the checker instead of being a
  finding.
- The board for `blocks` and `tasks` is the directory names under
  `tasks/`, every tier, not `load_roadmap`. This answers the plan's risk
  "a store without tasks": every task id an RFC names is then not on
  the board, an error; nothing raises. Tested.
- The options in `rfc show` are stacked: the key and the summary on one
  line, `gains` and `costs` on the lines under it. The plan's target
  put gains and costs as columns of one row; with real sentences that
  row is over 120 characters and wraps in a terminal. The order and the
  marks are the plan's. This is a layout choice the lead may veto.
- Paths are printed through `task/paths.repository_relative`, not
  `Configuration.relative`. A test running from a checkout beside the
  store found that `relative` prints `../roadmap/rfcs/...` (the
  lexical-prefix case `repository_relative`'s docstring describes).
- Files the plan did not list: `rfc/writing.py` (the commit and the
  carried/left reading both writers share), `bin/tests/rfc_store.py`
  (a temporary store for the four rfc suites), and
  `bin/tests/test_roadmap_option.py`, whose table must name every
  command's minimal arguments.
- `task/ids.py`'s `sweep` default is `None`, meaning `task_id_in`,
  because `task_id_in` is defined below `sweep` in the module.
- The worktree's pre-commit hook ran both suites and `task check` on
  every commit; all five passed it.
- The store's `schema.yml` and `00-RULES.md` are edited and left
  uncommitted for the lead, as the brief says. Only F083's hunks are in
  their diff (267 and 33 lines). keepclone's mirrored `00-RULES.md` and
  `schema.yml` now differ from cairn's until the mirror is made (veto
  row 19).

## Mutations

Each run: a copy of roady/ in the scratchpad, one edit applied, the
named test file run with `uv run --python 3.11 --with pyyaml -m
unittest discover -s bin/tests -p <file>`. 41 mutations, 41 killed.

| # | Mutation | Killed by |
| - | -------- | --------- |
| M1 | closed sets never judged | 6 tests in test_rfc_check (state, kind, role, verdict, empty state) |
| M2 | a vocabulary word is an error, not a warning | 3 vocabulary tests |
| M3 | 2 options counted as too few | the 2/3/4 options test, and 8 others |
| M4 | accepted ignores required reviewers | accepted without a required accept |
| M5 | accepted ignores a missing answer | accepted without an answer |
| M6 | an option key never looked up | recommendation and answer.chosen tests |
| M7 | a task id never looked up on the board | blocks/tasks tests, store without tasks |
| M8 | an absent vocabulary compares every word | absent file test |
| M9 | a comment loses its line breaks | the quotation-marks test |
| M10 | an unreadable header stops the load | the unreadable test (error) |
| M11 | errors exit 0 | 6 exit-code tests |
| M12 | the vocabulary note printed per key | "says so once" test |
| M13 | a duplicate option key passes | duplicate key test |
| M14 | an id two directories claim passes | duplicate id test |
| M15 | an unknown key passes | unknown key test |
| N1 | the next id fills a gap | one-past-the-highest test |
| N2 | the sweep ignores the claim it is given | next id test, task dir never an RFC claim |
| N3 | an RFC claim takes any letters and digits | task dir never an RFC claim |
| N4 | an empty list key written with nothing | only id, title, draft filled |
| N5 | --dry-run writes anyway | dry run writes nothing |
| N6 | the new commit takes the whole store | commits the new directory alone |
| N7 | a new RFC not written as draft | skeleton tests |
| N8 | the body leaves out the headings | body headings test |
| S1 | any move between known states allowed | 35 subtests of the 49-pair test |
| S2 | the state it has is refused | 9 same-state subtests |
| S3 | the rules after the move not read | both accepted-refusal tests |
| S4 | the rules read before the move | both accepted-refusal tests |
| S5 | a refusal writes the state anyway | 35 subtests (file and HEAD unchanged) |
| S6 | the state commit takes the whole store | directory-alone test, no-edit test |
| S7 | a move rewrites the header through YAML | only the state line changes |
| W1 | waiting ignores the state | both waiting tests |
| W2 | waiting takes any human verdict | the waiting list test |
| W3 | waiting takes an agent's pending | the waiting list test |
| W4 | the counts line names the blocked ids | counts-without-id, order |
| W5 | options before reviewers | the order test |
| W6 | the recommendation not marked | rec and chosen marks |
| W7 | a reviewer without its kind | perspective (kind) test |
| W8 | accepted without a human never shown | attention test |
| W9 | attention shown for every RFC | 3 no-attention tests |
| W10 | a comment keeps its first line only | comment-lines, nothing-cut |
| W11 | related records count related alone | counts test, order |

N2 was first run against the whole suite by mistake; in the copy
outside git, unrelated tests errored. Rerun against test_rfc_new.py
alone: killed by 2 tests.

## Rebased onto 8600218

The lead asked for the branch to be rebased onto main after F081
landed. `git rebase 8600218` met no conflict. F081's edits to the
toolbox, CLAUDE.md and the skills say nothing that the RFC docs
contradict. After the rebase: cairn 645 OK, roady 765 OK, `adr check`
no findings, `rfc check` on the store exit 0. The new tip is 8d2ce05.
The lead accepted the stacked options layout in `show`.

## Review round 1

All fixes are in one commit, e310145, on top of 8d2ce05. It has no
footer; `Closes F083` stays on 8d2ce05.

1. Defect, fixed. `_acceptance` now reports `accepted with an empty
   answer.<chosen|rationale|date>` for each empty part. That `chosen`
   names an existing option was already the `option_key` rule, in any
   state; it is now also tested through `rfc state`. Tests:
   test_rfc_check `test_accepted_with_an_answer_of_empty_parts_is_an_error`;
   test_rfc_state `test_an_answer_of_empty_parts_refuses_accepting`
   (exit 2, HEAD unchanged) and
   `test_an_answer_naming_no_option_refuses_accepting`. Mutations R1a
   and R1b (the empty-part check removed) are caught by the first two.
2. Test added: `test_a_required_agent_still_pending_refuses_accepting`.
   Mutation R2 (the required rule limited to humans) is caught.
3. Test added: `test_accepted_with_a_human_and_an_agent_needs_no_attention`.
   Mutation R3 (`all` replaced by `any`, so "no human" means "an
   agent is present") is caught.
4. Test added: `test_proposed_with_only_agents_needs_no_attention`.
   Mutation R4 (the accepted condition dropped) is caught.
5. Tests added in test_rfc_new and test_rfc_state:
   `test_another_rfcs_staged_and_dirty_files_stay_out`. Another RFC
   has a staged body and an unstaged header edit; the commit holds
   only the RFC written, and the other RFC's files stay staged and
   modified. Mutations R5a and R5b (the commit takes ".") are caught.
6. By design one RFC's error does not refuse another RFC's move. The
   filter was the header path only; it is now `checking.errors_in`,
   which takes any file in the RFC's directory (so a missing body
   counts too). `rfc show` and `rfc state` both use it. The reference
   page says this under `rfc state`. Test added:
   `test_another_rfcs_error_does_not_refuse_this_move`. Mutation R6
   (every error in the store counted) is caught.
7. Test added: `test_a_title_needing_quoting_reads_back_unchanged`.
   The title has a colon, `#`, double and single quotes and a
   backslash; it parses back equal and `show` prints it equal.
   Mutation R7 (title written unquoted) is caught.
8. The example claimed relative paths for the new files. A run from a
   checkout with `store: ../roadmap` prints them absolute, as `task
   path` does, while the commit line says `../roadmap: committed`
   (the task writers' `report_committed`). The example now shows that
   output. The behaviour is unchanged, because it matches `task path`.
9. README's exit-code paragraph and roady/CLAUDE.md's writers
   paragraph are rewrapped; my earlier edit had left one 103- and one
   114-character line. toolbox.md: every section boundary on the page
   is a doubled `---`, eight times, from before F083, and the new
   section follows that. I found no `---` the RFC section adds beyond
   the page's pattern, so I left it.
10. A vocabulary key that holds anything but a mapping (an empty key
    reads as an empty mapping) now raises RfcError naming the key, so
    `rfc check` exits 1. Test:
    `test_a_vocabulary_key_holding_a_list_is_malformed`. Mutation R10
    (skip the key) is caught.
11. An id named twice in any list whose type ends in `_id` (`tasks`,
    `blocks`, `related`) is a warning. `Rfc.blocked` counts each task
    once, for `show` and `waiting`. Test:
    `test_an_id_named_twice_warns_and_is_counted_once`. Mutations R11a
    (no warning) and R11b (counted twice) are caught.
12. A missing `10-body.md` is an error at that file's path. Test:
    `test_a_missing_body_is_an_error`. Mutation R12 (body always
    present) is caught.

Not touched, as the lead said: any further protection of a `kind:
human` row.

Mutations re-run: the 13 new ones, and all 41 earlier ones against the
changed code, so 54 in all, every one caught. Two old mutation texts
were updated to match the current lines: M10, after `Unreadable`
gained `name`, and W4, after `blocks` became `blocked`.
After the commit: cairn 645 OK, roady 778 OK, `adr check` no findings,
`rfc check` on the store exit 0. The tip is e310145.

## Review round 1, closed by the lead

Tip after the round: `e310145`. The same reviewer re-checked it and
accepted; one mutation survives (a directory named `RFC001x` claims
the id), not load-bearing. The reviewer's signal, that nothing
proves a `kind: human` row came from a human, is with the maintainer
and is not part of this task.
