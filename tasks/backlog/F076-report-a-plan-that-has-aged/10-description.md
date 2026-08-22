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

It happens in both directions of the dependency edge:

```yaml
downstream:  the task's own plan quotes code a neighbour has since
             changed                                        (F026, F013)
upstream:    this task's preparation replaced a mechanism, and the tasks
             built on it went stale in that moment                (F010)
```

The information needed is already in the store: it is a git repository,
so the last-commit date of a task's `30-plan.md` and of a neighbour's
`50-result.md` are both available without adding a field.

Prior art in this repository: **F067** made an audit verdict stale when
a record it names changes, and describes the same mechanism — "any
change to one makes it stale. This is what *remember* means". This is
that idea applied to plans rather than to decisions, and whatever F067
built for comparing record dates is the first place to look.

# Goal

A `ready` task whose plan predates work it is coupled to is reported as
such, before somebody starts executing it.

# Acceptance Criteria

- A `ready` task whose `30-plan.md` is older than the newest result of a
  task it depends on is reported, naming both tasks and both dates.
- The reverse edge is covered: a task whose definition changed after a
  dependent task was prepared makes that dependent one report too.
- The report is a warning and never a block. A plan may be older than a
  neighbour's result and still be perfectly current, and the reader is
  the one who judges that.
- The check is silent when nothing has aged, so it can live in a command
  that is run often.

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

# Open Questions

- Which timestamp is authoritative — the store's git history for
  `30-plan.md`, or the `updated:` field in `00-meta.yml`? History cannot
  be forgotten to be written; the field can, and F010 is a case where
  nobody wrote anything at all.
- Does the reverse edge need `depends_on` to be complete? F010's two
  tasks did carry the link. A task nobody linked would not be caught,
  which may be acceptable or may be the more common case.
- Where is it reported — `roady task check`, `roady roadmap status`, or
  `roady roadmap next`? `next` is where an executor picks work up, which
  is the last moment it is still cheap.
