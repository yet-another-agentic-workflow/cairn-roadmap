# F084 — plan

Words used below, explained once:

```yaml
store:        the roadmap directory roady reads and writes, a git
              repository of its own. `roady roadmap store` prints it
fixture:      roady/bin/tests/project/, a repository whose store is
              doc/roadmap/ inside it
RFC:          F083's record: <store>/rfcs/<id>-<slug>/ holding
              00-meta.yml (the typed header) and 10-body.md (the prose)
agent row:    a `reviewers` entry with `kind: agent`
pending row:  an agent row with `verdict: pending`
perspective:  a short file in the project saying what one point of view
              cares about, and the questions a review must answer for it
vocabulary:   <store>/rfcs/vocabulary.yml, keys `signals:` and
              `perspectives:`, one line per word. F083 reads it; this
              task fills it
```

## Open to veto

The design note (cairn: doc/design-notes/2026-10-04-agency-and-evidence.md,
section "Settled: an RFC is the record between a lead and the
maintainer") is binding. These are the defaults taken where it is
silent. The maintainer was not asked.

| # | Chosen | Alternative | Why |
| - | ------ | ----------- | --- |
| 1 | Perspective files live in the project repository, at `doc/perspectives/<name>.md` from the repository root. A fixed path; no configuration key | In the store, `rfcs/perspectives/`; or a `perspectives:` key in the repository's `.cairn/roady.yml` | The note says "a short file in the project". A vision belongs to the product and is versioned with it, and `becomes_artifact` names repository paths. The repository's `roady.yml` is "one key" by design (README, configuration.py); a key can come when a project needs another place, and row 8 keeps the path out of the skill |
| 2 | The lead names the perspectives of an RFC by adding pending rows: `{perspective, kind: agent, role, verdict: pending}`. The review agent fills those rows and adds none | The agent appends rows; a new `perspectives:` field on the RFC | F083's schema has no other place to name them; a field would change F083's record. Picking reviewers is the lead's (F085) |
| 3 | The agent records a verdict with a new writer, `roady rfc review <ID> --perspective <p> --verdict <v> --comment <text>` | The agent edits `00-meta.yml` and commits through `rfc state <ID> <same state>` | A verdict is workflow state, and a tool writes state (P002). The command is the guard for "never a human's row", instead of a prose line. One command costs the agent less context than nested YAML |
| 4 | `rfc review` fills only a pending row. A second review of one perspective needs a new pending row from the lead | Overwrite the earlier verdict | A `reject` stays in the header, and the header is what the count reads |
| 5 | `rfc review` refuses, writes nothing and exits 2 when: the verdict is `pending` or outside the closed set; no pending row has that perspective; two do; the state is not `draft` or `proposed`; the comment is empty; the RFC would have an error finding after the write | Fewer refusals | The refusals are the guard. Exit 2 is what `rfc state` uses for a refusal |
| 6 | `rfc review` sets the row's `date` to today (ISO) and writes the comment as a YAML block (`|`). It commits the RFC's whole directory by pathspec, as roady, and prints the carried and left lines | Commit the header alone | The reviewer's body entry rides in the same commit; the same pattern as `rfc state` |
| 7 | The answers go in `10-body.md` under `Reviews`, one heading per perspective: `### <perspective> (agent) <date>`, one numbered answer per question. The row's comment is one or two sentences naming the answer that decided the verdict. No tool checks the body | `rfc review` refuses when the body has no entry | P003: a guard follows a repeated violation, and none is seen yet. The count and the retro will show empty reviews |
| 8 | `roady rfc perspective <name>` prints the file's absolute path. A missing file is refused, naming the files that exist. Where the working directory is in no repository (in the store) it refuses | The skill names the path | The skill carries no path (four skills once carried four stale store paths). The place can move later without editing the skill |
| 9 | A perspective file holds: a `# <name>` title; "Cares about", 2–4 lines; "Questions", 3–5 numbered questions, each answerable from an RFC's text. No checker reads its shape | A schema and a check | No misuse seen yet; it keeps the files short, and context is the cost |
| 10 | The count is `roady rfc outcomes`. Reviewed: an RFC with at least one agent row whose verdict is not `pending`. Changed: a reviewed RFC with an agent row at `reject`, or with an `answer` whose `chosen` differs from `recommendation`. One line per reviewed RFC (id, `changed` or `unchanged`, the reasons), then `N reviewed · M changed`. Every state; the header as it is now | Names `rfc changed`, `rfc reviews`; count every RFC | The brief's definition, read literally. An RFC no agent reviewed cannot show what a review did |
| 11 | Vocabulary. Signals: `users-affected`, `hard-to-undo`, `wide-scope`, `rule-broken`, `direction`. Perspectives: `maintainer`, `user`, `engineering`, `cost`, `vision`. One line each. Written to cairn's store and to the fixture's store (the full set, keeping every word F083's fixture has) | No `maintainer` | The note's lists. `maintainer` is the human reviewer a lead adds; without it every such row warns |
| 12 | The fixture gets four perspective files: user, engineering, cost, vision. None for maintainer | A file for maintainer | A human reviewer reads no instruction file |
| 13 | No perspective file is written for cairn itself or for keepclone. The reference says a project's first set comes through an RFC whose required reviewer is the maintainer | Write cairn's set from the note | A vision is the maintainer's; an agent writing it decides the product's direction |
| 14 | The skill is `roady/skills/rfc-review.md`, at most 60 lines with its frontmatter. It names commands, never a path | In cairn's `skills/` | The RFC is roady's record; `skills list` already ships roady's |
| 15 | `roady/doc/reference/skills.md`, the toolbox and roady's README stop saying the skills are task procedures only. cairn's `CLAUDE.md` ("`roady/skills/` has the task activities") is left to F085 | Edit cairn's CLAUDE.md here | F085 owns that section; this task stays in roady plus the store |
| 16 | cairn's `workflow-retro` skill is not changed to run `rfc outcomes`. The result names it as a follow-up | Add the step now | A cairn skill naming a roady command is a cross-tool choice; the retro's owner makes it |
| 17 | cairn's store `00-RULES.md` names `rfc review` among the writers. keepclone's mirrored copy follows after acceptance, by the lead or the maintainer | Mirror in the same pass | As F083's row 19, and the memory note on mirrored rules |

## Analysis

Today, on `main`:

```yaml
skills:       roady/bin/roady_lib/skills/catalog.py lists every *.md in
              roady/skills/; the name is the file stem and must equal
              the frontmatter's `name`. test_skills.py's real-catalogue
              class parses every shipped skill. Claude Code reaches
              roady/skills/ through .claude-plugin/plugin.json, so each
              skill's description is listed in every session that
              enables the plugin; its body loads only when used
skills_docs:  roady/doc/reference/skills.md ("one markdown file per task
              activity", example output of `skills list` and
              `skills install`), roady/doc/toolbox.md ("Which task
              procedures"), roady/README.md (the skills row of the
              group table)
repository:   configuration.py gives a command `root`, the working
              directory's repository, or None in a store. A repository's
              roady.yml declares `store` only (REPOSITORY_DEFAULTS)
fixture:      the fixture repository has doc/roadmap/ (the store) and no
              doc/perspectives/
store:        cairn's store has no rfcs/ directory and no vocabulary
help_test:    test_roady.py: top-level help must not contain "adr",
              "arch", "context", "guard" ("search", "research" contain
              "arch")
```

After F083, as its plan says (assumptions; checked at the start, see
Definition of done b):

```yaml
group:      roady_lib/rfc/ with schema, model, loading, checking, ids,
            new, flow, waiting, layout, cli. Commands: new, path,
            check, waiting, show, state
model:      frozen Rfc, Option, Reviewer(perspective, kind, role,
            verdict, comment, date), Answer(chosen, rationale, date),
            Finding(severity error|warning)
flow:       `rfc state` plans a move, refuses one after which the RFC
            has an error finding, rewrites one line, commits the RFC's
            directory by pathspec, prints carried and left
vocabulary: read from <store>/rfcs/vocabulary.yml; absent means words
            are not compared, said once on stderr
fixture:    <fixture store>/rfcs/ with a few RFCs and a small
            vocabulary.yml; schema.yml with the `rfc:` section
docs:       roady/doc/reference/rfc.md exists and is in
            test_toolbox.py's REFERENCE_PAGES; the toolbox has an rfc
            question section
```

## Implementation Strategy

Three commands in F083's group, one skill, and content. Each command is
a reader or a writer in F083's split: decide without writing, then one
write.

```text
rfc/perspectives.py   the perspective directory of a repository, and
                      one file's path or the refusal naming what exists
rfc/review.py         plan a review write (find the one pending row,
                      every refusal of row 5), then perform it: rewrite
                      the reviewers block, re-check, commit
rfc/outcomes.py       pure: loaded RFCs in, one Outcome per reviewed RFC
                      out; no reading, no printing
rfc/cli.py            three more commands, printing only
```

How the reviewers block is rewritten is the executor's. What it must
keep is in phase 3's claims: every other top-level key unchanged byte
for byte, every other row unchanged in value, a human's comment
unchanged in value.

The skill, in this order and nothing more:

```yaml
frontmatter:  name rfc-review; one-sentence description: review one RFC
              from the perspectives its pending agent rows name, when a
              lead hands you an RFC id
input:        an RFC id
read:         `roady rfc show <ID>`, then the RFC's two files (`roady
              rfc path <ID>`); the records it names only when a question
              needs them. No task plan, log or source otherwise
stop:         no pending agent row: say so and stop
per row:      `roady rfc perspective <name>`; read that file; answer
              each of its questions in 10-body.md under Reviews, one
              numbered answer per question, each naming the option it
              is about. "Not relevant" needs one sentence saying why.
              Finish one perspective before reading the next file
verdict:      reject: an answer shows the recommended option fails this
              perspective where another option does not.
              questions: the RFC lacks what an answer needs; say what.
              accept: otherwise
record:       `roady rfc review <ID> --perspective <p> --verdict <v>
              --comment "<the answer that decided it>"`
never:        a human's row; a role, an option, the recommendation, the
              answer, the state; another RFC
report:       one line per perspective: verdict and comment
```

The four fixture perspective files describe the fixture's product, a
notes app (epic E01-notes). They are examples a project copies, and
test data for `rfc perspective`.

Shapes rejected on the way: the agent editing YAML by hand (row 3);
one agent per perspective (the note rejects it for now); a body check
(row 7); a configuration key (row 1); writing cairn's own perspective
files (row 13).

## Files to Modify

```yaml
new:
  roady/skills/rfc-review.md:              the skill
  roady/bin/roady_lib/rfc/perspectives.py: row 8
  roady/bin/roady_lib/rfc/review.py:       rows 3-6
  roady/bin/roady_lib/rfc/outcomes.py:     row 10
  roady/bin/tests/test_rfc_review.py,
  test_rfc_perspective.py,
  test_rfc_outcomes.py:                    the claims below
  roady/bin/tests/project/doc/perspectives/{user,engineering,cost,
  vision}.md:                              row 12, shaped as row 9
  roady/bin/tests/project/doc/roadmap/rfcs/<new RFCs>:
                                           only if F083's do not cover
                                           a claim; add, do not edit
                                           F083's
changed:
  roady/bin/roady_lib/rfc/cli.py:          three commands
  roady/bin/tests/project/doc/roadmap/rfcs/vocabulary.yml:  row 11
  roady/doc/reference/rfc.md:              perspectives (where, shape,
                                           how one changes), the
                                           vocabulary, the three
                                           commands, the skill by name
  roady/doc/reference/skills.md:           row 15; example outputs
  roady/doc/toolbox.md:                    a row per new command; row 15
  roady/README.md:                         command tree; exit codes of
                                           rfc review; skills row
  roady/CLAUDE.md:                         "Writing to a store" names
                                           rfc review
store (cairn's, a separate repository):
  rfcs/vocabulary.yml:                     new, row 11
  00-RULES.md:                             the writers list, row 17
```

## Task Checklist

Assumptions first (Definition of done, part b). Then six phases; run
both suites after each. The executor picks each test and the mutation
that shows it can fail.

1. Content: the vocabulary in both stores, the four fixture files.
   Claims:
   - `rfc check` in the fixture reports no vocabulary warning for any
     of the ten words, and still warns for a word outside them;
   - every test F083 wrote still passes with the larger fixture
     vocabulary;
   - each fixture perspective file has the three parts of row 9 and
     3–5 questions.
2. `rfc perspective`. Claims:
   - a name with a file prints that file's absolute path, from the
     repository root and from a subdirectory;
   - a name without one exits non-zero, writes nothing, and names the
     files that exist;
   - in the store, with no repository above, it refuses and says why.
3. `rfc review`. Claims:
   - it fills exactly one pending row: verdict, comment, today's date;
   - every refusal of row 5 exits 2 and leaves both files and the
     store's history as they were; a human row of that perspective is
     never written, whatever its verdict;
   - a filled row (not pending) is refused, so an earlier `reject`
     survives a second call;
   - every other top-level key of 00-meta.yml is unchanged byte for
     byte; every other row is unchanged in value; a comment holding
     quotation marks and line breaks reads back unchanged;
   - the commit holds only the RFC's directory, the body edit included,
     and the carried and left lines are printed; what another worktree
     staged in the store stays staged;
   - after a write, `rfc check` reports no new finding for that RFC.
4. `rfc outcomes`. Claims:
   - an RFC with no agent row, or only pending ones, is not listed and
     not counted;
   - an agent `reject` is changed; an answer naming another option than
     the recommendation is changed; both on one RFC count once and the
     line names both;
   - `accept` and `questions` with the answer equal to the
     recommendation, or with no answer, are unchanged;
   - a human `reject` alone does not make an RFC changed;
   - an unreadable header is named on stderr and the others are
     counted; it writes nothing.
5. The skill. Claims:
   - `roady skills list` lists `rfc-review` and test_skills.py passes;
   - the file is at most 60 lines and names no path;
   - a reading shows each line of the outline above, and nothing that
     lets the agent write a human's row or change a role, an option,
     the recommendation, the answer or the state.
6. Documentation and the store. Claims:
   - test_toolbox.py passes with a row for each new command;
   - rfc.md says where a project keeps its perspective files, their
     shape, that one changes only through an RFC whose required
     reviewer is the maintainer (kind human), and that no tool enforces
     this;
   - rfc.md defines "changed" exactly as `rfc outcomes` computes it,
     and says it reads the header as it is now;
   - `roady/bin/roady rfc check` answers against cairn's store with the
     vocabulary present.

## Boundaries

- **F083's behaviour does not change.** Its six commands, its checker
  rules, its schema section and its exit codes stay as they are. New
  code reuses its loader, checker and commit path; it does not fork
  them. F083's fixture RFCs are not edited; new ones are added.
- **No field is added to the RFC.** The `rfc:` section of `schema.yml`
  is not touched, in the fixture or in cairn's store (row 2).
- **configuration.py is not touched**, and no key is added to either
  `roady.yml` shape (row 1).
- **No cairn file changes**: `bin/`, `doc/`, `skills/` and cairn's
  `CLAUDE.md` stay as they are (rows 15, 16).
- **No perspective file outside the fixture** (row 13).
- **The board does not see RFCs or the skill.** `roadmap next` never
  reports `rfc-review`; ranking, status and the overview are unchanged.
- **Task commands, the hook and the JSON of `task touching` and `task
  deriving` are not touched.**
- **In the store: `rfcs/vocabulary.yml` and `00-RULES.md` only.**
  `schema.yml` and `instructions.md` are not touched; keepclone's store
  and code are not touched (row 17).
- **No new dependency.** Python 3.11, PyYAML, git, unittest.
- **Help text** of the new commands avoids the substrings `adr`,
  `arch` (so no "search"), `context` and `guard`. Do not weaken
  test_roady.py to fit.

## Definition of done

**(a) Product checks**, from the repository root:

```sh
uv run --python 3.11 --with pyyaml -m unittest discover -s bin/tests
cd roady && uv run --python 3.11 --with pyyaml -m unittest discover -s bin/tests
bin/cairn adr check
roady/bin/roady rfc check
```

Per acceptance criterion, the evidence `50-result.md` gives:

| Criterion | Claim a test or a reading must show |
| --------- | ----------------------------------- |
| The skill `rfc-review`; only that agent loads it | `skills list` lists it; it is at most 60 lines and names no path; no file this task changes tells any other agent to load it |
| The vocabulary where F083 reads it; example perspective files | `rfc check` compares the ten words in cairn's store and the fixture; the four fixture files exist in row 9's shape; `rfc perspective` finds them |
| A command counts how often a review changed the outcome | The phase 4 claims, each by a test |
| The reference says where perspective files are and how one changes | A reading of rfc.md shows phase 6's sentences |

**(b) Assumptions**, made on 2026-10-04 while F083 was being executed.
Check each before the first edit. A broken one is a log line; adapt to
what F083 shipped (its `50-result.md` and code), keep this plan's
claims, and go on.

- F083 is `done`, and `roady rfc` has `new`, `path`, `check`,
  `waiting`, `show`, `state`.
- An RFC is `<store>/rfcs/<id>-<slug>/` with `00-meta.yml` and
  `10-body.md`; the body has a `Reviews` section.
- A reviewer row has `perspective`, `kind`, `role`, `verdict`,
  `comment`, `date`; `comment` is a YAML block.
- F083's checker allows two rows with the same perspective.
- The vocabulary is read from `<store>/rfcs/vocabulary.yml`, keys
  `signals:` and `perspectives:`, each word mapped to one line.
- `rfc state` refuses with exit 2, and its commit-and-report path can
  be called by another writer.
- `roady/doc/reference/rfc.md` exists and is listed in test_toolbox.py.
- cairn's store has the `rfc:` section in `schema.yml` and no
  `rfcs/vocabulary.yml`.
- `roady/skills/` holds the five task skills and no other.
- `bin/cairn context` fails with "declares no registries"; this is
  known and does not block.

## Risks

- **F083 shipped other names.** Shows in the assumptions check. The
  claims hold whatever the names; the docs must use what shipped.
- **Rewriting the reviewers block changes a human's words.** Shows in
  phase 3's round-trip claim with quotation marks and line breaks.
- **The plugin lists every skill's description in every session.** A
  long description costs every session context. Keep it to one
  sentence.
- **Empty reviews.** "Accept, looks fine" passes every command. The
  skill's per-question answers are the only defence; `rfc outcomes`
  and the retro show whether it held.
- **The count is a lower bound.** A recommendation the lead changed
  after a `questions` verdict is not seen; the header has no history.
  rfc.md says so.
- **Today's date in tests.** A test that reads the clock fails at
  midnight; fix the date the command is given in tests.
- **Order across two repositories.** Propose one commit in each; the
  cairn one carries `Closes F084`, the store one names F084 in its
  body without a keyword.
- **The mirror.** cairn's and keepclone's `00-RULES.md` differ after
  this task until the mirror is made. The result says so.
