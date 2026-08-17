# Result

## Commit

```text
doc(meta): give every command one page, and a question each

The tools outgrew the point where anyone could name them all, and
agents were reaching for --help to work out what a command answers.
doc/toolbox.md is the page above them: organised by the question
being asked rather than by the command tree, one row per command
with what it is for, who reaches for it, and the invocation you
would actually type. It covers the toolchains, the suites and the
two by-hand stack checks as well, because "what can I run here?"
is not a question about one tool.

The three bin/doc pages stay the reference and keep every flag;
the toolbox links to them and enumerates none. A command without a
row is treated as unshipped, and bin/tests/test_toolbox.py holds
both directions of that against the real parser tree — which is
why cli.py now exposes build_parser().

Five gaps in the roadmap skills close with it: each names the exact
command for its steps, and points at the toolbox for the rest.

Closes D011
```

## Summary

`doc/toolbox.md` is new and is the point of the task: every command this
repository is run with, grouped under the question it answers, with its
audience, what it saves you, one or two parametrised invocations, and a
link to the page that documents it in full.

The boundary between it and `bin/doc/` was the thing to get right, and it
is stated on the page and enforced from two sides: `bin/doc/*.md` lost
nothing and gained one line each, and the toolbox enumerates no flags —
parameters appear only inside examples. A reviewer wanting to check that
should read `doc/toolbox.md` top to bottom against `git diff bin/doc/`,
which is three added lines.

The second half is that the page cannot rot quietly.
`bin/tests/test_toolbox.py` walks the real argparse tree and requires a
row for every command that ships, then scans the page's own invocations
back against that tree. It reads only, and it runs nothing.

## Changes

| File | What it now does |
| ---- | ---------------- |
| `doc/toolbox.md` | new. Seven question sections over 20 rows: the ten `bin/cairn` commands, `task check --install-hook`, the five toolchain commands, cairn's own suite, `docker compose up --build -d`, and the two by-hand stack checks. The preamble carries the boundary rule, the unshipped rule, and what the check does *not* cover |
| `bin/cairn_lib/cli.py` | `build_parser()` builds the tree; `_parse_arguments` calls it and parses. `GROUPS`, the `CairnError`/`OSError` path, the exit codes and `main` are untouched |
| `bin/tests/test_toolbox.py` | new. Forward: every canonical `(group, command)` has an invocation on the page. Backward: every `bin/cairn <group> <command>` on the page resolves, aliases included. Plus the three reference links, and two guards against a walk or a regex that silently matched nothing |
| `bin/doc/roadmap.md`, `bin/doc/task.md`, `bin/doc/guard.md` | one line each at the end of the opening paragraph, naming the toolbox as the overview above the reference. Nothing removed |
| `bin/README.md` | says the three `bin/doc` pages are the reference and the toolbox is the overview; and that the planned tree stays here, because mirroring it into the toolbox would destroy "no row means unshipped" |
| `README.md` | "Start here" gains the toolbox; "Working in this repository" closes with a pointer to it |
| `CLAUDE.md` | one paragraph beside the Commands block naming the toolbox as the full list. The five toolchain lines are byte-identical |
| `doc/roadmap/skills/task-create.md` | §1 names `roadmap status` for titles and `roadmap overview` + `gen/tasks.csv` for the descriptions |
| `doc/roadmap/skills/task-split.md` | §2 names `task new` and `--dry-run`, with why a split is where an invented id hurts most; §5 names `task check` for "ids are unique" |
| `doc/roadmap/skills/task-execute.md` | §6 names `task accept <ID>` as the maintainer's step, what it does, and that the executing agent must not run it |
| `doc/roadmap/skills/task-update.md` | §1 names the two searches that find referencing tasks — `roadmap status -d` for `depends_on`, `grep -rl` for the prose — and says neither is complete alone |
| all five skills | the same pointer line in "What to read" |
| `30-plan.md` | the gap table gains the fifth gap found during execution, so the plan still describes the work |

## Tests

```text
python3 -m unittest discover -s bin/tests     380 tests, OK   (374 before)
bin/cairn task check                          no findings, exit 0
bin/cairn roadmap status | head -1            prints, tool still runs
```

The rest of the done gate, run and passing:

```text
test -f doc/toolbox.md                                 present
grep -c 'doc/toolbox.md' README.md CLAUDE.md bin/README.md   2, 1, 2
grep -l 'doc/toolbox.md' doc/roadmap/skills/*.md | wc -l     5
grep -c 'bin/doc/' doc/toolbox.md                            15
git diff --stat bin/doc/                       3 files, 3 insertions(+)
grep -n 'task new'    …/task-split.md                  returns lines
grep -n 'task accept' …/task-execute.md                returns a line
grep -n 'cairn adr\|cairn arch\|cairn context\|roadmap friction'
        doc/toolbox.md                                 returns nothing
```

The new check was watched failing before it was believed. With `place`
renamed to `situate` across the page, both directions fail — no row for
`bin/cairn task place`, and `task situate` names nothing. With only the
row's heading renamed, the reverse direction fails alone, because the
examples underneath still carry the canonical invocation.

No Dart and no Kotlin changed, so neither toolchain suite is in this
task's gate, as the plan says. Nothing was run against a device or a
running stack.

## Documentation

Updated: `README.md`, `CLAUDE.md`, `bin/README.md`, the three `bin/doc`
pages, and all five roadmap skills, as above.

Deliberately left alone:

* **`bin/doc/*.md` lost nothing.** The signature blocks, the seven
  `--sort` keys, the `--details` samples, the refusal lists, "why an
  amend" and "what it refuses" all stay where they were. Three files,
  three added lines, no deletions.
* **`bin/README.md` keeps the planned tree** — `adr`, `arch`, `context`
  and `roadmap friction` are not on the toolbox, and the page says why.
* **`CLAUDE.md`'s toolchain lines are verbatim.** They are in that file
  because they were got wrong twice (P003); a link was added beside them,
  not in place of them.
* `doc/roadmap/instructions.md`, `00-RULES.md` and `schema.yml` are
  untouched: the skills changed, the workflow they implement did not.
* No ADR is affected. Nothing here decides anything an ADR settled, and
  the two principles that bear on it — P001 and P002 — are satisfied
  rather than amended.

## Follow-up

* **Nothing checks the rows that are not `bin/cairn`.** If
  `frontend/tool/golden_path_check.py` or `backend/tool/smoke_test.py`
  moves, its row goes stale silently. Asserting that every file path a
  row names exists on disk would be a few lines in the same test and
  would still read only. Out of scope here — the plan scopes the check
  to the parser tree — but it is the obvious next notch.
* **Nothing tells a task that adds a command to add its row.** The
  coupling holds because the suite fails, which is the right mechanism,
  but the instruction exists only on the page being governed. If the
  same thing happens twice, that is P003's shape.
* The four planned commands need a row each when they ship; the forward
  walk will demand one on the commit that registers them.

## Friction

* **A gate written as a diff stat encodes a formatting decision that is
  only visible once you try to satisfy it.** "3 files, 3 insertions, 0
  deletions" rules out a standalone paragraph (a blank line is a second
  insertion) and rules out appending to an existing line (a deletion).
  The only shape left is a new final line inside the opening paragraph,
  which held the sentence to ~72 characters. The outcome is good and the
  gate is a real boundary check; the constraint was discovered by trying
  rather than stated.
* **`assertIn` over a document prints the document.** The first version
  of the forward check dumped the whole page into the failure message
  around one missing row. `assertTrue(needle in text, …)` with an
  explicit message is what a documentation test wants, and nothing in
  the testing guidance says so.
* The plan's gap table read as complete and was a survey; a fifth gap of
  exactly the same kind sat one section below one of the four. Finding
  it needed reading each skill end to end rather than jumping to the
  named sections.
