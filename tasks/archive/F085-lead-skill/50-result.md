# F085 — result

## Commit

On branch `feat/F085-lead-skill`, cut at 5b66805. Four commits; the
tip is 90d7bf4. Not pushed, not merged.

```text
feat(roadmap): give a lead its manual as a skill, not one project's memory

How a lead works lived in a memory file of one project, which cairn's
own leads read with parts crossed out. It lacked what the design round
of 2026-10-04 settled: an RFC for a question with a signal, records
that never claim the maintainer's consent, counts read from the store,
and a re-check after any edit that follows the last review.

Closes F085
```

```text
fix(roadmap): put every signal in an RFC, and keep agents' trees and store commits right

Review round 1 of F085 found the skill removing an executor's tree
before its accept, deciding signals outside an RFC, forbidding the
store commits that filers and RFC reviewers exist to make, launching
tasks an open RFC blocks, and a count that missed hand-closed tasks.
It also asked for a re-check after store bookkeeping, and was too
strict about resuming agents.
```

```text
fix(roadmap): let an RFC reviewed by agents alone be accepted, and hold what it blocks

Review round 2 of F085: the skill moved an RFC to proposed only when
the maintainer reviewed it, so one reviewed by agents alone could not
be accepted. It set blocked tasks back to backlog, which no command
does, and said nothing about accepting a task whose review raised a
signal. The rule on a later veto, cut in round 1, is back.
```

```text
fix(roadmap): let only an open RFC hold a task back

An RFC that was rejected, withdrawn or superseded kept the tasks it
named from launch for good, while a withdrawn one released a task
under review. Both rules now name the same open states: draft,
proposed and stale.
```

The later commits carry no footer, as the lead asked; the first
carries `Closes F085`.

## Steps the lead's brief took over

- `roady task start` and `roady task review`: not run here; the lead
  runs them.
- The commits in the worked repository: made on the task branch, as
  the brief said. Nothing was committed in the store; this file and
  `40-log.md` are left uncommitted for the lead.
- Six rules settled after the plan, given in the brief, marked "added
  by the lead" below (L1 to L6). In review round 1 the lead replaced
  L5 with a measured version and took two decisions (every signal is
  an RFC; the cost text). In round 2 the lead took three more: an open
  RFC keeps the tasks it blocks from launch; a task whose review raised
  a signal is not accepted while its RFC is open; and "open" means
  draft, proposed or stale. All are logged as the lead's in
  `40-log.md`.

## Summary

A new skill, `milestone-lead`, ships with roady in `roady/skills/`. A
lead loads it by name at its start. It carries the general rules of the
memory file `how-a-lead-works.md` (in keepclone's harness memory), the
twelve rules the plan added (N01 to N12), the six rules added by the
lead (L1 to L6) and the corrections of review rounds 1 and 2. It has 200
lines, the frontmatter included, and eight sections:

```text
1. What a lead is           5. Review and accept
2. Start                    6. Findings and questions
3. Order and preparation    7. Records, files and the maintainer's attention
4. Agents                   8. Stop and hand over
```

CLAUDE.md names the skill and says when a session loads it. The skills
reference and the toolbox list it and say `roadmap next` never reports
it. Nothing under `~/.claude` and nothing under
`{keepclone}/keepclone` was changed. Shrinking the memory file is
the maintainer's step; the list for it is at the end of this file.

## Acceptance Criteria

1. **The skill ships, is listed, and carries the general rules and the
   six points.** `roady/bin/roady skills list` prints `milestone-lead`
   as its first line, and `skills path milestone-lead` prints
   `roady/skills/milestone-lead.md`. On the base, `git ls-tree
   --name-only 5b66805 roady/skills/` lists seven files and no
   `milestone-lead.md`, so the listing could not have named it. The
   rule table below gives, for every rule marked "moved", the section
   that holds it; I read each section against the table. The six
   points of the description's Context, and the six failures of the
   session reports, each have a rule; see "The six points" below.
2. **No rule names keepclone, cargo, a device or fvm.** `grep -c -i -E
   "keepclone|cargo|device|fvm|emulator|apk|agent1"` on the skill
   prints 0. The same grep on the memory file prints 30, so the grep
   can find these words. `grep -c -E "\b[A-Z][0-9]{3}\b"` (a task id)
   on the skill prints 0; on `task-execute.md` it prints 1, so that
   pattern can match too. The skill names no harness tool: no
   "SendMessage", "isolation", "scratchpad" or "fork" (grep, 0 lines).
3. **The result lists every rule of the memory file.** The table below
   has one row per rule, M01 to M69, with its verdict, and a reason for
   each one that stays or is dropped. The linked memory files have a
   table of their own.
4. **CLAUDE.md names the skill where it describes the roadmap
   workflow.** `grep -n milestone-lead CLAUDE.md` prints line 181, in
   the Roadmap bullet "Follow the skill that matches the activity": "A
   session that drives a milestone through agents loads
   `milestone-lead` at its start". On the base, `git show
   5b66805:CLAUDE.md | grep -c milestone-lead` prints 0.

## The six points and the six failures

| Point or failure | Where the skill says it |
| ---------------- | ----------------------- |
| rfc: when a lead opens an RFC and picks its reviewers | §6: every signal is an RFC; steps 1 to 6; when the maintainer is a required reviewer |
| honest: never the maintainer's consent | §7, first two bullets; §8, the kickoff in the lead's own voice |
| counts: from the store's commands | §7, the counts bullet; §2 step 2 notes the start time |
| handover: goal, board, open RFCs; the kickoff adds the rest | §2 steps 1 to 3; §8, the kickoff and read-back bullets |
| attention: one question, plain words, no side findings | §7, the last three bullets; chat carries only read-backs, a kickoff and answers |
| artifacts: where working files go | §7, the files bullet; §4, the brief's scratch-file line |
| Leads wrote consent in the maintainer's voice | §7, first bullet; §8, "in your own voice and says you wrote it" |
| A lead miscounted the tasks it filed | §7, counts from one `git log --since` over the store |
| Edits after the last review, accepted without a re-check | §5, "change nothing in the work without a new check" (L3) |
| A lead passed its own context stop | §8, "Check before every launch; past it, start nothing" |
| Every reviewer's "for the maintainer" became the lead's decision | §6, every signal is an RFC, logged with the reporter's words; §5, the round line |
| Veto tables unread, recorded as if reviewed | §3, "Your reading is your decision"; §7, "the lead's decision, not reviewed" |

## The memory file, rule by rule

Line numbers are those of `how-a-lead-works.md` as read on 2026-10-05.
"Moved" means the skill holds it; "amended" says what changed. "Stays"
means it is keepclone's own and remains in the memory file. "Dropped"
means it leaves the memory file and does not go into the skill.

| # | Lines | Rule | Verdict | Where, and why |
| - | ----- | ---- | ------- | -------------- |
| M01 | 8-10 | A lead works one milestone through subagents | moved | §1 |
| M02 | 10-12 | It holds order, briefs, shared files, decisions; agents do every read, write, build | moved, amended | §1: agents do the reading; the lead writes RFCs and logs itself |
| M03 | 12-14 | With permission it commits, may pass that on, accepts | moved, amended | §1: "both repositories" became "the repositories the kickoff names" |
| M04 | 14 | Never push | moved | §1 |
| M05 | 16-19 | Why: context, the maintainer's attention, fresh review finds defects | moved, amended | Split: §1 (context and cost, the lead's measured text), §5 ("even when every check passed"), §7 (attention) |
| M06 | 24-25 | Work the milestone in its `tasks:` order; it outranks ICE | moved | §3 |
| M07 | 25 | Keep 2-4 tasks ready | moved | §3 |
| M08 | 26-27 | A preparer takes defaults, lists them open to veto | moved, amended | §3: a question with a signal is reported to the lead, not defaulted |
| M09 | 27-28 | Before `ready`, read only the veto table, boundaries, done gate | moved, amended | §3: "Definition of done"; the lead's reading is the lead's decision; `task ready` commits the plan |
| M10 | 29-30 | A preparer names each test's claim; the executor picks the mutation | dropped | `task-prepare` and `task-review` carry it; a lead does not repeat its agents' skills |
| M11 | 31-32 | Read the whole `depends_on` against `roadmap status`; `ready` does not check it | moved | §3 |
| M12 | 33 | Re-check the plan's references against current main | moved | §3 |
| M13 | 33-34 | A task held at backlog gets `task ready` first | moved | §3 |
| M14 | 34-35 | A default the lead overrides goes in the brief and the log | moved | §3 |
| M15 | 38 | Subagents run on Opus | stays | The model is the project's choice. The skill says "the model the kickoff names" |
| M16 | 38-39 | A fork inherits the lead's model; fork only when a brief costs more | moved, amended | §4, without the harness's word "fork" |
| M17 | 40 | At most five agents; landings one at a time; ~200k tokens each | moved | §4, as defaults a kickoff may change |
| M18 | 41 | One agent per plan phase only for a task too big | moved | §4 |
| M19 | 42-43 | Executors and reviewers isolated, detached at a sha | moved | §4, without the harness's parameter |
| M20 | 44 | Preparers read from `agent1` | moved, amended | §4: "your checkout" |
| M21 | 45-46 | Filers and store-only work from `agent1` | moved, amended | §4: "your checkout" |
| M22 | 47-49 | Resume for a second round, a rebase, a spend-limit stop; keep a reviewer's worktree | moved, amended | §1: resume the same agent for another round on the same work; §4: when each agent's tree is removed |
| M23 | 50-53 | Every brief: scratch prefix, commit on the branch, store to the lead | moved, amended | §4: no status command, no store commit, except `task new` for a filer and `rfc review` for an RFC reviewer; with N12, L6 and a short report |
| M24 | 54-56 | Live tests on the agent's own stack, never `:8080` | stays | keepclone's services. The general part is N11 (§4) |
| M25 | 57-59 | Executors cannot `rebase -i` or `reset --hard`; fold another way | stays | keepclone's harness permissions |
| M26 | 62-66 | Two built cargo targets; never two agents on one | stays | cargo. The general part is N11 |
| M27 | 67-70 | Touch the `.rs` files before a build on a shared target | stays | cargo |
| M28 | 71 | Never `pkill cargo` | stays | cargo |
| M29 | 71-72 | Counts from `cargo test --no-fail-fast` | stays | cargo |
| M30 | 72-73 | A test on random ids runs 20 times | stays | keepclone's test rule; a reviewer's concern |
| M31 | 74-76 | `df -h /`, incremental directories, Docker prune | stays | keepclone's disk |
| M32 | 77-80 | Core message or binding changes one at a time; regenerate | stays | keepclone's core |
| M33 | 83-84 | `task review`, then a fresh reviewer; no accept without one | moved | §5, on the `task-review` skill; `task review` again before each re-check |
| M34 | 84-88 | The reviewer runs mutations, re-derives transforms, checks fakes and gate greps | dropped | `task-review` carries the reviewer's own checks; fakes are keepclone's; gate greps are gone |
| M35 | 89-90 | Rebase onto a sha; check shared files, migration numbers, docs | moved | §5: "numbered files such as migrations" |
| M36 | 91-96 | Accept from `agent1`: notes name the tip, detach, switch, dry run, accept | moved, amended | §5, with L4. `--sha` mechanics stay in `task accept --help` |
| M37 | 96-97 | Trivial fixes (rewrap, a word, a clean rebase) the lead makes | moved, amended | §5, replaced by L3 as round 1 settled it: the review's own store records and store text the reviewer named are no change to the work; a clean rebase needs every suite re-run, not a new review. A rewrap and a word go back to a reviewer |
| M38 | 98 | A store-only task: done, organize, commit | moved, amended | §5: committed with the subject `chore(roadmap): accept <ID>`, so the count finds it |
| M39 | 99-100 | `task new` commits each skeleton; the lead commits the batch | moved | §6 (the batch); §4 (a filer's `task new` commits) |
| M40 | 100 | A preparer that set `ready` itself: organize, commit | moved | §3 |
| M41 | 101-102 | `task check` takes no id; where `--roadmap` goes | dropped | Command syntax: `--help` answers it, and a copy drifts |
| M42 | 103-105 | Remove the agent's worktree and branch; `git worktree list` | moved, amended | §4: an executor's tree stays until the accept, a reviewer's until its last re-check; only the agent's own scratch branch goes, never the task branch. §5: `git worktree list` at every accept |
| M43 | 106 | `chore/U009-…` and `doc/U010-…` kept | stays | keepclone's branches |
| M44 | 109-111 | The fvm guard and the Flutter gate | stays | fvm |
| M45 | 112-117 | Commands the harness refuses in agents' worktrees | stays | keepclone's permission settings |
| M46 | 120-124 | One agent on the emulator, with a lock | stays | The emulator. The general part is N11 |
| M47 | 125-127 | The emulator never composes | stays | The emulator |
| M48 | 127-130 | A layout lands with frames under `artifacts-<sha>/` | stays | keepclone's frames. The general part is §7: what the maintainer must look at goes in the task's directory |
| M49 | 129-130 | No task waits at review for a device | moved, amended | §5: "for a step only the maintainer can run" |
| M50 | 131-132 | Give the full absolute path of an artifact | moved | §7 |
| M51 | 133 | Results under "## Device check" | stays | keepclone's heading |
| M52 | 134-135 | `screenshots/phone-checks-<sha>.md` | stays | keepclone's path. It contradicts §7 ("no file outside the checkout and the store"); the maintainer decides it |
| M53 | 136-140 | APK, emulator steps, phone steps, the S23 | stays | Devices |
| M54 | 143-146 | A fork with no obvious default: hold at backlog, explain, recommend | moved, amended | §6: a question with a signal is an RFC whose `blocks` names the task; §3: a task an open RFC (draft, proposed or stale) blocks is not launched, whatever its status, and no status changes. §5: a task whose review raised a signal is not accepted while that RFC is open. "No target and no message-change turn" stays (cargo, core) |
| M55 | 147-148 | An obvious default: take it, veto table; a veto is a follow-up; landed work stands | moved, amended | §7: what the lead decides without a signal stays in the veto table and log as the lead's decision, not reviewed; a later veto becomes a follow-up task; accepted work stands |
| M56 | 149-150 | An ADR changes only on the maintainer's word; hold the question | moved, amended | §6: the held question is an RFC |
| M57 | 150-151 | A design question gets a design-sparring round first | moved | §6, "where cairn is installed" |
| M58 | 151-152 | An authorised ADR revision is named for the maintainer at the accept | moved, amended | §5: write that the maintainer reads something at the accept only if you will wait |
| M59 | 153-154 | Measure before a performance fork | moved | §6 |
| M60 | 154-155 | No tasks from another milestone | moved | §3 |
| M61 | 156-161 | Also read nine linked memory files | dropped | A list of paths into one project's memory; the next table sorts them |
| M62 | 164-166 | A new lead reads its kickoff, reports state, waits for "go" | moved, amended | §2: goal, board and open RFCs first; the kickoff adds the rest |
| M63 | 167 | Stop at 550k of 1M | moved, amended | §8: the kickoff's number, else 55%, read from what the harness reports, checked before every launch. "550k of 1M" stays as keepclone's number |
| M64 | 167-168 | Or when all that is left waits on the maintainer | moved | §8 |
| M65 | 168-169 | Land or stop running work so every status is true | moved | §8 |
| M66 | 170 | File every finding by the findings rule | moved | §8, pointing at §6 |
| M67 | 170-173 | The next lead's kickoff: what the board cannot show, "closed N, filed M" | moved, amended | §8: the lead's own voice; "a device" became "a shared resource"; counts from §7 |
| M68 | 173 | Go read-only | moved | §8 |
| M69 | 173-176 | Check the new lead's read-back once | moved, amended | §8: the read-back is the new lead's first message to the maintainer, who may show it to the old lead |

Counts: 46 moved (23 of them amended), 19 stay, 4 dropped; 69 rules.

### The linked memory files

| File | Verdict | Where, and why |
| ---- | ------- | -------------- |
| frame-forks-from-the-users-side | general part moved | §7: what the user sees first, every internal name explained, a choice only with real options. The story of the session it came from stays |
| write-plainly | moved | §7, and §4 (every brief says it) |
| protect-the-maintainers-call-stack | moved | §7: one question at a time, stay on the topic, side findings out of chat |
| fold-in-by-default-file-what-matters | moved | §6, "loses data, freezes the app" written as "breaks what the product guarantees"; "closed N, filed M" in §8 |
| maintainer-explores-before-choosing | stays | This maintainer's way of deciding |
| a-permanent-break-is-a-design-point | stays | A preparation rule, not a lead's |
| adrs-record-the-target-not-the-transition | stays | About what keepclone's ADRs say |
| web-shell-lives-in-v2-2, show-colour-decisions-rendered, old-client-features-are-never-dropped | stay | keepclone's product and milestones |

### Rules the skill adds

| # | Rule | Where |
| - | ---- | ----- |
| N01 | Every question with a signal becomes an RFC; the lead proposes the answer, one fresh agent reviews it, and the maintainer is a required reviewer for users affected in a way hard to undo, a broken ADR or principle, the product's direction, or disagreeing reviewers (amended in round 1, the lead's decision). Once reviewed it always goes to `proposed`, then `accepted` (round 2) | §6 |
| N02 | Never the maintainer's consent; what they did not read is the lead's decision | §7, §8 |
| N03 | "closed N, filed M" from one `git log --since` over the store, said to cover every session's work; what waits from `rfc waiting` | §7 |
| N04 | The next lead reads the goal, the board and the open RFCs; the kickoff adds the rest | §2, §8 |
| N05 | One question at a time, plain words, no side findings in chat; chat carries only read-backs, a kickoff and answers | §7 |
| N06 | Where working files go; anything the maintainer is asked to decide is an RFC | §7 |
| N07 | A change after the last review goes back to a reviewer | §5, as L3 amends it |
| N08 | The context stop is checked before every launch, read from what the harness reports | §8 |
| N09 | Every reported signal gets a log line: the reporter's words and the RFC's id | §6 |
| N10 | Each review round is one line in `40-log.md` | §5 |
| N11 | A resource two agents cannot share is held by one at a time | §4 |
| N12 | Every brief: report a signal to the lead; plain words; a short report | §4 |
| L1 | Added by the lead. A human's verdict is read back to the maintainer exactly and written with `rfc verdict --recorded-by` only after their yes; a trace, not a lock. `rfc signed` was removed in round 2: the maintainer reads it, not the lead | §6, step 5 |
| L2 | Added by the lead. A decision the lead takes is recorded as the lead's; seen without objection is "seen, not vetoed", never "reviewed" or "approved" | §7 |
| L3 | Added by the lead, sharpened in round 1. After a reviewer's last check, nothing in the work changes without a re-check. The review's own store records and store text the reviewer named are no change to the work; a clean rebase needs every suite re-run, not a new review; each logged | §5 |
| L4 | Added by the lead. Before `task accept`, the branch contains the current `main` (rebase onto a hash if it moved); the accept's output is read before a dependent step; never chained | §5 |
| L5 | Added by the lead, replaced in round 1 by the lead's measured text: every step re-reads the whole context; reports and briefs fill half of it, so ask for short reports and let agents read; one complete message; resume the same agent for another round on the same work | §1 |
| L6 | Added by the lead. A reviewer that cannot run its own probes says so, and the lead logs it | §4 (the brief), §5 (the round line) |

## For the maintainer: what stays in the memory file

When you shrink `how-a-lead-works.md`, these are keepclone's own and
stay. Everything else in it is in the skill or dropped, as the table
says.

- Subagents run on Opus (M15), and the stop at 550k of 1M (from M63).
- The agent's own stack, never the shared `:8080` stack (M24).
- How an executor folds commits without `rebase -i` or `reset --hard`
  (M25), and the commands the harness refuses in agents' worktrees
  (M45).
- Everything under "Cargo targets, disk and bindings" (M26 to M32),
  and "a held task keeps no target and no message-change turn" (from
  M54).
- The kept branches `chore/U009-…` and `doc/U010-…` (M43).
- Everything under "The guard" about fvm (M44) and under "Devices"
  (M46, M47, M48, M51, M52, M53).
- The links to maintainer-explores-before-choosing,
  a-permanent-break-is-a-design-point,
  adrs-record-the-target-not-the-transition, web-shell-lives-in-v2-2,
  show-colour-decisions-rendered and old-client-features-are-never-dropped.
- One line pointing at the skill: "A lead loads the `milestone-lead`
  skill; this file holds only what is keepclone's own."

One rule that stays contradicts the skill: M52 keeps a file under
`screenshots/`, and §7 says a lead puts no file outside the checkout
and the store. That is yours to decide.

## Changes

```yaml
roady/skills/milestone-lead.md:  new. The skill, 200 lines, version 1.0
CLAUDE.md:                       "Start here": roady/skills/ also holds
                                 reviewing an RFC and leading a milestone.
                                 Roadmap bullet: a session driving a
                                 milestone loads milestone-lead at its
                                 start; the agent it hands an RFC to
                                 loads rfc-review
roady/doc/reference/skills.md:   the intro, the list sample, the error
                                 sample, the install sample (8 linked),
                                 and "roadmap next never reports it"
roady/doc/toolbox.md:            skills list: names milestone-lead; "for
                                 every task skill but task-review"
```

## Tests

- cairn: `uv run --python 3.11 --with pyyaml -m unittest discover -s
  bin/tests`: 645 tests, OK, at 90d7bf4.
- roady, from `roady/`: the same command: 861 tests, OK, at 90d7bf4.
  Its `WhatThisInstallationShipsTest` parses every shipped skill, the
  new one included.
- `bin/cairn adr check`: no findings.
- The samples in `skills.md` were compared with the real output of
  `roady skills list` and `roady skills path task-prepair`.
- The count recipe was run on the cairn store since 2026-10-04 12:00:
  3 `accept` and 5 task `create` subjects.
- `bin/cairn context` on the changed paths fails with
  "doc/architecture/slices/schema.yml declares no registries", as the
  plan expected; nothing was read from it.

## Documentation

Updated: CLAUDE.md, `roady/doc/reference/skills.md`,
`roady/doc/toolbox.md`. Left alone, as the plan's Boundaries say:
`roady/README.md`, `WORKFLOW.md`, `.claude-plugin/`, the other skills,
and the store's `00-RULES.md` and `instructions.md`.

## Follow-up

- Shrink keepclone's memory file, using the list above. The
  maintainer's step.
- No roady command lists the RFCs that block a task by id: `rfc show`
  prints counts only. The skill's check before a launch narrows with
  `git grep` over the store's `rfcs/` and decides by each header's
  `blocks:` and `state:`.
- The count reads commit subjects that roady does not treat as a
  contract. If a lead's count goes wrong again, a counting command is
  a task of its own (the plan's veto row 6).
- No test pins the new skill's shape (length, no task id, no path), as
  `TheReviewSkillTest` does for `rfc-review`. The plan's Boundaries
  forbade a test here.
