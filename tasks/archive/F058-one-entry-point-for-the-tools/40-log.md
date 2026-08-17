# Log

## The plan's step 3 could not survive its own step 5

Step 3 said to rewrite the tests' imports to `cairn_lib.roadmap.X`
across the board. Step 5 splits `main` out of the group and into
`cairn_lib/cli.py`, so for `main` there is nothing at
`cairn_lib.roadmap.cli` to import. The two steps contradict each other.

Resolved the way the repository's testing rule points: the tests import
`main` from `cairn_lib.cli` and prefix `"roadmap"` to the argv they
pass, so they drive the real boundary end to end — top-level parser,
group registration, handler — rather than a group parser reached
directly. Ten call sites, eight of them behind a per-file helper. No
assertion changed, which is what the boundary forbids; only what is
handed to the entry point did.

Step 3 of the plan now records this.

## The straggler gate does not match what grep prints

The done gate's last check is

```sh
grep -rn "roadmap\.py\|roadmap_lib" . --exclude-dir=.git \
  | grep -v "^\./doc/design-notes/" \
  | grep -v "^\./doc/roadmap/tasks/"
```

`grep -r .` on this system prints paths without the `./` prefix, so
neither exclusion matches and the gate reports every historical mention
in `40-log.md` and `50-result.md` files as a straggler. It looks like a
failure and is not one. Ran it with `sed 's|^\./||'` inserted, which
makes both spellings match; clean.

## What was verified, and the two differences that are wanted

The identity criterion was checked by running thirteen invocations
through the pre-change tool and through `bin/cairn roadmap`, capturing
stdout, stderr and the exit code of each plus both CSVs, and diffing the
two trees. The pre-change tool came from `git archive main
doc/roadmap/bin` into a scratch directory, because by then the working
tree no longer had it.

Two files differ, both argparse `prog` text:

```text
usage: roadmap status [-h] …        →  usage: cairn roadmap status [-h] …
roadmap: error: …                   →  cairn roadmap: error: …
```

The error bodies are byte-identical — `unknown sort key 'priority';
known keys are …` is unchanged. This is the rename showing up where it
should. Everything else, including every warning on stderr and every
exit code, matches byte for byte.

## The convention was wrong, and `context` was the symptom

`bin/README.md` was written with the rule the plan gave it: *every
command sits under the noun that owns the data it reads*. Filing
`context` under `arch` to satisfy it felt forced, and saying so surfaced
that the rule fails against three commands in its own tree — `arch
check` reads every import in the codebase, `task archive` rewrites task
paths repository-wide, `roadmap friction` reads a range of tasks' result
files. None of them reads only its own noun.

The rule is now **the noun a command is about**, which those three pass
cleanly. `context` still does not, because its subject is a path and all
four groups are its inputs; it is recorded as the single exception, with
the test a second one would have to pass. `cairn arch context` reverts to
`cairn context`, which is what the design note wrote before this task
tried to regularise it.

Worth keeping: the 2026-08-17 sharpening moved three shorthand commands
under groups in one sweep. Two of them belonged there. The third was
carried along by the symmetry of the other two, and the reasoning was
written to fit afterwards.

## The sibling spellings were corrected here after all

First decision was to leave them and point `task-prepare.md` at
`bin/README.md` instead. The maintainer rejected that: a preparation step
about the command tree is noise for the great majority of tasks, which
add no command, and a task that does add one is reading `bin/` anyway.
`task-prepare.md` is unchanged.

So the spellings were corrected in place — `00-RULES.md`, `F059`, `F060`,
`D011` — and the plan's boundary against touching sibling tasks was
narrowed rather than broken: spelling only, nothing else in those files.

`F069` and `D012` needed no change once `cairn context` came back, which
is two of the six lines answering themselves. `T021`'s "a later `cairn
check`" is an open question about its own design, not a stale spelling,
and stays.

Found while sweeping: `00-RULES.md:67` also spelled `cairn accept`, and
`P002`'s `derives:` list labelled `F060` with it. Neither is a task, so
neither would have been caught by any per-task preparation.

## Where a note to a future task goes

Splitting the toolbox into `bin/README.md` and `bin/doc/roadmap.md` gave
`D011` a fork it was written before: its page is organised by question
and those two by structure, so three documents now describe the same
commands and one of them has to own a command's flags. That went into
`D011`'s description rather than staying in Follow-up here.

The rule the two cases draw: Follow-up is read by the maintainer at
review, so it is the right home for something actionable now — `F060`'s
directory slug still naming `cairn accept` is exactly that, and belongs
nowhere else. A question that must survive until another task is prepared
has no channel at all, because `task-prepare` reads that task's files,
its epic, its milestone, its dependencies and the ADRs — never a finished
task's result. So it goes in the description of the task that has to
answer it.

## Piping to `head` prints a BrokenPipeError, and always did

`bin/cairn roadmap status | head -3` leaves a `BrokenPipeError` on
stderr. Confirmed against the pre-change tool: identical behaviour, so
it is not this change. Recorded as a follow-up rather than fixed —
`bin/doc/roadmap.md` teaches piping `status` into `grep` and `head`, so
the tool should handle a closed stdout, but that is a behaviour change
and this task's boundary is that the moved modules do not get one.
