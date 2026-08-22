# Log

## Baseline, before the first edit

Both suites and every mechanical gate line, run on the branch at the
commit it was cut from (`ec68d92`):

```text
roady:  Ran 460 tests — OK
cairn:  Ran 426 tests — OK
roadmap next    exit 0, recommends F076, no Warnings block
roadmap status  exit 0, 25 lines, no marker
task path F076  exit 0, one line
task check      "no findings", exit 0
.githooks/pre-commit  exit 0

grep -rn "aged_plans"      -> nothing
grep -rn "last_commit_date" -> nothing
grep -n "aging.py" roady/doc/reference/roadmap.md -> nothing
grep -rn -- "--follow" roady/bin/roady_lib/ -> TWO HITS (see below)
```

## The `--follow` gate line contradicts itself at baseline

`grep -rn -- "--follow" roady/bin/roady_lib/` is written in the done
gate as "returns nothing". It already returns two hits on a clean
`main`:

```text
repository.py:22       prose in the module docstring, about `git mv`
task/ids.py:198        prose in a docstring, about id allocation
```

Both are sentences, not git invocations, and neither is this task's.
The Boundary the line exists to prove — *no git call here passes
`--follow`* — is unambiguous and untouched; only the line's wording is
wrong, because whoever wrote it did not run it.

Flagged as a preparation defect rather than repaired: the line is left
exactly as the plan wrote it, and it is judged against the baseline
above — this change must add no third hit. That is what §3 of
`task-execute` says a mechanical line has to show.

## `cairn context` cannot be run in this repository

`task-execute` opens with "run `cairn context <path>` first, for every
path the plan names". In this checkout it exits 1 on every query:

```text
$ bin/cairn context roady/bin/roady_lib/repository.py
error: doc/architecture/slices/schema.yml declares no registries
```

Pre-existing on a clean tree, and correct as far as cairn is concerned
— cairn is the tool that *reads* a registry and declares none of its
own, which `doc/architecture/slices/schema.yml` says in so many words.
But it makes the skill's first instruction unrunnable in the repository
the skill ships from. The reading was reconstructed from the parts:
`adr for` (P001 binds these paths), the empty `doc/architecture/traps/`,
and `task touching roady/bin/roady_lib/roadmap/` (F076 alone).

Recorded as friction.

## The `--follow` gate line, judged against its baseline

It now returns four hits rather than the two it started with. The two
new ones are prose in `last_commit_date`'s docstring, saying that
`--follow` is never passed and why the `task accept` rename is the
reason. Removing them to keep a grep clean would be letting the gate
line write the documentation, and the next reader of that function will
ask exactly that question.

The Boundary itself is unchanged and provable with a sharper line:

```sh
grep -rn '"--follow"' roady/bin/roady_lib/    # nothing
```

Every git argument list in `roady_lib` is string literals, so that is
the whole search space. The only `"--follow"` anywhere under `roady/`
is in `test_task.py`, about id allocation, and predates this branch.

## `task check` could not be proven against the shared fixture

The done gate asks for a test that `task check` gains no finding. The
obvious shape does not work: `check` takes no `--roadmap` on purpose,
so it can only be driven in the fixture project under
`roady/bin/tests/project/` — whose one ready task has no `depends_on`,
and giving it one would change what every other fixture-driven test
sees.

`CheckIgnoresAnAgedPlanTest` builds a project of its own instead: a
temporary git repository with a `.cairn/roady.yml` naming a store
inside it, two commits eight days apart, and the guard run from that
directory. It asserts both halves — that `roadmap status` marks the id
in that store, so the store really is aged, and that `task check` there
still says `no findings` and exits 0. Without the first assertion the
second would pass on any store at all.

## `task path` reads the roadmap twice

`paths.task_directory` loads the roadmap and answers with a string;
only the model can say what a task depends on, so the aging read needs
a second load. Threading a loaded roadmap into `task_directory` would
have been one walk instead of two, but it moves that function's own
error into `cli.py` and `paths.py` is not in the plan's Files to
Modify. Noted in the reference page rather than left to be rediscovered.
