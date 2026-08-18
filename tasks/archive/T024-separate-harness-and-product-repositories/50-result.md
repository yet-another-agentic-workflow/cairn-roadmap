# Result — Separate the harness, the roadmaps and the product

Four repositories, where there was one. This file was written before the
extraction — it had to be, or it would have landed nowhere — and
finished in `cairn-roadmap`, which is where the extraction put it.

```text
/cairn               the two tools, with roady nested; 38 commits
/cairn-roadmap       the harness's board: v0, E17, 21 tasks
/keepclone-roadmap   the product's board: v1-v5, 111 tasks
/keepclone           frontend, backend, and the records they are about
/keepclone-legacy    what all four came out of, kept until they are
                     trusted; the archive, never the source of a fifth
```

# Commit

```text
chore(meta): make the suites stand without a project, and derive the split

The extraction that follows leaves cairn and roady without a project:
no frontend/, no corpus, no board. Both suites end in tests that read
this repository, and those tests would have nothing to read.

Each tool gets a fixture that is a repository in every sense the tool
cares about. cairn's carries a corpus, a vocabulary, two slices with a
declared port and an approved exception, a trap, a Dart package and a
roadmap store — so context answers all five sections there, the last
one through a real roady call. roady's carries a schema, an epic, a
milestone and one task in each tier.

Beside them, the split itself: the derivation of the four path sets and
the check that they cover the tree, the classification of every commit
by the repositories it touches, and the four message fragments that
stop being true once the repositories are apart.

Closes T024
```

# Summary

Everything the split needs that can be done *before* the split, plus
this task's own records — which have to be committed first, because the
extraction partitions what is tracked at that moment and a record
written afterwards would land in no repository.

Three things are here: the fixtures that let each tool's suite stand
without a project, the scripts that derive and perform the split, and
the log and result you are reading.

# Changes

```yaml
bin/tests/project/:
  new. cairn's fixture project: .cairn/cairn.yml, doc/areas.yml, the
  ADR schema and two decisions and a principle, two slice registries
  with one edge through a declared port and one approved exception, a
  trap on a slice page, a Dart package with three files, and a roadmap
  store with one task. Every command answers here

bin/roady_tests/project/:
  new. roady's fixture store: the schema, an epic, a milestone, and one
  task in each of the three tiers, one of them carrying derives_from

bin/tests/{test_adr,test_arch,test_context,test_guard}.py:
  the tests that read a repository read the fixture; the command tests
  run in it. test_context resolves roady beside cairn so the tasks
  section is a real call rather than the degrade path

bin/roady_tests/{test_task,test_deriving,test_roady}.py:
  the same, against the fixture store. The hook test asks git for the
  working tree rather than the tool's own root, because a hook is one
  per repository and roady is a directory inside one

bin/roady_lib/task/cli.py:
  one refusal still said `../cairn/bin/cairn task place`

doc/architecture/traps/schema.yml:
  bin/tests/project/** is a third exclusion. A fixture's page carries a
  trap about the fixture's code, which is not this repository's

doc/roadmap/tasks/<this task>/split/derive.py:
  the four path sets, and the check that every tracked file is in at
  least one and that every file in more than one is declared

doc/roadmap/tasks/<this task>/split/classify.py:
  every commit by the repositories it touches, and the ones spanning
  the divide

doc/roadmap/tasks/<this task>/split/messages.py:
  the four commit messages that stop being true, as fragments asserted
  present before anything runs

doc/roadmap/tasks/<this task>/split/extract.sh:
  four fresh clones, four filter-repo runs, the renames into the target
  shape, and the message callback
```

# Tests

```text
python3 -m unittest discover -s bin/tests         331 tests, OK
python3 -m unittest discover -s bin/roady_tests   363 tests, OK
../cairn/bin/cairn adr check · ../cairn/bin/cairn arch check        no findings
../cairn/roady/bin/roady task check                              no findings
```

Against the fixtures, by hand:

```text
cd bin/tests/project && cairn adr check           no findings
cd bin/tests/project && cairn arch check          no findings
cd bin/tests/project && cairn context lib/notes/note.dart
                                                  five sections, F001
                                                  among them
cd bin/roady_tests/project && roady task check    no findings
cd bin/roady_tests/project && roady roadmap status  three tasks
```

The derivation, on this tree:

```text
cairn                  148 paths
cairn-roadmap          111 paths
keepclone-roadmap      514 paths
keepclone              488 paths
tracked               1253 paths, 21 harness tasks, 8 declared duplicates
```

The extraction, on a clone:

```text
cairn              36 commits    cairn-roadmap      33 commits
keepclone-roadmap  49 commits    keepclone         120 commits

git log --follow bin/cairn_lib/adr/cli.py       4 commits
git log --follow frontend/lib/main.dart        10 commits
keepclone holds no bin/, doc/roadmap/, doc/principles/   0
cairn holds no frontend/, backend/                        0
cairn's messages name no product path                     0
keepclone's messages name no harness module               0
```

# Documentation

```yaml
updated:
  doc/architecture/traps/schema.yml: the third exclusion, and the note
                                     above it now covers all three
left alone:
  everything else: the documents that split by hand — doc/toolbox.md,
                   CLAUDE.md, bin/README.md — are split in the
                   repositories they land in, where the split is
                   reviewable as a diff against what each keeps
```

# After the extraction

Each repository needed a second pass, and the log says what each one
cost. What is worth carrying out of it:

```yaml
cairn is a worked repository now:
  it keeps three principles, the formats it reads them by, and a
  vocabulary of its own. `cairn adr check` runs over it. It declares no
  slice registry: `arch check` is a query it answers for a project, and
  bin/tests/project/ is the project it is exercised against

one .cairn/ per repository, one file per tool:
  not one per tool directory. roady is a directory inside cairn's
  repository, and discovery walks up, so cairn's root answers for both

accept commits, and no longer amends:
  the work is in another repository's history. The transition is one
  commit in the store, made as roady, recording every --sha it was
  given. `roady/doc/reference/task.md` carries the convention for a
  change that spans two repositories

the documents split by hand:
  the toolbox three ways, the README two, CLAUDE.md three. 51 relative
  links broke and were repaired; the four repositories now hold none
```

# Follow-up

```yaml
a link checker is missing, and was needed four times:
  51 broken links after the split, found by a throwaway script that
  walks every markdown file and tests each relative target. It belongs
  in cairn beside `adr check` — the records already point at each other
  and nothing notices when one moves

the two ratchets lose their guard:
  "exactly 2 approved exceptions, and the number only shrinks" and
  "more than 100 imports crossing a slice boundary" are keepclone's
  numbers. Their assertions survive against the fixture's numbers, and
  the ratchet does not. keepclone's own pre-commit hook runs
  `cairn arch check`, which catches an exception with no reason but not
  an exception that should not have been added. A task should give
  keepclone that ratchet back — a number in a file the hook compares
  against, which is the shape it always had

how a worked repository obtains its rules:
  keepclone's CLAUDE.md will point at ../cairn/roady/skills/. The
  templating question was deferred by this task's plan and stays
  deferred
```

# Friction

```yaml
a plan cannot measure a split it has not done:
  19 spanning commits became 37, the four-way partition became
  four-plus-eight, and the suites' dependence on the repository they
  sit in was invisible until the tools had no repository. None of the
  three was a mistake in the plan; each was a fact only the doing
  produced. What the plan got right was the order — configuration,
  then modules, then repositories — and that is what made each
  surprise survivable

a tool's test suite is a worked repository in disguise:
  every backstop that says "this repository" is a dependency on the
  project the tool grew up in. It reads as thoroughness and is
  coupling, and it costs nothing until the tool is asked to be a
  product. A fixture project should be how a tool tests itself from
  the first such test, not from the split

the check that guards the records refused the record of the split:
  585 findings, because a list of task directories is a task named by
  its path. The rule is right and the finding was right; what is
  missing is a way to say "this file is a list of paths, on purpose",
  which is what the traps schema already has for prose and the task
  scan has for the archive
```
