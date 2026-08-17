# Log

## The guard had to learn the tier, not only the boundary

The plan changed `paths.py` in one place: the skip moves from the whole
task directory to `tasks/archive/`. That alone would have left the guard
passing everything it exists to catch. Its pattern is the task directory
followed by an id, and after the sweep 126 of 129 tasks are one segment
deeper — so `doc/roadmap/tasks/archive/<id>-<slug>/` in a living file
matched nothing while the flat form still did. The shape the rule now
mostly meets was the one shape it stopped seeing.

The pattern gained an optional tier segment, built from the tier names in
`tiers.py` so there is one definition of them. Naming a tier directory on
its own is still not a finding, for the same reason naming the task
directory is not: what makes a reference a reference is the id after it.

## A test that ran the sweep swept the repository

The tier half of the repository backstop was first written as
`run_command("task", "organize")` expecting `nothing to move`. Running
the suite moved 126 directories for real — the command has no
`--roadmap`, by design, so it acts on this roadmap wherever it is called
from.

The backstop is `misplaced()` instead: the same question, read-only, and
it fails with the count when a status was edited without the move. The
mover is exercised against a temporary `git init` tree, which is where
the `git log --follow` assertion lives too. Both facts are now in
`bin/README.md` and `bin/doc/task.md`, because the next command in this
group — `accept` — is a writer with the same hazard.

## Git counts renames per file, so the gate's 126 was 519

The done gate expected `git status --short | grep -c '^R'` to be 126, one
per moved directory. Git has no concept of a moved directory: 126
directories hold 519 files, and each is its own rename entry. The
property the criterion wanted — nothing reads as a delete — is better
asked the other way round, and the gate now also counts the non-rename
entries under `tasks/`: two, both files this task edited in place.

## The seventeen frozen references are only frozen after the move

Checklist step 10 expected `task check` to report 126 tasks out of place
and nothing else, before the sweep. It reports 27 path references as
well, because the archive that freezes seventeen of them does not exist
until step 11 moves the directories into it. Nothing was wrong with the
count of ten living references — the ordering of the two steps is what
hides the difference. Corrected in the plan.

## An eighth document said what schema.yml said

`doc/roadmap/task-meta.schema.json` carries the status description from
`schema.yml` sentence for sentence, including "the directory does not
encode status". The plan's inventory of contradicting documents was built
from prose files and missed it. It is the file editors validate against,
so leaving it would have been the one copy a maintainer actually reads.

## The design note stays as written

`doc/design-notes/2026-08-17-agent-workflow.md` says the archive command
"rewrites the paths it moved and then verifies that every
`doc/roadmap/tasks/…` path in the repo resolves" — a shape this task
rejected, and under a command name that became `organize`. It is not
corrected: `doc/design-notes/00-RULES.md` says a note is never edited to
stay current, and the two legitimate edits are a factual error and an
addition to `Outcome`. What was thought that day is the record. The
rejection and its reason are in this task's plan, which is where someone
comparing the two will land.
