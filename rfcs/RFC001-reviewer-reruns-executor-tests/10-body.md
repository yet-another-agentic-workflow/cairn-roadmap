# Should a reviewer run the tests again that the executor already ran?

# Background

Every task is done by two agents. The executor writes the change and
runs the tests. Then a fresh reviewer, which follows the `task-review`
skill (the written steps a reviewer agent works by), checks the work.
The skill says: "Run them in your own checkout; do not reason about
what they would show." In practice, reviewers run the executor's test
commands again. The skill has no line that asks for this in these
words, and no line that says the opposite.

The numbers below come from the baseline of 853 agent runs, 2026-09-04
to 2026-10-04, mostly in keepclone (the other project that uses these
tools; its tests are Rust and Flutter suites). The file is
`tasks/backlog/F086-agent-run-cost/probe/analysis-2026-10-05.md` in
this store, sections 1, 4 and 8, with the tables in
`F086-analysis-2026-10-05.txt` beside it. "exact" means counted from
the records; "estimate" means worked out.

| What                                                        | Value                    |
| ----------------------------------------------------------- | ------------------------ |
| Reviewer test time, all reviewers                           | 13.8 h (exact)           |
| of which on a command the same task's executor also ran     | 7.4 h (exact)            |
| that share                                                  | 54% (worked out)         |
| Reviewer test time in keepclone / in cairn                  | 13.5 h / 0.3 h (exact)   |
| Tests as a share of reviewer active time                    | 29% (exact)              |
| 7.4 h as a share of all reviewer active time (46 h)         | 16% (exact)              |
| Test minutes per review that ran tests: median / p90        | 3.8 / 11.3 (exact)       |
| Tasks with an executor run / with exactly one reviewer run  | 157 / 123 (exact)        |
| Time from a task's start to its accept: median / p90        | 0.8 h / 3.3 h (exact)    |

The section 8 of the analysis names the risk of saving these 7.4 hours:
"a wrong or old result from the executor is trusted".

The 7.4 hours count every reviewer run of a command the executor also
ran. A reviewer may run the same command after a mutation: it breaks
the code a test guards, runs the test and sees it fail. Such runs are
inside the 7.4 hours, and options B, C and D keep them. In keepclone,
754 of 1,587 reviewer test calls repeat a command the same reviewer had
already run (6.5 h, exact); some of these are mutation runs. So 7.4
hours is an upper bound for what B, C or D saves, not the saving
itself.

What first reviews found, from four session reports written by the
leads (the agent that runs a set of tasks), in
`doc/design-notes/2026-10-04-agency-and-evidence/` in the cairn
repository:

| Session                     | First reviews that found work to fix |
| --------------------------- | ------------------------------------ |
| keepclone lead 6            | 10 of 13                             |
| keepclone lead 7            | 9 of 13                              |
| keepclone lead 8            | 14 of 14                             |
| cairn and roady, lead v0    | 9 of 9                               |

The lead 8 report reads: "Every review found something; the serious
defects came from probes outside the plan, not gate lines." A probe
outside the plan is a check the reviewer chose itself. A gate line is a
check the task's plan wrote down in advance. The same report also
corrects itself: four of its 14 tasks had no defect, only small fixes
to documentation. The lead 7 report names one flaky test (a test that
sometimes passes and sometimes fails) that "passed the executor's gate
by luck". It does not say how the reviewer found it. The lead 7 report
also counts 8 branches the lead changed after the last review, with no
new review.

**Not measured: how many defects a reviewer found by running the
executor's tests again, rather than by its own probes and mutations.**
This is the fact the answer depends on. No report and no table counts
it. If the number is near zero, B saves time and loses nothing. If it
is not, B lets those defects through; C catches them before the
landing, and D after it.

# Discussion

## The options in detail

**A. Keep it.** The reviewer runs the executor's test commands again
in its own clean copy of the branch. It sees every test pass itself, so
a wrong or old report from the executor is caught. The cost is up to
7.4 hours in 30 days (exact, an upper bound), and every task waits for
it. The run is on the commit the reviewer saw. A lead may still change
the branch after the last review, so the commit that lands is not
always the one tested.

**B. No repeat.** The reviewer does not repeat a test command the
executor ran on the same commit, if the executor's report carries the
output. It runs the suite again only when the branch changed after the
executor's run, or when the output is missing. It keeps its own probes
and its mutations; the lead 8 report says the serious defects came from
such probes. The saving is up to 7.4 hours in 30 days, less the runs
the reviewer still makes; the true saving is not measured. What can
reach the main branch: a test that passed by luck, a report copied from
an older run, or a result that depended on files only the executor's
copy had. The rule has a condition (same commit, output present) that
a reviewer must check, and can misread.

**C. As B, and the lead runs the full suites at the accept.** One full
run on the exact commit that lands, in a clean copy, by someone other
than the executor. It also covers changes the lead made after the last
review. In cairn it costs nothing new: the commit hook already runs
both suites on every commit (median 18 s per commit, exact). In
keepclone the run may take several minutes; its length is not
measured, so the net saving there is not known. For a task with one
review round (123 of 157 tasks), C may save little. A failure found at
the accept sends the task back after its review has ended. Two tasks
that each pass alone, but break each other once both landed, are not
caught.

**D. As B, and a job outside any agent tests the main branch.** The job
runs the full test suites on the main branch, after each landing or on
a schedule such as nightly. A failed run becomes a finding on the board
(a task). There are two ways to run it:

- A CI service (a server that runs the tests on every push). It needs
  the repository pushed; today nothing is pushed, by the maintainer's
  rule.
- A local job on the maintainer's machine: a scheduled job, or a hook
  that runs after an accept. It needs no push.

Gains: the test load leaves the agents' time and context completely.
The main branch is tested as it really is, including two landings that
break each other. A failure is traced through git to the landing that
caused it. Costs: a failure is found after the landing, not before it.
The job has to be built and kept running. A CI service needs pushing.
A local job uses the machine while agents also run on it. Until the job
runs, D works exactly like B.

## What each option still catches

What a run of the executor's tests by someone else can catch, and which
option still catches it:

| What goes wrong                                        | A   | B   | C   | D   |
| ------------------------------------------------------ | --- | --- | --- | --- |
| the executor did not run a test, or misread its output | yes | partly: the output must be in the report | yes, before landing | yes, after landing |
| the branch changed after the executor's run            | yes | yes: the reviewer runs it again | yes | yes |
| a test passes only with files the executor's copy had  | yes | no  | yes, before landing | yes, after landing |
| a flaky test passed by luck                            | sometimes | no | sometimes | sometimes, on every run of the job |
| the lead changed the branch after the last review      | no  | no  | yes | yes, after landing |
| two landings that break each other                     | no  | no  | no  | yes |
| a test cannot fail (it passes on the old code too)     | by a mutation | by a mutation | by a mutation | by a mutation |

A test that cannot fail is found by a mutation, not by a run of the
test as it is. All four options keep the mutations.

## 2026-10-05: the maintainer's view

The maintainer read the first version and brought option D and this
view, in their own words:

> flaky tests are a code smell anyway and I would rather optimize for
> not having flaky tests instead of rerunning a otherwise deterministic
> tool to check if it is really deterministic

> unless there is actually a merge happening that holds a risk of
> interfering landings, and even that I would tend to accept in most
> cases to not be fixed and only caught by whoever runs the suite again
> (e.g. a CI/CD) because the root cause can be tracked back via git

This is input, not the maintainer's verdict. What it means for the
options:

- It speaks against A: a second run of a deterministic test suite
  mostly checks that it is deterministic.
- It accepts the cost that B and D share: a failure found after the
  landing.
- It does not settle whether D runs in a CI service or as a local job.

## Recommendation

The recommendation is now D. The one criterion that decides it: **the
full test suites run on the main branch as it really is, and no agent's
time pays for it.** A and C pay for a run inside every task. C tests
each commit before it lands, but not two landings together. B never
runs the full suites after the executor, unless a commit hook does. D
is B plus that job, so B on its own is not a separate recommendation.

One order matters: until the job runs, D is only B. Changing the
reviewer's rule before the job has its first run removes the second run
with nothing in its place.

Which way to run the job is open. A local job keeps the rule that
nothing is pushed. A CI service needs that rule changed, and that is a
decision of its own.

What the recommendation still does not know:

- How many defects a re-run of the executor's tests finds (above). If
  it finds none, the job matters only for landings that break each
  other.
- How often a landing breaks the main branch, and how often two
  landings break each other. This decides how much a failure found
  after the landing costs in practice.
- How long one full run of keepclone's suites takes. This decides
  whether the job runs after each landing or nightly, and how much it
  slows the machine while agents run.
- How many tests are flaky today. The maintainer's view is to fix them
  rather than run them again; nobody has counted them.

## Undoing it and checking it later

The change is easy to undo: it is a few lines in the `task-review`
skill, and for C one line in the `milestone-lead` skill. D also needs
the job itself. The next baseline, run with the same scripts, shows
whether the reviewer test time went down. To find the missing fact, a
reviewer's report could say, for each finding, whether a re-run of the
executor's command, a mutation, or its own probe showed it. That is not
part of any option here; it is a way to check the answer later.

## Tasks and signals

Tasks: none on the board waits for this answer, so `blocks` is empty.
`T027` (cheap time savings in agent runs) left this question out on
purpose, because it trades time against quality. `F086` (agent run
cost) holds the baseline.

Signals: the vocabulary has no word for "trades time against quality".
`users-affected` is used for it: whoever uses these tools on a project
notices both the time a task takes and the quality of its review.
`rule-broken`: B, C and D change what the written `task-review` skill
asks a reviewer to run, and D run by a CI service would need the
maintainer's rule that nothing is pushed changed.

# Reviews

No agent review. cairn has no perspective files yet (the short files
under `doc/perspectives/` that tell a reviewing agent what a point of
view must ask), so no agent can review this RFC from a perspective. The
maintainer is the only reviewer, and is required.
