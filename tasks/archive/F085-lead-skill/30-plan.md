# F085 — plan

Words used below, explained once:

```yaml
lead:         the session that drives one milestone through subagents,
              often while the maintainer is away
memory file:  ~/.claude/projects/{keepclone}-keepclone/
              memory/how-a-lead-works.md, the lead's manual today. Read
              only; this task changes nothing under ~/.claude
the skill:    the new file roady/skills/milestone-lead.md
signal:       a reason a question needs more than the lead: users
              affected, hard to undo, wide scope, a written rule broken,
              the direction of the product (the design note's list)
RFC:          a record in the store for one question, its options and
              its answer (F083)
M01 … M69:    the rules of the memory file, numbered in the table below
N01 … N12:    rules the skill adds that the memory file does not have
```

## Open to veto

The design note (cairn: doc/design-notes/2026-10-04-agency-and-evidence.md)
is binding. These are the defaults taken where it and the task are
silent. The maintainer was not asked.

| # | Chosen | Alternative | Why |
| - | ------ | ----------- | --- |
| 1 | The skill ships with roady, in `roady/skills/` | cairn's `skills/` | It drives tasks with roady's commands (`roadmap`, `task`, `rfc`). `roady skills list` reads `roady/skills/*.md`; `.claude-plugin/plugin.json` already lists that directory. roady must not assume cairn, so cairn's commands appear as "where cairn is installed", as `task-execute` does |
| 2 | Name `milestone-lead` | `lead`, `lead-milestone`, `task-lead` | Noun then activity, as `task-review`, `rfc-review`, `adr-audit`, `workflow-retro`. A lead works one milestone. `lead` alone says nothing in a list of ten skills |
| 3 | One file, at most 200 lines with its frontmatter. No companion files. Mechanics a command's reference page holds are named, not copied | A short core plus sections read on demand | A skill is reached by name, and `skills install` links one file. A second file is reached by a path (CLAUDE.md forbids it) or needs a catalogue change (code). 200 lines is about 3k tokens, under 1% of a 550k stop; agent reports took 37–55% of a lead's context in the reports |
| 4 | CLAUDE.md names the skill in one sentence inside the Roadmap bullet "Follow the skill that matches the activity", and the "Start here" line about `roady/skills/` stops saying it holds only task activities | A new bullet; a section of its own | The criterion says "where it describes the roadmap workflow"; that bullet already lists skills by name. F084's row 15 leaves the "Start here" line to this task |
| 5 | `depends_on` gains F084 and F081 | Keep F083 only, and write "where available" for the other skills | The skill names `task-review` (F081) and `rfc-review` (F084). A skill naming a skill this installation does not ship is the drift the catalogue exists to prevent. F084 sits before F085 in the milestone; F081 sits after it, so `roadmap status -d` marks the order. Moving F085 is `roady task place`, a task-update step, not this preparation's |
| 6 | "closed N, filed M" comes from the store's git history since the lead's first store commit: roady's own subjects `chore(roadmap): accept <id>` and `chore(roadmap): create <id>`. Open questions come from `roady rfc waiting` | A new roady command that counts | This task changes text only. A counting command is code; if the history recipe proves fragile, that is a task of its own (P001) |
| 7 | Harness-neutral wording: "resume the same agent", "an isolated working tree", "the model the kickoff names" | Name the harness's tools and parameters | No shipped skill names a harness. roady ships to projects run by other harnesses. A project's memory keeps its harness details |
| 8 | No store edit. The store's `00-RULES.md` index is not changed | Add `leading_a_milestone: the milestone-lead skill` | The criteria name CLAUDE.md only. An index edit has to be mirrored into keepclone's store, and F081 edits the same block |
| 9 | `task-prepare` and `task-execute` keep their "Under a lead" sections as they are. The lead's brief carries "report a signal to the lead" | Add that line to both skills | F081 rewrites both skills now. The brief is the lead's own instrument |
| 10 | The lead records each review round in the task's `40-log.md`: the round, the reviewer's exit, the number of findings, and what the lead did with a signal | A review file in the task directory | F081's row 5 leaves "what the lead records about a review" to this task. `40-log.md` exists in every worked task |
| 11 | After the last review, only two changes go in without a re-check: a rewrap, and a rebase with no conflict. Anything else goes back to a reviewer before the accept | Keep "a word" among the trivial fixes (memory file, line 96) | The reports count 6 and 8 lead edits after the last review, none re-checked; a changed word can change meaning |
| 12 | The context stop is the number the kickoff names; with none, 55% of the context window. The lead checks it before every launch, and past it launches nothing | One fixed number | Windows differ by model. 550k of 1M is keepclone's setting today. Lead 7 launched a task after its stop |
| 13 | Where files go: scratch in the session's scratchpad, prefixed with the task id; what is about one task in that task's directory; what passes between lead and maintainer in an RFC; the harness's memory only for lasting rules about the project or the maintainer; nothing in a folder outside the checkout and the store | A lead's directory in the store | The note: the RFC is the record between lead and maintainer, and "no third place". The reports: decisions notes and 20 task folders in a screenshots folder |
| 14 | The next lead's kickoff is written in the lead's own voice and says it was written by the lead. It quotes the maintainer only with words they wrote | A text for the maintainer to paste as their own | Leads 6 and 7 wrote "the veto tables at the end stand unless I say otherwise" for the maintainer to paste |
| 15 | The lead never edits the milestone's `goal:`. A change to it is a question for the maintainer, as an RFC with the signal `direction` | The lead updates the goal at handover | The note: the goal is the current focus of a run of leads; direction needs agency |
| 16 | The rule table goes into `50-result.md`, with the list of what stays in keepclone's memory file. keepclone's files are not changed | Shrink the memory file in this task | A cairn lead may change keepclone only in minor docs; shrinking the file is the maintainer's step |
| 17 | `roady/doc/reference/skills.md` and `roady/doc/toolbox.md` list `milestone-lead` in their samples, and say `roadmap next` never reports it | Leave the docs | Keep docs true. F081 and F084 make the same kind of edit for their skills |

## Analysis

What exists today, on `main` at f0659cf.

```yaml
skills_catalogue: roady/bin/roady_lib/skills/catalog.py. `directory()`
                  is roady/skills/; `catalogue()` reads `*.md` there,
                  not recursively; a file's frontmatter `name` must equal
                  its stem; `install()` links one file per skill as
                  <name>/SKILL.md. cairn's catalogue is the same over
                  skills/
shipped:          roady/skills/: task-create 235 lines, task-execute
                  304, task-prepare 180, task-split 138, task-update 155.
                  skills/: adr-audit, design-sparring, workflow-retro
plugin:           .claude-plugin/plugin.json lists ./skills/ and
                  ./roady/skills/ as commands; a new file in either
                  appears with no manifest change
tests:            roady/bin/tests/test_skills.py,
                  WhatThisInstallationShipsTest, parses every shipped
                  skill. No test pins the number of skills or the samples
                  in roady/doc/reference/skills.md
lead_today:       no shipped text describes a lead beyond the "Under a
                  lead" sections of task-prepare (line 44) and
                  task-execute (line 89). The manual is the memory file,
                  176 lines, of which about 60 are keepclone's own
claude_md:        CLAUDE.md line 176, the Roadmap bullet listing roady's
                  and cairn's skills by name; "Start here" says
                  "`roady/skills/` has the task activities themselves"
docs_naming_skills: roady/doc/reference/skills.md (intro "create,
                  prepare, execute, split, update", the list sample,
                  "These are the names `roadmap next` reports", the error
                  sample, the install sample and its count);
                  roady/doc/toolbox.md, `skills list` ("The name it
                  prints is what `roadmap next` reports")
counts:           no roady command counts what a session closed or
                  filed. roady's store commits carry the subjects
                  `chore(roadmap): <verb> <id>` (task/transition.py 305)
                  and `chore(roadmap): accept <id>` (task/accept.py 280)
milestone_goal:   milestones/<dir>/meta.yml has `goal:`
not_on_main:      the `roady rfc` group (F083, in progress), `task-review`
                  (F081, in progress), `rfc-review` and the signal and
                  perspective vocabulary (F084, backlog). Names below are
                  taken from their plans and are assumptions
```

## The memory file, rule by rule

Verdicts: **general** moves into the skill, as written or amended;
**stays** is keepclone's own; **dropped** says why. § is the skill's
section in the outline below.

| # | Lines | Rule | Verdict | Where, and why |
| - | ----- | ---- | ------- | -------------- |
| M01 | 8-10 | A lead works one milestone through subagents (preparers, executors, reviewers, filers), often while the maintainer is away | general | §1 |
| M02 | 10-12 | It holds the order, the briefs, the files two tasks share, the maintainer's decisions; agents do every read, write and build | general | §1 |
| M03 | 12-14 | With the maintainer's permission for the session it commits, may pass that on, and accepts tasks | general, amended | §1: "both repositories" becomes "the repositories the kickoff names" |
| M04 | 14 | Never push | general | §1 |
| M05 | 16-19 | Why: tool output fills the lead's context; the maintainer's attention is scarcest; fresh review always found a defect | general | §1, one sentence |
| M06 | 24-25 | Work the milestone in its `tasks:` order; it outranks ICE | general | §3 |
| M07 | 25 | Keep 2-4 tasks ready | general | §3 |
| M08 | 26-27 | A preparer takes defaults and lists them as open to veto | general, amended | §3, §7: a question with a signal is reported to the lead, not defaulted (the note: preparers open no RFC, they report a signal) |
| M09 | 27-28 | Before `ready`, read only the veto table, boundaries and done gate | general, amended | §3: "Definition of done" (product checks and assumptions, F081). §8: the lead's reading is the lead's decision |
| M10 | 29-30 | A preparer names the claim each test proves; the executor picks the mutation | dropped | `task-prepare` §3 says it already, and F081's contract carries it. The lead does not repeat its agents' skills |
| M11 | 31-32 | Before a launch, read the whole `depends_on` against `roadmap status`; `ready` does not check it | general | §3 |
| M12 | 33 | Re-check the plan's references against current main | general | §3 |
| M13 | 33-34 | A task held at backlog gets `roady task ready` first | general | §3 |
| M14 | 34-35 | A default the lead overrides goes in the brief and the log | general | §4 |
| M15 | 38 | Subagents run on Opus | stays | The model is the project's and the maintainer's choice (the note leaves open which model a lead needs) |
| M16 | 38-39 | A fork inherits the lead's model; fork only when a brief would cost more than the context | general, amended | §4, without the harness's names |
| M17 | 40 | At most five agents; landings one at a time; about 200k tokens or less each | general | §4, as defaults a kickoff may change |
| M18 | 41 | One agent per plan phase only for a task too big for one context | general | §4 |
| M19 | 42-43 | Executors and reviewers run isolated and first detach at a sha: main for new work, the tip for a review | general | §4, without the harness's flag |
| M20 | 44 | Preparers read from `agent1`, isolated only to reproduce or render | general, amended | §4: "the lead's checkout"; `agent1` is keepclone's worktree name |
| M21 | 45-46 | Filers and store-only work run from `agent1`: `task new` needs a checkout beside the store | general, amended | §4, the same renaming |
| M22 | 47-49 | Resume an executor or reviewer for a second round, a rebase, or after a spend-limit stop; keep a reviewer's worktree until its re-check | general | §4, §5, without the harness's tool name |
| M23 | 50-53 | Every brief: scratch files prefixed with the task id; commit on the task branch; leave `ready`, `review` and store commits to the lead | general | §4, plus N12 |
| M24 | 54-56 | Live tests and `tool/measure` on the agent's own stack, never the shared `:8080` stack | stays | keepclone's services. The general part becomes N11 |
| M25 | 57-59 | An executor cannot `rebase -i` and is refused `reset --hard`; it folds with `cherry-pick -n` or `reset --soft`, and the lead moves the branch | stays | Depends on the harness and keepclone's permission settings |
| M26 | 62-66 | Two built cargo targets; never two agents on one; never a new one in a worktree | stays | cargo |
| M27 | 67-70 | Touch the `.rs` files before a build on a shared target | stays | cargo |
| M28 | 71 | Never `pkill cargo` | stays | cargo |
| M29 | 71-72 | Counts come from `cargo test --no-fail-fast` | stays | cargo |
| M30 | 72-73 | A new test that depends on random ids runs 20 times | stays | keepclone's test rule, and a reviewer's concern, not a lead's |
| M31 | 74-76 | `df -h /` at each landing; idle incremental directories; Docker prune; volumes are the maintainer's | stays | keepclone's disk use |
| M32 | 77-80 | Core message or binding changes one at a time; regenerate, never merge generated files | stays | keepclone's core |
| M33 | 83-84 | At hand-back run `roady task review`, then a fresh read-only reviewer; no accept without one | general | §5; the reviewer follows `task-review` |
| M34 | 84-88 | The reviewer runs the mutations, re-derives transforms, checks fakes against the core, checks each gate grep can fail | dropped | `task-review` (F081) carries the mutations and the reviewer's own probes; the fakes are keepclone's; gate greps end with F081 |
| M35 | 89-90 | Rebase onto a sha, never `main` by name; check files both tasks touch, migration numbers, docs | general | §5 |
| M36 | 91-96 | Accept from `agent1`: log and result name the tip; detach the worktree; switch to the branch; `accept --dry-run`; `accept --sha keepclone@<tip>` | general, amended | §5, short: the lead's checkout, the repository's name; the mechanics stay in `task accept`'s reference |
| M37 | 96-97 | Trivial fixes (a rewrap, a word, a clean rebase) the lead makes and amends first | general, amended | §5 and veto row 11: "a word" leaves the list; anything beyond a rewrap or a clean rebase is re-checked (N07) |
| M38 | 98 | A store-only task: status done, `organize`, commit | general | §5 |
| M39 | 99-100 | `task new` commits each skeleton; the lead commits the filled batch | general | §6 |
| M40 | 100 | A preparer that set `ready` itself: `organize`, commit | general | §3 |
| M41 | 101-102 | `task check` takes no id; read commands take `--roadmap` after the subcommand | dropped | Command syntax: `--help` and the reference answer it, and a copy in a skill drifts |
| M42 | 103-105 | After each hand-back remove the agent's worktree and branch; `git worktree list` at every landing | general | §5 |
| M43 | 106 | `chore/U009-…` and `doc/U010-…` are kept on purpose | stays | keepclone's branches |
| M44 | 109-111 | The fvm guard finds `mobile/` from the hook's directory; only an isolated agent runs the Flutter gate | stays | fvm |
| M45 | 112-117 | The harness refuses heredocs, `sed -i`, "enable" and more in agents' worktrees; agents use the edit tools, one command per call | stays | keepclone's permission settings |
| M46 | 120-124 | One agent on `emulator-5554` at a time, with a lock; reset it afterwards | stays | The emulator. Its general part is N11 |
| M47 | 125-127 | The emulator never composes; land on tests plus the non-composing check | stays | The emulator |
| M48 | 127-130 | A layout lands on its default with frames under `artifacts-<sha>/`, ignored by git; a veto becomes a follow-up | stays | keepclone's frames. The general part is in §10: what the maintainer must look at goes in the task's directory |
| M49 | 129-130 | No task waits at review for a device | general, amended | §5: no task waits at review for a step only the maintainer can run; the step goes in its result |
| M50 | 131-132 | Give the full absolute path of a file put up for the maintainer | general | §9 |
| M51 | 133 | Results go in `50-result.md`, "## Device check" | stays | The heading is keepclone's; results in the result is `task-execute`'s already |
| M52 | 134-135 | `screenshots/phone-checks-<sha>.md` holds only current state | stays | keepclone's path. It contradicts §10 ("no folder outside the checkout and the store"); the maintainer decides it when shrinking the file |
| M53 | 136-140 | A new APK only when asked; agents run emulator steps first; phone steps batched per APK; the S23 only on their word | stays | Devices |
| M54 | 143-146 | A fork with no obvious default: hold the task at backlog with a plain explanation, an example and a recommendation; go on | general, amended | §7: with a signal it becomes an RFC whose `blocks:` names the task; without one the lead decides and logs it. "A held task keeps no target and no message-change turn" stays (cargo, core) |
| M55 | 147-148 | An obvious default: take it, list it in the veto table; a veto becomes a follow-up; landed work stands | general, amended | §7, §8: it is recorded as the lead's decision, not reviewed |
| M56 | 149-150 | An ADR changes only on the maintainer's word, never inside a review round; hold the question | general, amended | §7: the held question is an RFC (signal: a written rule broken) |
| M57 | 150-151 | A design question gets a design-sparring round first | general | §7 |
| M58 | 151-152 | An authorised ADR revision is drafted in the task and named for the maintainer to read at the accept | general, amended | §5, §8: a record that says the maintainer reads something at the accept holds that accept for them. Lead 7 accepted 8 such tasks with no reply |
| M59 | 153-154 | Measure before bringing a performance fork | general | §7 |
| M60 | 154-155 | Do not start tasks from another milestone | general | §3 |
| M61 | 156-161 | Also read nine linked memory files | dropped | A list of paths into one project's memory. What moves from each is in the next table |
| M62 | 164-166 | A new lead reads its kickoff, reports state against the board, asks only what the notes cannot answer, waits for "go" | general, amended | §2: it reads the milestone's goal, the board and the open RFCs first; the kickoff adds only what those cannot show |
| M63 | 167 | Stop at 550k of 1M context | general, amended | §11 and veto row 12: the kickoff's number, checked before every launch (N08). "550k of 1M" stays in keepclone as its number |
| M64 | 167-168 | Or stop when all that is left waits on the maintainer | general | §11 |
| M65 | 168-169 | Land running work or stop it where every status is true | general | §11 |
| M66 | 170 | File every finding by the findings rule | general | §11 |
| M67 | 170-173 | Give the next lead's kickoff: only what the board cannot show, what waits on the maintainer, "closed N, filed M" | general, amended | §11: the lead's own voice (N02); what waits from `rfc waiting`; counts from the store (N03); "a device left in a special state" becomes "a shared resource" |
| M68 | 173 | Go read-only | general | §11 |
| M69 | 173-176 | Check the new lead's read-back once: confirm what is right; recommend an answer or name the maintainer's call | general | §11 |

Counts: 46 general (16 of them amended), 19 stay, 4 dropped; 69 rules.

The linked memory files, and two more a lead must follow:

| File | Verdict | Where, and why |
| ---- | ------- | -------------- |
| frame-forks-from-the-users-side | general part moves | §7, §9: the user's side first, every internal name explained, a fork only with real options. The F077 story stays |
| write-plainly (both projects) | moves | §9. The note on the maintainer's language stays in memory |
| protect-the-maintainers-call-stack (both projects) | moves | §9 |
| fold-in-by-default-file-what-matters | moves | §6, with "loses data, freezes the app" written as "breaks what the product guarantees" |
| maintainer-explores-before-choosing | stays | This maintainer's way of deciding. The RFC's options with a recommendation does not contradict it |
| a-permanent-break-is-a-design-point | stays | A preparation rule; `task-prepare`'s domain, not a lead's |
| adrs-record-the-target-not-the-transition | stays | About what an ADR says; keepclone's records |
| web-shell-lives-in-v2-2, show-colour-decisions-rendered, old-client-features-are-never-dropped | stay | keepclone's product and milestones |

## Rules the skill adds

| # | Rule | From |
| - | ---- | ---- |
| N01 | A question with a signal becomes an RFC the lead writes and drives. Small calls without a signal stay in the task's veto table and log | Context `rfc`; the note |
| N02 | The lead never writes the maintainer's consent: no text in their voice, no "stands", no "answered" for what was not answered. What the maintainer did not read is the lead's decision, and the record says "lead's decision, not reviewed" | Context `honest`; the reports: kickoffs in the maintainer's voice, unread veto tables |
| N03 | "closed N, filed M" and the open questions come from the store's history and `rfc waiting`, never from memory | Context `counts`; lead 7 said 30 for 36, lead 8 said 26 for 44 |
| N04 | The next lead reads the milestone's goal, the board and the open RFCs; the kickoff names only what those cannot show | Context `handover` |
| N05 | One question at a time, plain words, no side findings in chat; stay on the maintainer's topic | Context `attention`; protect-the-maintainers-call-stack |
| N06 | Where working files go (veto row 13) | Context `artifacts` |
| N07 | Any change after the last review, beyond a rewrap or a clean rebase, goes back to a reviewer before the accept | Reports: 6 and 8 edits after review; 3 rounds accepted without a re-check |
| N08 | The context stop is checked before every launch; past it, nothing new starts | Lead 7 passed its stop and launched a task after it |
| N09 | Every signal a reviewer, executor or preparer reports gets a judgement in the task's log: an RFC, or "decided by the lead", with the reporter's words and the reason no RFC was opened | Reports: every "for the maintainer" became the lead's decision, unrecorded |
| N10 | Each review round is one line in the task's `40-log.md` (veto row 10) | F081's row 5 |
| N11 | A resource two agents cannot share (a build directory, a running service, a port) is held by one agent at a time; the project's own notes name which | General part of M24, M26, M46 |
| N12 | Every brief also says: report a signal to the lead; write for the maintainer in plain words | The note; write-plainly |

## Implementation Strategy

Write one file, `roady/skills/milestone-lead.md`, in the shape of its
siblings: frontmatter, a version (1.0), then numbered sections. Write
it in plain, literal sentences. Name commands, never paths. Name no
project, no task id and no harness tool.

The outline, with the rules each section carries:

```yaml
frontmatter: name milestone-lead; description says it drives one
             milestone through subagents while the maintainer is away,
             and ends "Use when asked to lead a milestone or to work the
             board through agents"
1_what_a_lead_is:  scope may / must_not; permission; why (M01-M05)
2_start:           read the milestone's goal, `roadmap status`,
                   `roadmap next`, `rfc waiting`, then the kickoff;
                   report state; start nothing before "go" (M62, N04)
3_order:           milestone order, 2-4 ready, what to read before
                   `ready`, the checks before a launch, no other
                   milestone (M06-M09, M11-M13, M40, M60)
4_agents:          how many, isolation, where each kind runs, resume,
                   the fixed lines of every brief, shared resources
                   (M14, M16-M23, N11, N12)
5_review_accept:   `task review`, a fresh reviewer on `task-review`,
                   its three exits, one log line per round, re-check
                   after any change, rebase onto a sha, accept from the
                   lead's checkout, store-only tasks, worktree cleanup,
                   no task waits for a maintainer-only step, an accept
                   the record reserves for the maintainer is theirs
                   (M33, M35-M38, M42, M49, M58, N07, N10)
6_findings:        fix small findings in the task, file what matters,
                   placement, wording from the stakeholder's side
                   (M39, fold-in-by-default)
7_questions:       the routing of the note (a tool, the maintainer, or
                   an agent that records it); signals; every reported
                   signal judged in the log; an RFC: `rfc new`, the
                   header, options 2-3 with a recommendation, pending
                   reviewer rows, a fresh agent on `rfc-review`, the
                   maintainer as required reviewer when the question
                   needs agency or reviewers disagree; `rfc state`;
                   ADRs, design-sparring, measure first; defaults
                   (M54-M57, M59, N01, N09)
8_honest_records:  never the maintainer's voice; the lead's decision is
                   recorded as the lead's; counts from the store
                   (M09, M55, M58, N02, N03)
9_attention:       one question at a time, plain words, user's side,
                   no side findings, full paths (M50, N05)
10_files:          where each kind of file goes (N06)
11_stop_handover:  the stop, checked before each launch; the four
                   steps; the kickoff in the lead's voice; the
                   read-back check (M63-M69, N08)
```

The RFC steps assume F083's and F084's names: `roady rfc new`, `rfc
path`, `rfc state`, `rfc waiting`, `rfc show`, the lead adding pending
agent rows that `rfc review` fills, and `rfc state <id> <same state>`
committing the lead's edits of the header. If a name landed
differently, use the landed one and log it.

Then the docs that name skills: CLAUDE.md (veto row 4),
`roady/doc/reference/skills.md` and `roady/doc/toolbox.md` (row 17).
Then `50-result.md`: the two tables above, updated to what the skill
holds, and a list for the maintainer of what stays in keepclone's
memory file (every row marked "stays", and the linked files that stay).

Rejected on the way: a core file plus files read on demand (row 3);
the skill in cairn (row 1); a counting command (row 6); a list of the
lead's decisions for the maintainer to read afterwards (the note
rejects it); a second record of every veto row (the note rejects it).

## Files to Modify

```yaml
new:
  roady/skills/milestone-lead.md:  the skill
changed:
  CLAUDE.md:                       the Roadmap bullet names the skill;
                                   "Start here" stops saying
                                   roady/skills/ holds only task
                                   activities (veto row 4)
  roady/doc/reference/skills.md:   the list sample, the error sample,
                                   the install sample and its count;
                                   `roadmap next` never reports it
  roady/doc/toolbox.md:            `skills list`: the same sentence
store (this task's directory only):
  40-log.md, 50-result.md:         the log; the result with the rule
                                   tables and the list for the
                                   maintainer
```

## Task Checklist

1. Check the assumptions under Definition of done; log any that broke.
2. Write the skill, section by section, against the tables above.
   Claim: every row marked general, and every N rule, has a sentence
   in the section the table names.
3. Edit CLAUDE.md, `roady/doc/reference/skills.md`,
   `roady/doc/toolbox.md`.
4. Run the product checks.
5. Write `50-result.md`: evidence per acceptance criterion, the rule
   tables as the skill now holds them, and the list of what stays in
   keepclone's memory file.
6. Propose one commit message for the cairn checkout carrying
   `Closes F085`.

## Boundaries

- **Nothing under `~/.claude` and nothing under
  `{keepclone}/keepclone` changes**: not the memory file, not the
  store, not the checkout. Shrinking the memory file is the
  maintainer's step.
- **No code and no test.** Nothing under `bin/` or `roady/bin/`
  changes. `test_skills.py`'s catalogue test covers the new
  frontmatter.
- **No other skill changes.** `task-prepare`, `task-execute`,
  `task-review`, `rfc-review` and cairn's skills stay as they are
  (veto row 9).
- **In the store, only this task's directory.** Not `00-RULES.md`,
  `instructions.md`, `schema.yml`, a milestone or another task (veto
  row 8). The milestone's order is not changed here (veto row 5).
- **The design note is not re-decided.** No default that lands at a
  date. No list of lead decisions for the maintainer to read. No
  second record of the veto rows. The three reviewer exits and the RFC
  fields are as F081 and F083 built them.
- **The skill names no project, task id or harness tool**, and none of
  the words keepclone, cargo, device, fvm, emulator, APK, agent1.
- **The skill names only commands and skills that exist** in the
  installation when it lands.
- **At most 200 lines** with the frontmatter (veto row 3).
- **`WORKFLOW.md`, `roady/README.md` and `.claude-plugin/` stay** as
  they are: the first is one task's loop, the others need no change
  for a new file in `roady/skills/`.

## Definition of done

### Product checks

From the checkout root, as CLAUDE.md gives them:

```bash
uv run --python 3.11 --with pyyaml -m unittest discover -s bin/tests
cd roady && uv run --python 3.11 --with pyyaml -m unittest discover -s bin/tests
bin/cairn adr check
```

Add any other check the diff turns out to call for.

### Assumptions about the tree

Made on 2026-10-04, at f0659cf. Check each before the first edit. A
broken one is a log line; adapt and go on.

- F081, F083 and F084 have landed on `main`. `roady skills list` names
  `task-review` and `rfc-review`; `roady rfc --help` lists `new`,
  `path`, `check`, `waiting`, `show`, `state` and `review`.
- `task-review` has three exits: accept, back to the executor, and a
  signal reported to the lead. The reviewer writes no file and reports
  to whoever started it.
- The lead names an RFC's perspectives by adding pending agent rows;
  a fresh agent on `rfc-review` fills them through `rfc review`.
- The signal words are `users-affected`, `hard-to-undo`, `wide-scope`,
  `rule-broken`, `direction`, read from the store's RFC vocabulary.
- `roady/skills/` holds the five task skills plus `task-review` and
  `rfc-review`, and the catalogue reads `*.md` there, not
  recursively.
- No test pins the number of skills or the samples in
  `roady/doc/reference/skills.md`.
- roady's store commits carry `chore(roadmap): create <id>` and
  `chore(roadmap): accept <id>`.
- `roady task ready` does not check `depends_on`.
- CLAUDE.md's Roadmap bullet still lists the skills by name; F081 may
  have added `task-review` to it.
- `bin/cairn context` fails with "declares no registries"; this is
  known and does not block.

### Claims per acceptance criterion

| Criterion | The claim to show |
| --------- | ----------------- |
| 1. The skill ships, with the general rules and the six points | `roady skills list` names `milestone-lead`. Each row marked general and each N rule has its sentence in the skill; the six points of the Context and the six failures of the session reports each have a rule |
| 2. No rule names keepclone, cargo, a device or fvm | The skill contains none of those words, nor emulator, APK or agent1 |
| 3. The result lists every rule | `50-result.md` has one row per rule M01–M69 with its verdict, a reason for each dropped one, and a list for the maintainer of what stays in keepclone's memory file |
| 4. CLAUDE.md names the skill | The Roadmap section's skill bullet names `milestone-lead` and says when a session loads it |

## Risks

- **Names move before landing.** F083, F084 or F081 may land with other
  command or skill names. What would show it: `roady rfc --help` or
  `roady skills list` not naming what the skill says.
- **Three tasks edit the same lines.** F081 and F084 change the CLAUDE.md
  bullet and the samples in `skills.md`. What would show it: a conflict
  at rebase, or a sample listing one new skill and not the other.
- **The skill grows past 200 lines.** Sixty-odd rules in one file pull
  toward length. What would show it: the line count; then cut copies of
  what other skills or reference pages say.
- **The context stop cannot be read.** A lead may have no number for
  its own context use. What would show it: a lead that cannot follow
  N08; the rule then needs the harness's display, which the skill
  cannot name.
- **The count recipe depends on commit subjects** roady does not treat
  as a contract. What would show it: a filed count of 0 while the
  store's history has `create` commits in the period.
- **Two manuals for a while.** Until the maintainer shrinks keepclone's
  memory file, a keepclone lead reads both, and they differ on the
  amended rules. The result's list is what lets the maintainer close
  that.
