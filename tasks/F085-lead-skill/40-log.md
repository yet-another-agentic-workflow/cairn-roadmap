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

## Review round 1

Fixed in ee3fe50, on top of 403a83c. Line numbers are the reviewer's,
at 403a83c. The skill is still 200 lines. Sections 7 and 8 became one,
"Records, files and the maintainer's attention", so there are now
eight sections.

1. Worktree removal contradicted the resume rules. Changed: an
   executor's tree stays until the task is accepted, a reviewer's until
   its last re-check; then the agent's own tree and scratch branch are
   removed; the task branch never is, because the accept deletes it.
2. Signals decided outside an RFC. **The lead's decision, following
   the design note:** every signal becomes an RFC, and the lead never
   decides one outside an RFC. Changed: the lead proposes the answer as
   the recommendation; one fresh agent on `rfc-review` reviews it; with
   every required reviewer's accept and no human, the RFC is accepted
   and `rfc show` says no human reviewed it. The maintainer is a
   required reviewer for users affected in a way hard to undo, a broken
   ADR or principle, the product's direction, or reviewers who disagree.
   Work the RFC does not block goes on. What the lead decides without a
   signal stays in the veto table and log as the lead's decision. The
   "decided by the lead" log entry for a reported signal is gone.
3. "Every store commit to the lead" blocked filers and RFC reviewers.
   Changed: an agent runs no status command and commits nothing in the
   store, except `roady task new` for a filer and `roady rfc review`
   for an RFC reviewer.
4. A task an open RFC blocks could be launched. Added to the checks
   before a launch: `git -C <store> grep -l <ID> -- rfcs` finds the
   RFCs naming it, `roady rfc show` gives their state; a task blocked
   by an RFC not yet accepted is held at backlog. No roady command lists
   an RFC's `blocks` by id (`rfc show` prints counts only), so the
   check uses git. M54's "hold the task at backlog" is moved.
5. The count missed hand-closed tasks, and "drop any another session
   made" could not be done. Changed: the lead notes its start time; one
   `git log --since` over the store counts `accept` and `create`
   subjects; a store-only task is committed with the subject
   `chore(roadmap): accept <ID>` so it counts; the lead says that the
   count covers every session's work in that time. Ran it on the cairn
   store since 2026-10-04 12:00: 3 accepts, 5 task creates.
6. Changed: the review's own records in the store (the tip, the
   round's log line) and edits to store text the reviewer named are not
   changes to the work and need no re-check; a clean rebase needs every
   test suite run again, not a new review.
7. Exit `back` now runs `roady task review <ID>` again before the
   re-check.
8. Added to RFC step 4: on `questions` or `reject`, rework the RFC in
   `draft`, add a new pending row and review again, or add the
   maintainer as a required reviewer. A new row is needed because
   `rfc review` refuses a row that already has a verdict.
9. Changed: anything the maintainer is asked to decide is an RFC; chat
   carries only read-backs, a kickoff, and answers to their questions.
10. Added: `roady task ready` is the command that commits the filled
    plan.
11. **The lead's measurement replaces L5.** Section 1 now has the
    lead's text: reports and briefs fill half the context, so a short
    report is asked for; resume the same agent for another round on the
    same work. "A short report" is also in the brief's fixed lines.
12. Added: the harness reports the context use (a status line or a
    context command).
13. Added: the new lead's read-back is its first message to the
    maintainer, who may show it to the old lead.
14. Dropped the scratch-file line in the records section (the brief's
    line holds it). `rfc signed` is now "lists what stands in their
    name". "Write and drive" is gone. "nothing else does" became "the
    tasks that may not start before the answer". Section 1 no longer
    says agents do every write.

Both suites ran from the commit hook: cairn 645 tests OK, roady 861
tests OK; `bin/cairn adr check`: no findings.

## Review round 2

Fixed in a0162e8, on top of ee3fe50. Line numbers are the reviewer's,
at ee3fe50. The skill is 200 lines.

1. An RFC reviewed by agents alone could not be accepted: step 5 ran
   `rfc state proposed` only with a human reviewer, and the flow
   refuses `draft` to `accepted`. Changed: once reviewed, the RFC
   always goes to `proposed`; only the read-back and `rfc verdict`
   depend on a human reviewer; step 6 then accepts it.
2. **The lead's decision:** a task that an RFC which is not accepted
   names under `blocks` is not launched, whatever its status, and no
   status is changed for it. The skill says the `git grep` only
   narrows the search; the `blocks:` list and the `state:` in each
   RFC's `00-meta.yml` decide. "Hold at backlog" is gone, because no
   command sets a ready task back to backlog. Read literally, a
   withdrawn or rejected RFC still blocks its tasks; noted under
   Follow-up in the result.
3. **The lead's decision:** a task whose review raised a signal is
   accepted only after that RFC is accepted or withdrawn, unless the
   RFC says the task's work stands either way. Added to exit `signal`
   in section 5.
4. Restored in section 7: "A later veto becomes a follow-up task;
   accepted work stands." To make room: removed `rfc signed` from step
   5, as the lead asked. Also shortened, keeping the rule: where
   preparers, filers and store-only work run (the reason "`task new`
   needs a checkout beside the store" is gone), and the findings
   paragraph ("`roady task new` commits each skeleton" is gone; the
   brief's exception for a filer still says it commits).

The commit hook ran both suites: cairn 645 tests OK, roady 861 tests
OK; `bin/cairn adr check`: no findings.

**The lead's decision**, closing the gap named in points 2 and 3 (in
90d7bf4): only an open RFC blocks, meaning one in state draft, proposed
or stale. An accepted, rejected, withdrawn or superseded RFC blocks
nothing. The rule for a task waiting to start and the rule for a task
under review now use the same words, "an open RFC (draft, proposed or
stale)". Suites at 90d7bf4: cairn 645 OK, roady 861 OK; `adr check` no
findings.

## Review rounds, closed by the lead

Tip after round 2: `90d7bf4`. The same reviewer re-checked it, walked
the RFC steps in a copy of the fixture store with the real commands,
and accepted.
