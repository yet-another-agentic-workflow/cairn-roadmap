# Log — One friction inbox, and a skill that judges it with a memory

## The five places became six, and two of them changed repository

The plan named `instructions.md`, `schema.yml`, `00-RULES.md`,
`skills/task-execute.md` and P003. After T024 the first three are not
roady's — they belong to each **store**, and there are two stores. The
same three edits are therefore made twice, in `keepclone-roadmap` and in
`cairn-roadmap`, and `schema.yml` has a third copy in roady's fixture
project. All three copies were byte-identical before the edit and are
byte-identical after it.

The sixth place was not in the plan: `roady_lib/roadmap/cli.py` named
`roadmap friction` as an example of a future command. Friction is
cairn's now, so the example was changed rather than left to teach the
wrong home.

## The 17 became 20, and they belong to two inboxes

The count is derived, as the plan's risk table required, and it moved
for two reasons. Three more results accrued while T022–T024 ran. And
T024 split the board: 19 of the results carrying a section are in
`cairn-roadmap` and one — F052 — is in `keepclone-roadmap`.

One inbox per project, so that is two inboxes: `../cairn-friction` with
19 reports and `../keepclone-friction` with one. The plan named only
keepclone's `cairn.yml` because it was written when there was one
repository; cairn is a worked project in exactly the same sense, and its
own friction had nowhere else to go.

## `friction.store` is the one key with no default

Every other key in `cairn.yml` falls back to today's layout, so a nearly
empty file works. This one falls back to nothing. A default would create
the case the design cannot afford: a directory nobody made, read as an
empty inbox rather than as a project that keeps none. Absent means
unset, and both commands say so by name.

It is also the one declared path that resolves — `store_of` calls
`resolve()`. `../cairn-friction` joined to the checkout root would
otherwise print with the checkout still inside it, and every report path
under it too.

## A test already used `friction:` as its unknown section

`test_configuration.py` refused `friction:\n  store: …` as an example of
a key the schema does not declare. Adding the section made the example
true and the test fail. The example is now `worklog:`, which is the
same test of the same behaviour and is not on anyone's roadmap.

## The command grew a second verb, and the plan named one

`friction store` prints where the inbox is. The store is outside the
checkout by construction, so an agent about to write a report cannot
find it by looking around — and the alternative is naming the path in
`CLAUDE.md`, the rules page, the skill and the reference, which is four
copies that drift the first time a project moves its store. It reads
configuration and creates nothing, so the read-only boundary holds.

## Two counts in the plan were pre-split and are now wrong

"The seventh reference page" is the fifth: cairn kept four after T024
and roady has its own. `doc/toolbox.md`'s own sentence about how many
pages there are moved with it, and `test_toolbox.py` carries the tuple
that makes it a check rather than a claim.

## What was deliberately not done

Nothing in the inbox was judged, which is the plan's first boundary. The
eight-origin gate-line item is visible in `cairn friction list` on the
first line of the first report and stayed there: the first pass is the
maintainer's, and doing it here would have been this task recording
friction and judging it in the same breath — the exact split P003
exists to prevent.
