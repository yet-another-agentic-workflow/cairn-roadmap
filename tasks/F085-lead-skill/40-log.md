# F085 — log

## Under a lead

The lead's brief took over these steps of `task-execute`: the status
changes (`task start` was already done; `task review` is the lead's),
the commits in the store (none made here), and the commit in the worked
repository (made on the task branch `feat/F085-lead-skill`, cut at
5b66805, never pushed or merged). The brief also added six rules that
were settled after the plan was written; they are marked "added by the
lead" below and in the result.

## Assumptions, checked at 5b66805 before the first edit

- F081, F083 and F084 on `main`: held. `roady skills list` names
  `task-review` and `rfc-review`. `roady rfc --help` lists `new`,
  `path`, `check`, `waiting`, `show`, `state` and `review`, and four
  more the plan did not know: `perspective`, `outcomes`, `verdict` and
  `signed`. The skill uses `verdict` and `signed` (rule 1 added by the
  lead).
- `task-review` has three exits: held, as `accept`, `back` and
  `signal`; a report may also say `back and signal`. The reviewer
  writes no file and reports to whoever started it: held.
- The lead names an RFC's perspectives by adding pending agent rows,
  and one fresh agent on `rfc-review` fills them through `rfc review`:
  held (`roady/doc/reference/rfc.md`, "Reviews"; the store's
  `00-RULES.md`).
- The signal words: held, read from the store's `rfcs/vocabulary.yml`.
- `roady/skills/` holds the five task skills plus `task-review` and
  `rfc-review`; the catalogue reads `*.md` there and not recursively
  (`catalog.py` line 72, `root.glob("*.md")`): held.
- No test pins the number of skills or the samples in
  `roady/doc/reference/skills.md`: held. A test now pins the shape of
  `rfc-review` (`TheReviewSkillTest`); none reads `milestone-lead`, and
  the boundary "no code and no test" keeps it so.
- Store commits carry `chore(roadmap): create <id>` and `chore(roadmap):
  accept <id>`: held. Broken in one detail: `rfc new` commits through
  the same `titled_message("create", ...)`, so an RFC's creation also
  reads `chore(roadmap): create <RFC id>`. The skill's count recipe
  counts task ids only and says why.
- `roady task ready` does not check `depends_on`: held; no code under
  `roady_lib/task/` reads `depends_on` in a transition, and the
  reference says `start` checks none either.
- CLAUDE.md's Roadmap bullet lists the skills by name, with
  `task-review` added: held. It does not name `rfc-review`.
- `bin/cairn context` fails with "doc/architecture/slices/schema.yml
  declares no registries": held, known, not blocking.

## Plan changes

- Veto row 11 (only a rewrap and a clean rebase go in after the last
  review without a re-check) is replaced by rule 3 added by the lead:
  only a clean rebase with the full test suites re-run, and edits to
  store text the reviewer itself named, each logged. A rewrap is a
  change to the work and goes back to a reviewer.
- Veto row 6 counted "since the lead's first store commit". The skill
  has the lead note the store's HEAD at its start and count from
  there, which needs no search for the first commit. It also tells the
  lead to list the ids, because roady commits as itself and a second
  session writing to the same store would add its own lines.
- The plan's outline section 4 used the harness's "fork". The skill
  says "an agent with a copy of your context", because "fork" also
  means a decision with options in the same file.
- The outline had eleven sections. The skill has nine: "honest
  records" and "where files go" became one section, "Records and
  files", and the plan's sections 6 and 7 became "Findings and
  questions". The first draft had 244 lines; the 200-line limit was
  reached by cutting repeated words, not rules. Every rule in the
  result's tables still has its sentence.
- M37 is amended further than the plan said: with L3, "a rewrap" also
  leaves the list of edits made without a re-check.
- CLAUDE.md's Roadmap bullet now also names `rfc-review`, beside
  `milestone-lead`. The "Start here" line, which the plan gave to this
  task, already had to say that `roady/skills/` holds both.
- `exit back` in the skill tells the lead to run `roady task start`
  before resuming the executor. `instructions.md` gives that move to
  the executor; under a lead every status change is the lead's.
- The RFC steps follow what landed: `answer:` is written by hand and
  `rfc state <ID> accepted` refuses it unless every required reviewer
  accepted and the chosen option is the one a required human accepted.
  The maintainer's row is written only by `rfc verdict`, after the
  read-back (L1).
