# Log — F068

## The edges were re-measured, and the test half changed the shape

The plan's graph was measured over `frontend/lib` and
`backend/src/main/kotlin`. Re-measuring over everything the registries
have to *own* — the test trees as well — produced a much wider graph: a
slice's tests reach into other slices' `data/` in eight places on the
client (`snapshot_queue`, `sync_repository`, `settings_repository`,
`session_store`, `keyring_store`, `database_local_account_data`) and two
on the server (`auth.DeviceRepository`, `auth.InactiveDeviceSignOut` from
sync's tests, `account.RegistrationService` from auth's).

Written as `approved_exceptions` those alone would be ten, twice the
threshold the plan's risk table set for "stop and report rather than
legalising edges by writing them down". Written as `may_depend_on` they
would legalise a data-layer reach-through for every slice, which is worse.

So the schema separates the two jobs a root does:

```yaml
source_roots: every path is owned, and may_depend_on governs the imports
test_roots:   every path is owned, and may_depend_on does not govern it
```

A test constructs the collaborators of the thing it exercises; that is
what a test is, and turning each construction into a published port would
fill the registry with fixtures. Ownership still covers the test tree,
which is what `F069` needs to answer "which slice is this file in?" and
what the coverage criterion asks for. `F070` inherits the same split, and
its own description already scopes its scan that way.

The consequence: the exception count is 2, both on the client, both in
`lib` — exactly the two the plan measured.

## backend/src is declared as its two halves

The plan named `backend/src` as the backend registry's single root.
`main` and `test` are the whole of it, so declaring them separately
covers the same tree and lets the split above apply on both sides.

## What the plan expected to find and did not

`F069`'s acceptance criteria no longer name `patterns` — they were
rewritten to `may_depend_on` and `approved_exceptions` before this task
started. Nothing to drop, so `F069` is not edited.

## The done gate contradicted checklist item 1

The gate grepped for `patterns:` across `doc/architecture/slices` and both
registries, expecting nothing — while item 1 asks the schema to record
that `patterns` was rejected, which spells the field name. The grep is
now over the two registries only, which is what it was for: no *slice*
carries the field.

## Two rules the criteria did not name, added because the data needed them

`doc:` paths are checked against what git tracks, the same way `adr
check` checks `detail:`. A registry that points at a page which has moved
is the failure this is worth having at all.

A slice folder holding a prose page but no `meta.yml` is reported as
well: the acceptance criterion "a slice is a folder holding `meta.yml`
and its prose page" has no other enforcement, and a half-written slice
is invisible to every other rule — the loader simply does not see it.

## The child rule had to say which claim wins

"A child's `owns` lies inside its parent's" and "two slices owning one
path is a finding" contradict each other as stated: every file in a child
slice matches its parent's glob too. The schema resolves it — a child's
claim *narrows* its parent's, and the deepest match owns the path — and
`arch check` reports a conflict only between slices that are not each
other's ancestors. Nothing populates a second level today, so this is
covered by fixtures rather than by the repository.
