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
inside the 7.4 hours, and options B and C keep them. In keepclone, 754
of 1,587 reviewer test calls repeat a command the same reviewer had
already run (6.5 h, exact); some of these are mutation runs. So 7.4
hours is an upper bound for what B or C saves, not the saving itself.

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
is not, B lets those defects through, and only C still catches them.

# Discussion

What a run of the executor's tests by someone else can catch, and which
option still catches it:

| What goes wrong                                          | A   | B   | C   |
| -------------------------------------------------------- | --- | --- | --- |
| the executor did not run a test, or misread its output   | yes | partly: the output must be in the report | yes, at the accept |
| the branch changed after the executor's run              | yes | yes: the reviewer runs it again | yes |
| a test passes only with files the executor's copy had    | yes | no  | yes, at the accept |
| a flaky test passed by luck                              | sometimes | no | sometimes |
| the lead changed the branch after the last review        | no  | no  | yes |
| a test cannot fail (it passes on the old code too)       | by a mutation | by a mutation | by a mutation |

A test that cannot fail is found by a mutation, not by a run of the
test as it is. All three options keep the mutations.

The recommendation is C. The one criterion that decides it: **the
commit that lands has had one full test run in a clean copy, by someone
other than the executor, at the lowest time cost.** A runs the tests
often, but not always on the commit that lands. B runs them less, and
in a project with no hook that runs the tests, the commit that lands
may have no run by anyone but the executor. C keeps one such run per
task.

What the recommendation does not know:

- How many defects the re-run finds (above). If it finds none, B is
  enough.
- How long one full run of keepclone's suites takes at the accept. If
  it takes as long as a reviewer's re-runs, C saves little time there
  for a task with one review round, which is 123 of 157 tasks.
- In cairn, B and C are the same in practice: the commit hook already
  runs both suites on every commit, with a median of 18 s per commit
  (exact). The difference is only in projects whose hook does not run
  the tests.

The change is easy to undo: it is a few lines in the `task-review`
skill (and, for C, one line in the `milestone-lead` skill). The next
baseline, run with the same scripts, shows whether the reviewer test
time went down. To find the missing fact, a reviewer's report could
say, for each finding, whether a re-run of the executor's command, a
mutation, or its own probe showed it. That is not part of any option
here; it is a way to check the answer later.

Tasks: none on the board waits for this answer, so `blocks` is empty.
`T027` (cheap time savings in agent runs) left this question out on
purpose, because it trades time against quality. `F086` (agent run
cost) holds the baseline.

Signals: the vocabulary has no word for "trades time against quality".
`users-affected` is used for it: whoever uses these tools on a project
notices both the time a task takes and the quality of its review.
`rule-broken`: B and C change what the written `task-review` skill
asks a reviewer to run.

# Reviews

No agent review. cairn has no perspective files yet (the short files
under `doc/perspectives/` that tell a reviewing agent what a point of
view must ask), so no agent can review this RFC from a perspective. The
maintainer is the only reviewer, and is required.
