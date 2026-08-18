# Plan — Separate the harness, the roadmaps and the product

# Analysis

The partition, measured per commit over 178 commits on `main`:

```yaml
C  cairn + roady code and docs:                    3 commits alone
c  cairn-roadmap (v0 tasks, E17, milestone v0):   16 alone
k  keepclone-roadmap (v1-v5 and their epics):     23 alone
K  keepclone (frontend, backend, product docs):    9 alone
kK product and its records together:              64
Cc harness and its records together:               3
CcK all three:                                    10
spanning the harness/product divide:              19  ← messages to rewrite
```

The 19 are one recognisable pattern: a harness feature that also wrote
product-side data, because the slice registries live with the components
they describe (`frontend/doc/slices/`, `backend/doc/slices/`). That
pattern is permanent and correct — after the split those become two
commits in two repositories.

Two sha references would stop resolving: `B004`'s log cites `cea8a80`,
and `D005`'s log documents `git show 721ef0b^:doc/roadmap.md` as a
recovery path. Both are in archived task logs that land in
`keepclone-roadmap`, whose history no longer contains those commits.

Formats and instances are entangled in a way the move must separate:

```yaml
formats (the tool's):    doc/adr/00-RULES.md, doc/adr/schema.yml,
                         doc/design-notes/00-RULES.md,
                         doc/roadmap/{00-RULES.md, schema.yml,
                         instructions.md, task-meta.schema.json},
                         doc/architecture/{slices,traps}/schema.yml
instances (the project's): the 31 ADRs, areas.yml, the registries, the
                         traps, the tasks
design notes:            by their own `Area` field — `process` to cairn,
                         `system` to keepclone. Both that exist today are
                         `process`, so both move to cairn and keepclone
                         keeps the directory empty
```

`doc/areas.yml` says so itself: "the vocabulary is local … areas,
components and what counts as a slice are this repository's".

`doc/toolbox.md` is not one page. Of its ten sections, four are roady's
commands, four are cairn's, and two — "Is the code still good?" and "Does
the running stack actually work?" — are the product's fvm, Gradle, Docker
and hand-run checks. It splits three ways, and keepclone keeps a toolbox
of its own rather than losing the page.

# Implementation Strategy

**Moves only.** No behaviour change, no refactoring, no new command
except what the accept convention forces. Everything that could have been
done in T022 or T023 was.

**Formats ship with the tool.** After the move, cairn carries the ADR
schema, the design-note rules and the architecture schemas; roady carries
the roadmap schema, `instructions.md`, `00-RULES.md` and the task meta
schema. A project supplies instances and its own `areas.yml`. The
configuration keys T022 created stay, as overrides for a project that
wants its own copy — the default becomes the tool's.

**The four extractions**, each from a fresh clone of this repository:

```sh
# cairn (with roady nested)
git filter-repo \
  --path bin/ --path doc/principles/ --path doc/toolbox.md \
  --path doc/adr/00-RULES.md --path doc/adr/schema.yml \
  --path doc/design-notes/ --path doc/roadmap/skills/ \
  # doc/toolbox.md is split by hand first, not extracted whole
  --path doc/roadmap/instructions.md --path doc/roadmap/schema.yml \
  --path doc/roadmap/00-RULES.md --path doc/roadmap/task-meta.schema.json \
  --path doc/architecture/slices/schema.yml \
  --path doc/architecture/traps/schema.yml \
  --path-rename bin/:  ...                       # into the target shape

# cairn-roadmap: v0 tasks, E17, milestone v0
# keepclone-roadmap: doc/roadmap/ minus the above
# keepclone: everything else, minus doc/roadmap/ and the harness paths
```

The exact `--path` sets are derived, not guessed: v0's task ids come from
`milestones/v0/meta.yml`, and the harness set is the complement of the
product set. Write the sets into a script under the task directory before
running anything, and check that the four sets partition `git ls-files`
with no overlap and no remainder. That check is the one thing standing
between this and a file quietly landing in two repositories or none.

**Messages.** `--message-callback` driven by a `sha → message` map, one
map per repository, holding only the 19. Every other message passes
through untouched. The two dangling sha references become the text they
describe rather than a hash.

**Target shape:**

```text
/cairn                     bin/{cairn,cairn_lib,tests}
                           doc/{adr,principles,reference,design-notes,
                                toolbox.md}   ← formats + P001 P003 P004
                           skills/design-sparring.md
                           roady/  bin/{roady,roady_lib,tests}
                                   doc/{principles/P002, reference,
                                        instructions.md, schema.yml,
                                        00-RULES.md, task-meta.schema.json,
                                        toolbox.md}
                                   skills/task-*.md
/cairn-roadmap             epics/E17  milestones/v0  tasks/{,backlog,archive}
/keepclone-roadmap         epics/E01-E16  milestones/v1-v5  tasks/…
/keepclone                 frontend/ backend/ doc/{adr,architecture,
                           principles,design-notes,toolbox.md,…}
                           areas.yml CLAUDE.md
                           .cairn/{cairn.yml,roady.yml} .githooks/ .claude/
                           doc/principles and doc/design-notes exist empty:
                           the concept is kept, the records are earned
```

**Roady owns its store's commits.** `roady.yml` gains an identity, and
every write roady makes commits under it:

```yaml
store:    ../keepclone-roadmap
identity: { name: roady, email: roady@localhost }
```

**The cut-over.** Nothing is done in place, and the working copies come
last:

```sh
# every branch merged or dropped, every tree clean, then no worktrees:
# they are worktrees of a repository that is being replaced
git worktree list && git worktree remove <each>
cd /tmp/split && git clone --no-local {keepclone}/keepclone src
# check the partition, run the four extractions, verify all four
mv {keepclone}/keepclone {keepclone}/keepclone-legacy
mv /tmp/split/{cairn,cairn-roadmap,keepclone-roadmap,keepclone} \
   {workspace}
```

The four land as **siblings**, and every later worktree of keepclone is a
sibling too, because `cairn.yml` names the store as `../keepclone-roadmap`
and that has to resolve identically from each one. That is what makes the
store single and shared, which is the whole point of unbranching it:

```yaml
never: a worktree, a branch or a second checkout of a roadmap store
why:   branching it is what produced cross-worktree id collisions, a task
       reading as unprepared in the tree it was opened in, and a status
       stuck on a branch until merge
also:  a worktree branch is named <type>/<TaskID>-<slug>, or roady cannot
       say who holds a task
```

The old repository stays as `keepclone-legacy` until the four are trusted.
It is the archive, never the source of a fifth extraction.

**The cross-repository convention**, which this task must define because
it creates the problem:

```yaml
one commit per repository, each self-contained and each able to build
the primary repository — the one carrying most of the change — takes the
  footer: "Closes F072"
the others name the id in the body without a keyword, so a footer scan
  finds exactly one
roady accept <ID> --sha <repo>=<sha> [--sha …]:
  writes status, archives the directory, records the shas on the task,
  and commits the store under roady's identity
```

Rejected: a single "meta commit" referencing the others (nothing can
verify it), and deriving status from footers across repositories (already
rejected once — git log is an event store, status is state).

# Files to Modify

```yaml
tool/split/*.sh:
  the derived path sets, the partition check, the four filter-repo runs,
  and the sha → message maps. Written before anything runs; kept in the
  task directory as the record of what was done

.cairn/cairn.yml, .cairn/roady.yml:
  land in keepclone, pointing at ../keepclone-roadmap and at the friction
  store F072 will use

CLAUDE.md:
  splits. keepclone keeps the product's rules and the harness-facing ones
  it needs; cairn and roady each get their own

.githooks/pre-commit:
  one per repository. keepclone's runs cairn and roady checks; cairn's and
  roady's run their own suites

doc/roadmap/tasks/**, doc/roadmap/{epics,milestones}/**:
  partitioned by milestone into the two roadmap stores

roady: task/accept.py, doc/instructions.md:
  the accept convention above, and the cross-repository rules
```

# Task Checklist

1. Derive the four path sets from the tree and from `milestones/v0`.
   Assert the partition: every tracked file in exactly one set.
2. Write the four filter-repo scripts and the two message maps.
3. Write **this task's own `40-log.md` and `50-result.md` and commit
   them**, before any extraction runs. The extraction partitions what is
   tracked at that moment, so a record written afterwards never reaches
   `cairn-roadmap`: this is the one task that destroys the repository its
   own records live in. Only the status flip is left for afterwards, and
   it happens in the new store, through roady.
4. Run each extraction on a fresh clone into a scratch directory; do not
   touch the original until all four verify.
5. Verify each: `git log --follow` on a sampled file, the suite that
   belongs there, and no file from another set present.
6. Rewrite the 19 messages per side; re-read each one against the tree
   its repository now holds.
7. Fix the two dangling sha references.
8. Land the configuration files, the hooks and the split `CLAUDE.md`.
9. Teach `roady accept` the `--sha` recording and the store identity;
   write the convention into `instructions.md`.
10. Run every check in every repository, then set this task's status in
    `cairn-roadmap` and accept it there.

# Boundaries

* **Moves only.** No behaviour change beyond `roady accept`'s new
  arguments and the store identity, both forced by the split.
* **Do not rewrite messages that do not span the divide.** 159 of 178
  are untouched; a sweep over all of them is how a history becomes fiction.
* **Do not squash, reorder or drop commits.** Extraction drops commits
  that end up empty; nothing else does.
* **Do not touch the original repository until all four extractions
  verify** in a scratch directory. This is the one step with no undo.
* **Do not run an extraction before this task's own log and result are
  committed.** They are records of the migration and belong in
  `cairn-roadmap`; written afterwards, they land nowhere.
* **Do not change the roadmap schema, the ADR schema or any record's
  content** while moving it. A path inside a moved document may change;
  its meaning may not.
* **Do not merge the two roadmap stores** or move a task between
  milestones to tidy the partition. v0 is harness because it is, not
  because it is convenient.
* **Do not create the friction store or any friction file.** F072 owns
  it and runs after this.
* **Do not resolve the still-open question of how a worked repository
  obtains its CLAUDE.md rules.** Split the file; leave the templating
  question to a later task.

# Definition of done

```sh
# the partition is total and disjoint — run before anything moves
tool/split/check_partition.sh          # every tracked file in exactly one
                                       # set; 0 overlaps, 0 remainder

# per repository, in its own checkout
cd cairn            && python3 -m unittest discover -s bin/tests   # green
cd cairn/roady      && python3 -m unittest discover -s bin/tests   # green
cd keepclone        && ../cairn/../cairn/bin/cairn adr check                # clean
cd keepclone        && ../cairn/../cairn/bin/cairn arch check               # clean
cd keepclone-roadmap && ../cairn/roady/../cairn/roady/bin/roady roadmap status | wc -l
                                       # 111 tasks, v1-v5 only
cd cairn-roadmap    && ../cairn/roady/../cairn/roady/bin/roady roadmap status | wc -l
                                       # 18 tasks, v0 only

# history survived
cd cairn      && git log --follow --oneline bin/cairn_lib/adr/cli.py | wc -l
cd keepclone  && git log --follow --oneline frontend/lib/main.dart | wc -l
                                       # both > 1

# nothing leaked
cd keepclone  && git ls-files | grep -cE "^(bin/|doc/roadmap/|doc/principles/)"
                                       # 0
cd cairn      && git ls-files | grep -cE "^(frontend/|backend/)"   # 0

# the 19 messages, reviewed by hand and then checked mechanically
cd cairn     && git log --format=%B | grep -ciE "frontend/|backend/"  # 0
cd keepclone && git log --format=%B | grep -ciE "cairn_lib|roady_lib" # 0

# the product still builds and passes
cd keepclone/frontend && fvm flutter analyze && fvm flutter test
cd keepclone/backend  && ./gradlew test
```

The product gates run here — unlike T022 and T023 — because this task
moves the product's files.

# Risks

| Risk | What shows it |
| --- | --- |
| A file lands in two repositories or in none | `check_partition.sh`, run before the extraction rather than after |
| The original repository is damaged mid-migration | Nothing is run against it until four verified clones exist; the original becomes the archive, not the source of a fifth |
| This task's own records are outside the partition | `cairn-roadmap` holds T024 with no log and no result. The checklist commits both before the extraction; the status flip is the only thing left for afterwards |
| A rewritten message describes work its repository cannot show | The two `git log --format=%B` greps, plus reading all 19 by hand |
| `git log --follow` breaks because a rename crossed an extraction | The follow checks on a sampled file per repository |
| The product's build silently depends on a harness path | The Flutter and Gradle gates, run inside the moved tree |
| Cross-repository work has no convention and the first task invents one | `instructions.md` carries it before F072 starts |
| The roadmap partition splits a dependency edge | `roadmap status -d` in both stores reports no unresolvable `depends_on` |
