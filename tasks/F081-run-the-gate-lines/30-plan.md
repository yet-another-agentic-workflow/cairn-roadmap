# Plan: F081 — let the executor show a task is done, and a reviewer judge it

## Open to veto

Defaults taken without the maintainer. Each one is cheap to change.

| # | Chosen | Alternative | Why |
| --- | --- | --- | --- |
| 1 | Keep the plan heading `Definition of done`. Its content becomes (a) the product checks the paths imply and (b) the preparer's assumptions about the current tree | Rename it, e.g. `Checks and assumptions` | No change to three `schema.yml` copies; plans already written keep their heading; the brief uses this heading |
| 2 | The executor's evidence goes in a new `50-result.md` section `## Acceptance Criteria`, one entry per criterion | A section `## Evidence`; or inside `## Tests` | `Evidence` is already the name of the `10-description.md` section that says why the problem is real: one name, two concepts. `Tests` holds the product checks |
| 3 | Add that section to the store's `schema.yml`, `50-result.md: recommended_sections` | Leave `schema.yml` alone | Keeps the store's docs true. The block is identical in both stores, so the lead mirrors one hunk |
| 4 | No product-suite baseline before the first edit. A product check that fails at the end is run on the base tree to tell whether the failure predates the branch | Keep a full baseline run at the start | The design note: which checks run is decided at the end, from what the diff touched. A start baseline costs a full suite run on every task |
| 5 | The reviewer writes no file. It reports its verdict to whoever started it (the lead, or the maintainer) | A `60-review.md` in the task directory; or a line in `40-log.md` | No schema change; the reviewer stays read-only; what the lead records about a review is the lead skill's (F085) |
| 6 | The reviewer runs no `roady` command that writes, and changes no status | It runs `roady task start` when it sends a task back | The executor's restart already takes `review`; a read-only reviewer cannot leave the board half-written |
| 7 | Shipped skill text names no task id. RFCs and the lead's skill appear as one plain line: the lead decides what a signal becomes | Name F083 and F085 in the skill | roady ships to other projects, where `F083` is another task |
| 8 | `roadmap next` keeps reporting `human-review` for a task in `review`. Two docs gain one clause naming `task-review` as the judgement before the accept | Change `SUGGESTED_ACTIONS` in `model.py` to `task-review`, with its test | This task changes text, not code. Accepting stays the maintainer's step, which the current value says |
| 9 | Versions: `task-prepare` 3.0, `task-execute` 3.0, `task-review` 1.0, `instructions.md` 3.0 | Minor bumps | The contract between the three changed |
| 10 | `task-execute` reads predicted gate lines in a plan written before this change as the preparer's assumptions | Send such tasks back to preparation | keepclone's working set holds two tasks with such plans (B111, B156); re-preparing costs a round each |
| 11 | The five shapes of the old gate are listed in `task-prepare` (the criterion) and again in `task-review`, as what makes evidence unable to fail. `task-execute` gets one line: each piece of evidence must be able to fail | The list in `task-prepare` only | A reviewer is not told to read another skill; five lines twice is cheaper than a reviewer who does not know them |
| 12 | Left as they are: the design notes, the ledger example in `doc/friction/00-RULES.md`, the item example in `skills/workflow-retro.md`, the fixture `schema.yml` under `roady/bin/tests/project/` | Rewrite them | Dated records; examples of a past verdict's shape, still correct as examples; a test fixture that already differs from the store |

Not decided here, and reported to the lead: whether `roadmap next`
should name `task-review` for a task in `review` (row 8). It is a code
change and a change to a JSON value other tools read.

## Analysis

Three skills and the store's rules carry the old contract. Today:

```yaml
task-prepare:  §3 asks for a "Definition of done" as runnable commands,
               shows three lines with expected output ("# no issues",
               "# all green", "# returns nothing"), and asks each line
               to be "narrow enough that only this task's change can
               move it"
task-execute:  §1 runs the plan's gate lines before the first edit as a
               baseline and escalates a line that contradicts itself;
               §3 judges each line against that baseline; §5's result
               has no place for evidence per criterion; §6 says "the
               maintainer then reviews and accepts"
task-review:   does not exist. Leads brief reviewers from a memory file
               in keepclone (how-a-lead-works.md, "Review, accept and
               worktrees")
store:         instructions.md calls the done gate one of the plan's
               "load-bearing halves" (line 253) and its Review Rules
               name no reviewer other than the human
```

What the four session reports show about review, as far as it is
general: fresh reviews found defects in 10 of 13, 9 of 13, 14 of 14
and 9 of 9 tasks. The serious defects came from the reviewers' own
probes and from runs against a real oracle (the real tool, the real
environment), not from gate lines. The largest defect classes were
tests that cannot fail (surviving mutations: about 12, 22 and 40 in
three reports) and false documentation. The "hold for the owner" exit
was said a few times and the lead converted each one into its own
decision.

Facts this plan rests on are listed as assumptions under Definition
of done.

## Inventory

Every passage that changes, found by searching for `gate`, `done gate`,
`Definition of done`, `baseline`, `mechanical`, `review`, `50-result`,
`human-review` and the skill names in the cairn checkout, the cairn
store, both memory directories and keepclone's checkout.

35 passages in 11 files (one of them new), plus 3 store files the lead
mirrors.

### cairn checkout

| File | Lines | What changes |
| --- | --- | --- |
| `roady/skills/task-prepare.md` | 12 | Version 3.0 |
| | 84-86 | §2: criteria say what is different afterwards, never how it is proven |
| | 97-105 | §3 template: `Definition of done` = product checks and assumptions |
| | 122-133 | The gate paragraph and its example with expected output. Replace: product checks from the project's `doc/toolbox.md`, no expected output; assumptions written as assumptions ("I expect `NoteService` only in these three files") |
| | 135-141 | "Write each mechanical line narrow enough…". Replace: the five shapes the old gate produced; a line that states a rule for good belongs in an ADR and an arch check or a guard, never in a task |
| | 151-159 | §4 read-back: drop "a recipe its own gate rejects"; read the Boundaries and the assumptions against the Strategy |
| `roady/skills/task-execute.md` | 3-7 | Description: no "run its done gate" |
| | 12 | Version 3.0 |
| | 54 | `30-plan.md` — "its boundaries and its done gate" |
| | 129-137 | Gate baseline. Replace: check the plan's assumptions against your own tree before the first edit; a broken one is a log line, not an escalation, and the work goes on. A plan written before this contract: its gate lines are assumptions |
| | 144-157 | Keep "a plan that is wrong / ambivalent"; drop "a recipe against the gate that judges it"; say a broken assumption is not ambivalence |
| | 175-201 | §3 Validate. Replace: after the change, give evidence per acceptance criterion (any commands, tests or readings, with what each showed; one may serve several criteria); each must be able to fail; choose the product checks from what the diff touched, starting from the plan's list; a failing check is run on the base. Keep "long checks in the background" and "report failures with their output" |
| | 247-254 | §5 result sections: add `Acceptance Criteria`; `Tests` = the product checks |
| | 281-290 | §6: a reviewer who did not write the change judges it (`task-review`), then the maintainer accepts |
| `roady/skills/task-review.md` | new | The skill; see Implementation Strategy |
| `roady/doc/reference/skills.md` | 3-5 | "create, prepare, execute, split, update" — add review |
| | 43-49 | `skills list` sample output — add `task-review` |
| | 51-53 | "These are the names `roadmap next` reports" — `task-review` is not one |
| | 76-77 | the unknown-name error's list |
| | 90-96 | `skills install` sample output and "5 linked" |
| `roady/doc/reference/roadmap.md` | 199-203 | `human-review`: add that `task-review` is the judgement before the accept |
| `roady/doc/toolbox.md` | 400-402 | the same clause |
| `roady/WORKFLOW.md` | after 23 | a row for `/cairn:task-review <ID>` |
| `CLAUDE.md` | 174-179 | the list of roady's skills — add `task-review` |

### cairn store (`roady roadmap store`)

| File | Lines | What changes |
| --- | --- | --- |
| `instructions.md` | 3 | Version 3.0 |
| | 116 | `ready`, typical work: "sharpen its boundaries and its done gate" |
| | 146-150 | `review`, typical work: judge the evidence against the criteria (`task-review`) |
| | 243-255 | `30-plan.md`: the definition of done bullet; "Boundaries and the done gate are the plan's load-bearing halves" |
| | 315-323 | `50-result.md` sections: add `Acceptance Criteria` |
| | 361-372 | Execution Rules: check the assumptions before implementing; give evidence per criterion after |
| | 515-535 | Review Rules: a reviewer who did not write the change; evidence against criteria; own checks; three exits |
| | 541-549 | Human Responsibilities: "reviewing completed work" — the maintainer accepts and answers what a review or a lead brings to them |
| | 555-562 | Agent Responsibilities: reviewing another agent's work |
| `00-RULES.md` | 6-13 | index: `reviewing_a_task: the task-review skill` |
| `schema.yml` | 554-565 | `50-result.md: recommended_sections` — add `Acceptance Criteria` |

### Mirrored by the lead, never by the executor

`instructions.md`, `00-RULES.md` and the `schema.yml` hunk, into
keepclone's store (`{keepclone}/roadmap`). The two rule
files there are byte-identical copies of cairn's today; `schema.yml`
differs elsewhere but not in the `50-result.md` block.

### Found, and outside this task

| Where | What | Owner |
| --- | --- | --- |
| keepclone memory `how-a-lead-works.md` 27-28, 82-88 | "read … boundaries and done gate"; "each gate grep can fail" | the lead skill, F085 |
| keepclone checkout: `doc/toolbox.md` 489, 724, 903; `mobile/CLAUDE.md` 76; `mobile/doc/slices/README.md` 34; `mobile/doc/slices/core/core.md` 84; `mobile/doc/architecture/editor.md` 191; `core/doc/architecture/bindings.md` 24, 275 | "gate line" / "done gate" used for product checks, which stay valid | the lead, as minor keepclone doc edits |
| `roady/bin/roady_lib/roadmap/model.py` 50-57, `roady/bin/tests/test_ranking.py` 275 | `review` → `human-review` | veto row 8 |

## Implementation Strategy

Change text only. Rewrite the passages in the inventory in place; do
not add new sections to `task-prepare` or `task-execute` beyond what
the inventory names. The aim is that both skills end no longer than
they are now (180 and 304 lines).

Rejected on the way: a `roady task gate` command (dropped by the design
note); a guard over plan text (nothing to guard once the plan carries
no expected output); a "how to write a good gate line" section (the
design note rejected a third prose rule).

### What `task-review` must carry

Short: every line costs a reviewer's context. Aim for 80 to 110 lines.
Same shape as its siblings: frontmatter (`name: task-review`, a
`description` that ends "Use when asked to review … a task by its id"),
a version, Input, Scope, What to read, numbered steps.

```yaml
input:     a task id; status review
scope:
  may:      read anything; run any check; write probes in scratch and
            delete them
  must_not: edit the change or the task's files; run a roady command
            that writes; open an RFC; decide a product question
fresh:     the reviewer did not write the change and does not take the
           executor's reasoning from chat. It reads 10-description.md
           (the criteria), 30-plan.md (boundaries, assumptions),
           40-log.md, 50-result.md, and the change: the diff against
           the point the branch left main (not main's tip, which moves),
           untracked files included
judge:     per criterion, does the evidence show it? Could each piece of
           evidence have failed — run it on the base, or say what it
           would show without the change. The five shapes of the old
           gate, as what makes evidence unable to fail
own_checks:
  - run, not reason about, the mutation behind each load-bearing test:
    break what it guards, see it fail, restore
  - probes outside the plan, against a real oracle (the real tool or
    environment) where one exists
  - the documentation the change touched, and the documentation it
    made false
  - cairn context <path> for the rules on the paths changed, where
    cairn is installed
exits:
  accept:       every criterion shown, nothing found that a criterion
                or a written rule forbids
  back:         to the executor, for more evidence or an explanation;
                each finding with the command and output that showed it
  signal:       to the lead (or the maintainer where no lead runs):
                users affected, hard to undo, wide scope, a written rule
                broken, the direction of the product. The ambiguity in
                two sentences; the rest of the review goes on. The lead
                decides what a signal becomes
report:    one short block per criterion and per finding, then the exit
re_check:  a second round reads the executor's answer to each finding
           and re-runs what showed it
```

Carry nothing project-specific from the memory file: no cargo targets,
devices, worktree commands, accept mechanics or briefs. Those are the
lead's (F085).

## Files to Modify

The inventory above is the list. In short: `roady/skills/task-prepare.md`,
`roady/skills/task-execute.md`, `roady/skills/task-review.md` (new),
`roady/doc/reference/skills.md`, `roady/doc/reference/roadmap.md`,
`roady/doc/toolbox.md`, `roady/WORKFLOW.md`, `CLAUDE.md`; in the store,
`instructions.md`, `00-RULES.md`, `schema.yml`.

## Task Checklist

1. Check the assumptions below against your tree; log any that broke.
2. Write `roady/skills/task-review.md`.
3. Rewrite the `task-execute` passages, so the result section name and
   the evidence rule exist before the store rules cite them.
4. Rewrite the `task-prepare` passages.
5. Update the roady docs, `WORKFLOW.md` and `CLAUDE.md`.
6. Update the store's `instructions.md`, `00-RULES.md` and `schema.yml`.
7. Search the shipped text again for the old contract (claim: no
   instruction left asks a preparer for a check with expected output,
   or an executor to run one as the proof).
8. Run the product checks; write `50-result.md` with the evidence per
   criterion.
9. In `50-result.md` under Follow-up: the exact hunks the lead mirrors
   into keepclone's store, and the keepclone texts in "Found, and
   outside this task".
10. Propose two commit messages: one in the cairn checkout carrying
    `Closes F081`, one in the store naming F081 in the body without a
    keyword.

## Boundaries

- **No code.** Nothing under `bin/` or `roady/bin/` changes, including
  `SUGGESTED_ACTIONS` in `roady/bin/roady_lib/roadmap/model.py` and
  `roady/bin/tests/test_ranking.py`.
- **keepclone is not touched**: not its store, not its checkout, not
  its memory files. The lead mirrors the store edits.
- **In the store**, only `instructions.md`, `00-RULES.md`, the
  `50-result.md` block of `schema.yml`, and this task's own directory.
  No other task.
- **The design note is not re-decided.** The three scopes, the
  evidence contract and the three exits are built as written. No RFC
  record, no reviewer perspectives, no lead skill: those are F083,
  F084 and F085.
- **Left alone**: `doc/design-notes/**`, `doc/friction/00-RULES.md`,
  `skills/workflow-retro.md`, `roady/bin/tests/project/**`, and the
  other roady and cairn skills.
- **The heading `Definition of done` stays**, and the five sections of
  `10-description.md` stay as they are.
- **`task-review` stays short** and carries nothing project-specific.

## Definition of done

### Product checks

From the checkout root, as `CLAUDE.md` gives them:

```bash
uv run --python 3.11 --with pyyaml -m unittest discover -s bin/tests
cd roady && uv run --python 3.11 --with pyyaml -m unittest discover -s bin/tests
bin/cairn adr check
```

Add any other check the diff turns out to call for.

### Assumptions about the current tree

The preparer's expectations, for the executor to check at its start. A
broken one is a log line.

- `main` is at `f0659cf` or later, and the checkout is clean.
- On that tree both suites pass (at preparation: 645 cairn tests, 692
  roady tests) and `bin/cairn adr check` reports no findings.
- Outside `doc/design-notes/`, the friction ledger example, the retro
  example and the test fixture, the phrases "done gate", "gate line",
  "mechanical line" and "Definition of done" occur only at the places
  in the inventory, plus the `Definition of done` heading in the
  store's `schema.yml` (line 542), which stays. "Review gate" (the
  maintainer reading a plan, in `WORKFLOW.md`, `task-create` and
  `doc/reference/task.md`) is a different thing and stays.
- No test pins the text of a skill or the number of skills.
  `test_skills.WhatThisInstallationShipsTest` parses every shipped
  skill, so it covers the new file's frontmatter.
- roady's code reads only `required_sections` of `10-description.md`
  from `schema.yml`; the `recommended_sections` of `30-plan.md` and
  `50-result.md` are read by nothing.
- The store's `instructions.md` and `00-RULES.md` are byte-identical
  to keepclone's; the `50-result.md` block of `schema.yml` is too.
- cairn's store has no task in its working set; keepclone's holds B111
  and B156, with plans written under the old contract.
- No other open task names the files in the inventory
  (`roady task touching`).

### Claims per acceptance criterion

| Criterion | The claim to show |
| --- | --- |
| 1. `task-prepare` and the plan template | The shipped text asks a preparer for assumptions and for the product checks the paths imply, and nowhere for a check with its expected output |
| 2. `task-execute` | The skill tells the executor to check the assumptions before the first edit, to log a broken one and go on, and to end with evidence per criterion in `50-result.md`; the result's sections agree in the skill, `instructions.md` and `schema.yml` |
| 3. `task-review` ships | `roady skills list` names it; it carries fresh context, the evidence judged against the criteria, its own checks, and the three exits; it opens no RFC and names no task id |
| 4. The store's rule files | cairn's `instructions.md` and `00-RULES.md` say what the skills say; the result gives the lead the hunks to mirror, after which the two stores' copies are identical again |
| 5. The five shapes | `task-prepare` names all five as what the old gate produced |

## Risks

- **The skills grow.** Replacing a rule with its explanation adds
  lines. What would show it: `task-prepare` or `task-execute` longer
  than 180 or 304 lines.
- **The old shapes come back as evidence.** An executor's grep can
  find the comment explaining the absence just as a preparer's did.
  The reviewer's "could this have failed" step is the safeguard; what
  would show it missing is a `task-review` without that step.
- **The mirror is forgotten.** keepclone's agents would read the old
  contract. What would show it: `cmp` of the two stores' rule files
  after the lead's mirror commit.
- **A list of roady's skills is missed.** What would show it: a page
  that lists the five old names and not `task-review`.
- **Words collide.** "Evidence" already names a description section,
  "review" a status and a command. What would show it: the new text
  using "evidence section" or "review" where it means the other one.
