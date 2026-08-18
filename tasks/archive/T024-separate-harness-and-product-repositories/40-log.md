# Log — Separate the harness, the roadmaps and the product

This log is committed **before** the extraction runs, because the
extraction partitions what is tracked at that moment and a record
written afterwards would land nowhere. What happens after it is
recorded in `cairn-roadmap`, which is where this file will then live.

## The partition is not disjoint, and cannot be

The plan asked for four sets covering every tracked file exactly once.
Eight files are in two sets on purpose:

```yaml
doc/roadmap/{ROADMAP.md, schema.yml, 00-RULES.md, instructions.md,
             task-meta.schema.json, .gitignore}:
  both stores. A store that cannot be read without the tool's copy of
  its schema is not a store, it is half of one; roady reads
  <store>/schema.yml and a second copy in the tool would be a third
  thing to keep true. So each store carries its own, and they start
  identical
doc/toolbox.md, CLAUDE.md:
  written for two audiences and split by hand, not moved
```

`derive.py` therefore checks something slightly weaker and more honest
than the plan's wording: every tracked file is in **at least one** set,
and every file in more than one is on a declared list. Nothing is
unassigned and nothing is silently duplicated.

This also settles a question the plan left implicit. The plan said
formats ship with the tool. Where a format is also a project's
declaration — the ADR schema's field list, the slice schema's
`registries:` block — the project keeps the live file and the tool
ships a copy it reads its own records against. cairn is a repository
with records of its own, so its copies are not templates: they are its.

## 37 commits span the divide, and 4 messages are wrong

The plan measured 19 spanning commits from a partial classification.
Measured per commit over all 181, it is 37 — and the number that
matters is smaller still. A message needs rewriting when it describes
work its repository cannot show, and the plan's own gate says what that
means: no harness message may name a product path, and no product
message may name a harness module.

```yaml
harness side, names frontend/ or backend/:  4 commits, 5 fragments
product side, names cairn_lib or roady_lib: 0
```

The other 33 are left alone. Their subjects describe the harness feature
*and* the product-side data it wrote, and both halves are true where they
land: "give the slices a registry per component" is the tool in cairn and
the registries in keepclone. Seven product-side messages name the tool by
its command — `bin/cairn`, `roadmap.py` — and those stay: a project's
commit saying which tool it used is true.

The replacements are fragments, not whole messages, so a rewrite cannot
quietly drop a paragraph, and each one is asserted present before
anything runs.

## The suites could not survive the split as they were

This is the part the plan did not see. Both suites end in tests that read
*this repository* — the corpus is well-formed, both registries describe
what is there, no id is claimed twice, 16 slices, 2 approved exceptions,
more than 100 imports. After the split the tools have no project: cairn
ships without a `frontend/` and roady without a board.

Two fixtures, one per tool, and both are repositories in every sense the
tools care about:

```yaml
bin/tests/project/:        a corpus, a vocabulary, two decisions, a
                           principle, two slices, a declared port, an
                           approved exception, a trap, a Dart package,
                           and a roadmap store — so `cairn context`
                           answers all five sections here, the last one
                           through a real `roady` call
bin/roady_tests/project/:  a schema, an epic, a milestone, one task in
                           each tier, and a task carrying derives_from
```

The tests that read a repository now read the fixture, and the command
tests run *in* it, because no command takes a corpus or a store
directory — that is the point of discovery, so pointing a command at a
fixture means running it there.

What the fixtures cannot carry is the two ratchets: keepclone's
"exactly 2 approved exceptions, and the number only shrinks" and "more
than 100 imports". Those are the project's numbers and the project's
guard is its own pre-commit hook running `cairn arch check`. The
assertions survive against the fixture's numbers; the ratchet does not.
It is named in the result as work keepclone should get back.

## Two things the fixture broke, and what fixed them

The fixture's slice page carries a `trap:` block — it must, or the trap
rules are never exercised over a real page — and the repository's own
`arch check` reported it as surfaced by nothing, because it sits outside
the scanned roots. `doc/architecture/traps/schema.yml` gains
`bin/tests/project/**` as a third exclusion, beside the task
directories and the design notes: the places where writing about the
format, or about somebody else's code, is ordinary.

`derive.py` first wrote its path sets into the task directory. A list of
task directories is a task named by its path, which is the one thing
`roady task check` refuses — 585 findings. The sets are written where
they are asked for and never into the repository; the script is the
record, and it is deterministic.

## What is left for after the extraction

Landing the four repositories: the configuration files, the hooks, the
three documents that split by hand, the reference pages' relative links,
`roady accept`'s cross-repository arguments, and the convention in
`instructions.md`. All of it is ordinary work whose record is its own
commit, in the repository it lands in.

---

*Written after the extraction, in the store the extraction created.*

## What the landing actually cost

The four repositories came out clean; making them *work* took a second
pass per repository, and none of it was in the plan:

```yaml
cairn:      its own .cairn/cairn.yml, areas.yml, ADR schema and rules,
            and the two architecture schemas — it reads records now, so
            it has to have some. The three principles' binds named paths
            that no longer exist, and a record's paths may change while
            its meaning may not, so they were repointed
documents:  the toolbox split three ways, bin/README.md split into two
            products' READMEs, CLAUDE.md into three. 51 relative links
            broke; every one was found by walking the markdown and
            testing the target, which is a check worth having as a
            command
stores:     every `bin/roady …` in the two stores' own pages named a
            binary that is not in them. They now name ../cairn
keepclone:  the hook runs the sibling tools and skips when they are not
            there, so a clone of the product alone still builds
```

## One .cairn/ per repository, not per tool directory

roady.yml first went into `cairn/roady/.cairn/`, which is where roady's
own root is. Then `roady roadmap status` from cairn's root failed: the
walk up from there finds no roady.yml. One file at cairn's root answers
for both, because discovery walks up and roady is a directory inside
cairn's repository, not a repository of its own.

## accept could not survive the split unchanged

It amended the commit that did the work. That commit is in another
repository now, and there is nothing in the store to fold the transition
into. It commits instead — in the store, as the identity in roady.yml —
and `--sha <repo>=<sha>` is what joins the two histories.

Two things bit while writing it, both about git's environment:

```yaml
-c user.name loses to GIT_AUTHOR_NAME:
  which a pre-commit hook always sets. The identity goes in the
  environment instead, where it wins
git worktree add refuses inside an inherited working tree:
  seven sweep tests fail when the suite runs from a hook. The hook
  clears GIT_DIR and friends before running them — they are tests about
  git's behaviour and need a clean environment to see it in
```

## The product came through untouched

```text
fvm dart run build_runner build   286 outputs
fvm flutter analyze               No issues found!
fvm flutter test                  1041 passed
./gradlew test                    BUILD SUCCESSFUL
```

`lib/_gen/` is generated and gitignored, so a fresh checkout has none of
it and the analyzer reported 1176 issues until `build_runner` ran. That
is the ordinary first step in a new clone, and worth knowing before
reading a number like that as damage.
