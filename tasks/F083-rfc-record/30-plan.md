# F083 — plan

Words used below, explained once:

```yaml
store:      the roadmap directory roady reads and writes, a git
            repository of its own. `roady roadmap store` prints it.
            cairn's is a sibling of this checkout
fixture:    roady/bin/tests/project/, the store roady's tests run in
lead:       the session that drives a milestone through subagents
RFC:        one question for the maintainer, its options and its
            answer; the record this task builds
sweep:      task/ids.py's `sweep`, which reads every directory name
            under one path in every working tree and every branch of
            the store's repository
line edit:  task/fields.py's `set_field`, which rewrites one top-level
            `key:` line of a YAML file and nothing else
finding:    one rule an RFC breaks; an error or a warning
```

## Open to veto

The design note (cairn: doc/design-notes/2026-10-04-agency-and-evidence.md,
section "Settled: an RFC is the record between a lead and the
maintainer") is binding. These are the defaults taken where it is
silent. The maintainer was not asked.

| # | Chosen | Alternative | Why |
| - | ------ | ----------- | --- |
| 1 | One RFC is a directory `<store>/rfcs/RFC001-<slug>/` holding `00-meta.yml` (the typed header) and `10-body.md` (the prose) | One markdown file with YAML frontmatter, as an ADR is | The sweep reads directory names, and the line edit needs a file where `state:` is the only top-level `state:` line. Both work unchanged. Tasks in the same store have this shape |
| 2 | Id `RFC` plus three digits, `RFC001`; one past the highest, never a gap | `RFC1` | The width rule tasks use (`format_id`), and ids sort the same way |
| 3 | The RFC format is a new `rfc:` key in the store's own `schema.yml`, plus `rfcs` in its layout block | A `schema.yml` inside `rfcs/`; a copy carried in roady | roady/CLAUDE.md: "The store carries its own format". One schema file per store |
| 4 | The words are read from `<store>/rfcs/vocabulary.yml`: two mappings, `signals:` and `perspectives:`, each word followed by one line saying what it means. F083 writes none into cairn's store; F084 fills it | Lists inside `schema.yml`; files in the worked repository | Format and words are split as cairn splits `doc/adr/schema.yml` and `doc/areas.yml`. The store is readable from inside the store, where no worked repository is known |
| 5 | Vocabulary file or one of its keys absent: those words are not compared, and `rfc check` says so once on stderr. Present: a word not in it is a warning | A warning per word when absent | A missing file is one fact, not one per RFC |
| 6 | The flow, set by the lead from the maintainer's RFC status flow (not a preparer's default): draft → proposed, stale, withdrawn; stale → draft, withdrawn; proposed → accepted, rejected, draft, withdrawn; accepted → superseded; rejected, superseded, withdrawn are final. `stale` is reached only from draft, when work on it has stopped, and is set by hand with no time rule; starting work again returns it to draft. proposed → draft is for reworking the options. A move to the state it already has is allowed and commits the RFC's edits (that last sentence is the preparer's default) | Any state to any state | The maintainer's RFC process; the note's states come from it |
| 7 | The flow is declared in the schema (`rfc: flow:`). What `accepted`, `proposed`, `human`, `pending`, `required` and `accept` mean is code | The flow in code | cairn's ADR checker reads its closed sets from the schema and keeps only meanings in code |
| 8 | A group `roady rfc` with six commands: `new`, `path`, `check`, `waiting`, `show`, `state` | Commands under `task`; one verb per state (`propose`, `accept`, …) | One noun per group (README "command-tree convention"). Seven states would need six verbs; one command with the state as argument is smaller |
| 9 | `rfc new` and `rfc state` commit the RFC's whole directory in the store, as roady, by pathspec, and print what the commit carried and what it left, as the task writers do | Write files and let the lead commit | An RFC nobody committed is not seen from other worktrees (the reason `task new` commits). 00-RULES.md: every writer says what it left |
| 10 | `rfc state` refuses a move the flow does not allow, and a move after which the RFC would have an error finding. The rules for `accepted` are error findings, so they refuse through the same path | Check only the `accepted` rules in the command | One rule set, in the checker |
| 11 | Errors: a closed set broken (state, kind, role, verdict), a missing or unknown key, a missing sub-field, a malformed date, a duplicate option key, a recommendation or answer naming no option key, a task id in `tasks`/`blocks` that is not on the board, an id that does not match its directory, an id two directories claim, `accepted` without an answer or without every required reviewer's `accept`. Warnings: a word outside the vocabulary; fewer than 2 or more than 4 options | Unknown keys as warnings | The note's strict and soft lists; unknown keys are errors in the ADR checker too |
| 12 | `rfc check` is a command of its own. `task check` and the pre-commit hook do not run it | Add it to `task check` | `task check` runs on every commit in keepclone, whose store has no `rfc:` schema |
| 13 | Counts line in `show`: `blocks N tasks · M related records`, where M is the number of distinct ids in `tasks` and `related` together. Singular "1 task", "1 related record" | Count `related` alone | The note names two counts and two kinds of field; both id fields are "related" to the maintainer |
| 14 | The extra section in `show` ("Needs attention") appears only for: an RFC in state `accepted` with no reviewer of kind `human`; and the RFC's own error findings. Warnings are not shown there | Show every finding | Unknown vocabulary words do not need the maintainer |
| 15 | `waiting` lists in id order, one line: id, `blocks N tasks`, title. Nothing waiting prints one line saying so, exit 0 | Order by blocked count | Predictable; the count is on the line for the reader to sort by |
| 16 | The Goal's "a task can name the RFC it waits for" is the RFC's `blocks:` field. No task field is added; the task side is not shown anywhere | Let a task's `depends_on` name an RFC | The note puts `blocks` on the RFC, and an edge is written in one direction only (cairn doc/adr/00-RULES.md) |
| 17 | `rfc new --slug --title [--dry-run]` writes every header key, empty, in schema order, with `state: draft`. No `created` field | Take `--why` too; add `created` | `task new` invents nothing; the note's field list has no date |
| 18 | `show` marks the recommendation `A (rec)` and an answered option `B (chosen)`. `why_not` is not shown | Show `why_not` as a column | The note's layout lists neither |
| 19 | cairn's store `00-RULES.md` names the two new writers. keepclone's mirrored copy is updated after acceptance, by the lead or the maintainer, not by the executor | Mirror in the same pass | The mirror rule (memory: store-rules-mirrored) and the rule that a cairn lead edits keepclone only after the cairn task is accepted |

## Analysis

What exists today, and what the RFC group reuses.

```yaml
entry_point:   roady/bin/roady_lib/cli.py. GROUPS = (roadmap_cli,
               skills_cli, task_cli); a group is a module with
               add_group(groups). RoadyParser gives every command
               --roadmap. RoadyError is caught and printed with exit 1
errors:        a group raises its own type under RoadyError
               (task/errors.py: TaskError)
schema_read:   roadmap/schema.py reads <store>/schema.yml; accessors
               name the missing key ("schema.yml declares no ...")
yaml:          documents.py `parse`; roadmap/loading.py
               `read_yaml_mapping`
ids:           task/ids.py. `sweep(root, tasks_prefix)` collects Claims
               from directory names via `task_id_in`, whose pattern is
               one letter plus digits (`[A-Z][0-9]+`). `RFC001-x` does
               not match it. `next_free` and `parse_id` are one-letter
               too. `format_id(prefix, n)` pads to 3 digits and works
               for "RFC". `conflicts(claims)` is generic
new:           task/new.py: allocate (decides, writes nothing), render
               from the schema, create (the one disk write). The CLI
               commits via transition._run_transition
line_edit:     task/fields.py set_field(path, key, value): one
               top-level line; refuses on 0 or 2+ lines. Its message
               says "a task's <key>"
commit:        repository.commit_paths(root, message, name, email,
               paths); committed_files, committed_deletions,
               uncommitted_files read the result back
report:        task/cli.py report_committed, report_left (exported);
               task/carried.py Account, Left, carried_names;
               transition.titled_message(verb, id, title)
store_sweep:   task/cli.py store_sweep resolves the store's repository
               root and calls sweep with the tasks prefix
board:         roadmap/loading.py load_roadmap reads tasks/ and
               milestones/ only; rfcs/ is invisible to it. It raises
               when the store has no task
adr_checker:   cairn bin/cairn_lib/adr/checking.py and loading.py.
               Closed sets, required/optional fields and sub-fields
               read from schema.yml; a vocabulary file read beside it;
               a Finding(path, rule, message); unreadable files carried
               as entries rather than stopping the load; no prose read
docs:          roady/doc/toolbox.md (a row per command, enforced by
               bin/tests/test_toolbox.py, whose REFERENCE_PAGES lists
               three reference pages); roady/doc/reference/*.md;
               roady/README.md (command tree, structure, exit codes);
               bin/roady docstring (groups); roady/CLAUDE.md ("Writing
               to a store" lists every writer)
help_test:     bin/tests/test_roady.py asserts the top-level help does
               not contain "adr", "arch", "context" or "guard" as
               substrings ("search" contains "arch")
```

## Implementation Strategy

A new package `roady/bin/roady_lib/rfc/`, one module per concern, in
the split the task group uses: decide without writing, then one writer.

```text
rfc/__init__.py   what the group is for
rfc/errors.py     RfcError(RoadyError)
rfc/schema.py     the `rfc:` section of the store's schema.yml as data:
                  fields, sub-fields, closed sets, option bounds, flow,
                  body sections. Refuses naming the missing key
rfc/model.py      frozen dataclasses: Rfc, Option, Reviewer, Answer,
                  Vocabulary, Finding (severity error|warning)
rfc/loading.py    reads rfcs/<id>-<slug>/00-meta.yml and the vocabulary
                  file; an unreadable header is carried, not raised
rfc/checking.py   the rules of veto row 11, as a function of the loaded
                  RFCs, the schema, the vocabulary and the board's ids
rfc/ids.py        the RFC id pattern, the claims from a sweep, next free
rfc/new.py        allocate + render + create, as task/new.py
rfc/flow.py       plan a state move, its refusals, perform (line edit,
                  then pathspec commit)
rfc/waiting.py    the proposed RFCs with a pending human verdict
rfc/layout.py     the `show` text; pure, no reading
rfc/cli.py        add_group, the six commands, printing
```

The sweep is reused by giving `task/ids.py`'s `sweep` a parameter for
what a directory name claims, defaulting to `task_id_in`. Every task
caller keeps its behaviour.

The schema section, as a shape for the executor to write out with
descriptions (the store's and the fixture's say the same):

```yaml
rfc:
  directory: rfcs
  id_prefix: RFC
  vocabulary_file: vocabulary.yml          # inside the directory
  required_files:
    00-meta.yml:
      required_fields:            # every key present; values may be empty
        id:               {type: rfc_id}
        title:            {type: string}
        why:              {type: string}
        signals:          {type: list<signal>}       # soft
        state:            {type: enum, allowed: [draft, proposed, accepted,
                           rejected, superseded, stale, withdrawn]}
        tasks:            {type: list<task_id>}
        blocks:           {type: list<task_id>}
        related:          {type: list<record_id>}
        options:          {type: list<option>, warn_below: 2, warn_above: 4}
        recommendation:   {type: option_key}
        reviewers:        {type: list<reviewer>}
        answer:           {type: answer|null}
        becomes_artifact: {type: list<string>}
    10-body.md:
      required_sections: [Background, Discussion, Reviews]
  option:   {key, summary, gains, costs: required; why_not: optional}
  reviewer: {perspective (soft), kind [human, agent], role [required,
             optional], verdict [pending, questions, accept, reject]:
             required; comment (string, a YAML block `|`), date: optional}
  answer:   {chosen (option_key), rationale, date: required}
  flow:     {draft: [proposed, stale, withdrawn], stale: [draft,
             withdrawn], proposed: [accepted, rejected, draft,
             withdrawn], accepted: [superseded], rejected: [],
             superseded: [], withdrawn: []}
```

The vocabulary file:

```yaml
signals:
  hard-to-undo: one line saying what the word means
perspectives:
  maintainer: one line
```

The `show` layout, as a target (column widths are the executor's):

```text
RFC003  Keep deleted notes for thirty days
why     Users lose notes they deleted by mistake.
proposed · blocks 2 tasks · 3 related records

Reviewers
  maintainer (human)   required  pending
  engineering (agent)  optional  accept 2026-10-04     Storage cost is small.

Needs attention                        <- only for veto row 14
  accepted without a human reviewer

Options
  A (rec)  Thirty days   gains …   costs …
  B        Forever       gains …   costs …
```

`waiting`, one line per RFC: `RFC003  blocks 2 tasks  <title>`.

Shapes rejected on the way: a single-file record (row 1); RFC ids in a
task's `depends_on` (row 16); a time limit that turns a proposed RFC
stale or lands the recommendation (the note rejects both); `rfc check`
inside `task check` (row 12).

## Files to Modify

```yaml
new:
  roady/bin/roady_lib/rfc/*.py:          the group, as above
  roady/bin/tests/test_rfc*.py:          the claims below; one file per
                                         concern is fine
  roady/bin/tests/project/doc/roadmap/rfcs/:
                                         a few RFCs covering the states,
                                         and a small vocabulary.yml
  roady/doc/reference/rfc.md:            how each command works; the
                                         record; the flow; the checker
                                         rules; the vocabulary file; the
                                         layout; RFC vs ADR in two
                                         sentences
changed:
  roady/bin/roady_lib/cli.py:            GROUPS gains rfc_cli
  roady/bin/roady_lib/task/ids.py:       sweep takes what a name claims
  roady/bin/roady_lib/task/fields.py:    only if its refusal must stop
                                         saying "a task's"; wording only
  roady/bin/tests/project/doc/roadmap/schema.yml:  the rfc section
  roady/bin/tests/test_toolbox.py:       REFERENCE_PAGES gains rfc.md
  roady/doc/toolbox.md:                  a question section with a row
                                         per rfc command, and the RFC vs
                                         ADR sentences
  roady/README.md:                       command tree, structure, exit
                                         codes (rfc check, rfc state)
  roady/bin/roady:                       the docstring's groups and usage
  roady/CLAUDE.md:                       "Writing to a store" names the
                                         two writers
store (cairn's, a separate repository):
  schema.yml:                            the rfc section and `rfcs` in
                                         the layout block
  00-RULES.md:                           the writers list in "What the
                                         roadmap tooling may not do";
                                         one short section on rfcs/
```

## Task Checklist

Assumptions first (Definition of done, part b). Then five phases; run
both suites after each.

1. Schema, model, loader, checker, `rfc check`, the fixture's schema
   section and RFCs. Claims to prove:
   - each closed-set value outside its set (state, kind, role,
     verdict) is an error, and errors make `rfc check` exit 2;
   - a signal or a perspective outside the vocabulary is a warning,
     and warnings alone exit 0;
   - 1 and 5 options warn; 2, 3 and 4 do not;
   - `accepted` without an answer, or with a required reviewer whose
     verdict is not `accept`, is an error; with both it is not;
   - a recommendation or `answer.chosen` naming no option key is an
     error;
   - a task id in `blocks` or `tasks` that is not on the board is an
     error;
   - an absent vocabulary file compares no words, the check still
     answers, and stderr says so once;
   - a reviewer comment holding quotation marks, stored as a YAML
     block, loads with its text unchanged;
   - one unreadable header is reported as a finding and the other
     RFCs are still checked.
2. `rfc/ids.py`, `rfc new`, `rfc path`. Claims:
   - the id is one past the highest RFC number in any working tree or
     branch of the store's repository, gaps not reused;
   - an RFC directory is never a task id claim, and a task directory
     never an RFC id claim; `task new` allocates as before;
   - the header arrives with every schema key, in schema order, only
     `id`, `title` and `state: draft` filled; the body has the
     schema's headings;
   - `--dry-run` writes nothing; a real run commits only the new
     directory and prints what it carried and left;
   - the commands answer from inside the store.
3. `rfc state`. Claims:
   - every pair the flow lists is accepted, every other pair is
     refused with exit 2, and a refusal writes nothing;
   - in particular proposed → stale and stale → proposed are refused,
     and stale → draft is accepted;
   - a move after which the RFC has an error finding is refused and
     names the finding;
   - a successful move rewrites only the `state:` line and commits the
     RFC's directory alone, with the carried/left lines.
4. `rfc waiting` and `rfc show`. Claims:
   - `waiting` lists exactly the proposed RFCs with a human reviewer
     whose verdict is `pending`: not a draft, not one whose human
     answered `questions`, `accept` or `reject`, not one without a
     human reviewer; each line carries its blocked-task count;
   - `show` prints title, why, the counts line, the reviewers table,
     the optional attention section, the options table, in that order;
   - the counts line carries no id;
   - the recommendation is marked `(rec)` in the options table;
   - a reviewer reads `<perspective> (<kind>)`;
   - an `accepted` RFC with only agent reviewers shows the attention
     section; a proposed one with a human does not;
   - no line of a multi-line comment is lost.
5. Documentation and the store. Claims:
   - `test_toolbox` passes with a row for every rfc command and the
     new reference page linked;
   - the reference page and the toolbox say in two sentences how an
     RFC differs from an ADR;
   - the store's `schema.yml` declares the section, and
     `roady/bin/roady rfc check` answers against cairn's store.

The executor picks each test and the mutation that shows it can fail.

## Boundaries

- **Task behaviour does not change.** `TASK_ID`, `task_id_in`,
  `parse_id` and `next_free` keep their patterns and results for task
  ids. `sweep` gains a parameter whose default is today's behaviour.
  `task check`'s four rules, its output and its exit codes stay as
  they are. The hook is not touched.
- **The board does not see RFCs.** `load_roadmap`, ranking, `roadmap
  status`, `roadmap next` and the overview read `tasks/` and
  `milestones/` only. `blocks:` does not filter `roadmap next`.
- **No task field.** The `task:` section of `schema.yml` and the task
  model are unchanged; `depends_on` stays task ids (veto row 16).
- **The JSON of `task touching` and `task deriving` is a contract**
  with cairn (roady/CLAUDE.md). Not touched.
- **roady imports nothing of cairn's**, and no cairn file changes:
  `bin/`, `doc/` and cairn's `CLAUDE.md` stay as they are.
- **The checker reads no prose and no git history.** It cannot tell a
  hand edit of `state:` from a command's; it reports only what the
  header says now.
- **Writers commit by pathspec, the RFC's directory only**, as roady,
  so what another worktree staged stays staged.
- **In the store: `schema.yml` and `00-RULES.md` only.**
  `instructions.md` is not touched. keepclone's store and code are
  not touched (veto row 19).
- **Not this task:** the vocabulary's content in cairn's store, the
  perspective files, the review skill and the count of outcomes are
  F084's; the lead skill and CLAUDE.md's roadmap section are F085's;
  the plan template's gate wording is F081's.
- **No new dependency.** Python 3.11, PyYAML, git, unittest.
- **The top-level help gains `rfc`** and its one-line help avoids the
  substrings `adr`, `arch`, `context` and `guard` (test_roady.py).
  Do not weaken that test to fit.

## Definition of done

**(a) Product checks**, from the repository root:

```sh
uv run --python 3.11 --with pyyaml -m unittest discover -s bin/tests
cd roady && uv run --python 3.11 --with pyyaml -m unittest discover -s bin/tests
bin/cairn adr check
roady/bin/roady rfc check
```

The last one runs against cairn's store once its `schema.yml` has the
section. After the change, the executor gives evidence per acceptance
criterion in `50-result.md`: the tests that prove each claim of the
checklist, and what each showed.

**(b) Assumptions about the tree**, made on 2026-10-04. Check each
before the first edit. A broken one is a log line; adapt and go on.

- No file under `roady/` and no file in cairn's store mentions RFCs;
  only the design note does.
- cairn's store has no `rfcs/` directory and no `rfc:` key in
  `schema.yml`. The fixture's store has neither.
- `task/ids.py` claims directory names through `task_id_in`, a one
  letter pattern, and `sweep` has no parameter for it.
- `task/cli.py` exports `report_committed` and `report_left`, and
  `transition.titled_message` exists.
- `task/fields.py` `set_field` raises `TaskError` with "a task's" in
  its message.
- `roady_lib/cli.py` holds `GROUPS` with three groups.
- `test_toolbox.py`'s `REFERENCE_PAGES` lists three pages.
- `bin/cairn context` fails with "declares no registries"; this is
  known and does not block.
- keepclone's store `schema.yml` already differs from cairn's (it says
  `cairn task` where cairn's says `roady task`).

## Risks

- **The sweep change moves task ids.** Shows as a failure in
  `test_task.py`'s sweep, next-free or conflict tests.
- **The help test.** A group help containing "search" or "context"
  fails `test_roady.py`. Reword the help, not the test.
- **Wide tables.** Long gains, costs or comments make the layout hard
  to read. Shows in the `show` tests with long text; no text may be
  cut.
- **The line edit's wording.** Its refusal says "a task's state" for
  an RFC. Change the wording only; task tests asserting the message
  have to stay green.
- **A store without tasks.** `load_roadmap` raises when a store has no
  task, and `rfc check` needs the board for `blocks`. Decide the answer
  in that case and test it.
- **Order across two repositories.** `roady rfc` in cairn's store
  refuses until the store's `schema.yml` has the section. Propose one
  commit in each repository; the cairn one carries `Closes F083`, the
  store one names F083 in its body.
- **The mirror.** cairn's `00-RULES.md` and keepclone's differ after
  this task until the mirror is made. The result says so.
