# Report a ready task whose plan the work around it has overtaken

# Abstract

A task can be `ready` and unexecutable at once, and nothing reports the
difference.

# Context

`ready` is defined as "can immediately be executed". A prepared task
then waits — for a slot, for a dependency, for a maintainer — while
other work lands on `main`. When it does, the plan may still name a
signature that has changed, a mechanism that has been replaced, or a
document that has been rewritten. Nothing anywhere compares the two
dates, so the plan reads as current until an executor is halfway
through it.

This used to read as two directions of the dependency edge. It is one.
`depends_on` is written in exactly one place — the dependent's
`00-meta.yml` — so walking each `ready` task's own `depends_on` finds
both cases, and they differ only in which of the neighbour's files
moved:

```yaml
a neighbour's work landed:      its 50-result.md is newer than my plan
                                                          (F026, F013)
a neighbour's definition moved: its 10-description.md or its 30-plan.md
                                is newer than my plan            (F010)
```

The information is already in the store: it is a git repository, so the
last-commit date of any of those files is available without adding a
field. That is the authority rather than `updated:` in `00-meta.yml` —
17 of the store's 25 tasks carry the field at all, and the eight that do
not include the four most recently accepted, so it is being dropped
rather than kept. F010 is a case where nobody wrote anything.

Prior art in this repository: **F067** made an audit verdict stale when
a record it names changes, and describes the same mechanism — "any
change to one makes it stale. This is what *remember* means". F067
answered it with a content hash, because a decision record is compared
against a verdict nothing else dates. Here both sides are files in a
git repository whose history already carries the answer, so the date is
read and nothing is stored.

# Goal

A `ready` task whose plan predates work it is coupled to is reported as
such, before somebody starts executing it.

# Acceptance Criteria

- A `ready` task whose `30-plan.md` was last committed before a task it
  `depends_on` had its `10-description.md`, `30-plan.md` or
  `50-result.md` committed is reported, naming both ids, both dates and
  which of the neighbour's files moved.
- It is reported in all three places a task is picked up: under
  `roadmap next`'s recommendation, as a marker on the id in
  `roadmap status`, and on `task path <ID>`'s **stderr** — whose
  one-line stdout stays exactly what it is, so
  `cat "$(roady task path F076)"/30-plan.md` is unaffected.
- The report is a warning and never a block: all three commands keep
  the exit codes they have today, and `task check` — which the
  pre-commit hook runs — gains no finding and no new exit.
- The check is silent when nothing has aged, so it can live in a
  command that is run often. A store that is not a git repository
  degrades: a warning through the channel `next` and `status` already
  use for the holder column, and silence on `task path`.
- Only the recorded edge is walked. A coupling nobody wrote into
  `depends_on` is not caught, and the reference page says so rather
  than the tool guessing at one.

# Evidence

Three friction reports, three distinct origins, two of them naming each
other:

```yaml
F026 (task-execute):  "F059 landed on main between preparation and
                       execution and changed the signature of one method
                       the plan quotes. Nothing in the task pointed at
                       that result; the user's message did."
F013 (task-prepare):  ready since 2026-08-12 carrying its own deferral,
                       "refresh this plan against B010's merged shapes
                       before executing" — B010 landed that same day and
                       the task sat for eight more. Names F026 as the
                       neighbouring case, from the other end.
F010 (task-update):   F008's preparation replaced a mechanism; F017's and
                       D008's Goals went stale in the same moment. Both
                       are depends_on: F008, so the link was recorded —
                       and the drift still sat for three days until an
                       unrelated session happened to notice.
```

F026 is the case that decides where the warning has to appear. An
executor is handed an id and runs `roady task path <ID>`; it never runs
`roadmap next`, so a warning living only there would not have been seen
on the day that report was written.
