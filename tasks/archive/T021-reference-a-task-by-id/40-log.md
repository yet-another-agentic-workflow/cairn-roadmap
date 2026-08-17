# Log

## The roadmap baseline cannot be diffed while the task is in-progress

Checklist step 1 captures `roadmap status`, `next` and `next --json`
before the work, and step 11 diffs them after. All three differ — and
none of it comes from the code. Setting this task's own status to
`in-progress` is what `status` prints in its third column, and the word
is one character longer than `ready`, so every one of the 129 lines
shifts by one. `next` recommends this task and quotes its status in the
reason.

Diffed against a copy of `doc/roadmap/` with T021's status put back to
`ready`, run through `--roadmap`: all six streams byte-identical,
stdout, stderr and exit codes. That is the comparison the boundary
actually asks for, and the next task with a baseline gate wants to make
it the same way.

## A page about the guard cannot show the guard's own output

`bin/doc/task.md` documents `task path`, whose answer *is* a path into
the task directory. Printing a real one there trips the check — the
plan foresaw this for documents showing the *wrong* shape, and it turns
out to apply to showing the right one too. The page prints
`doc/roadmap/tasks/<id>-<slug>` and says why in the line below, which
keeps the exemption list at one entry.

## The scan reads the index, which is what makes the hook work

`git ls-files` lists what is staged, not what is committed, so a file
added in the same commit is scanned by that commit's hook. The
corollary is that an agent's new file is invisible to `task check`
until someone stages it — including, during this task, `test_task.py`
and its fixture strings. Verified by re-running the scan over
`git ls-files --cached --others --exclude-standard`: 1043 files, no
findings.

That is why the fixtures assemble the forbidden string from
`TASKS_PREFIX` instead of writing it out: the file would otherwise fail
its own suite the moment it was staged, and not one moment earlier.

## Two things the plan's shape did not cover

`report_findings` was split out of the `check` handler, so that the
finding line and exit code 2 are tested without a fake for `git
ls-files`. The handler is what reads the repository; the reporting is a
function from findings to output.

`_say_what_to_do_instead` flushes stdout first. Both streams are
block-buffered when a caller sends them to one file, and the advice
otherwise prints above the findings it is about.
