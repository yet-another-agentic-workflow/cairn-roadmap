# Log

## The hand-kept index table disagrees with the frontmatter, in six rows

The done gate diffs `adr list --table` against the table in
`doc/adr/README.md`. They differ in six rows and three ways, and the
frontmatter is right in all three.

```yaml
abbreviated_built_note:  [ADR-0015, ADR-0020, ADR-0021, ADR-0022]
partial_written_as_built: [ADR-0016, ADR-0020, ADR-0021]
a_different_title:       [ADR-0031]
```

The trailing clauses in the table are *abbreviations* of `built_note` —
"sharing and rotation deferred" for "sharing and key rotation are
designed and deliberately not built". No renderer reproduces those; a
renderer prints the note.

Three rows say "built" where `built:` says `partial`. That is the older
two-state vocabulary — which the page's own prose still uses, "*built* …
*not built*" — surviving the migration that gave `built` three values.

ADR-0031's Decision cell is a different sentence from the record's
`title:`. The record's frontmatter and its own `# ADR-0031:` heading
agree with each other; the index does not.

The page calls its table "a view over the frontmatter rather than a
second source of it", so the frontmatter wins and the table is stale in
six places. Neither is edited here: changing a record is a decision, and
the table is hand-owned. It is a finding in `50-result.md`, and
`list --table` prints the paste that fixes it.

## `schema.yml` is data everywhere `check` needed it

The risk `check_reads_a_schema_that_is_half_prose` did not fire. More
read as data than the plan assumed: `record.required_fields`,
`fields_by_kind` with its `applies_to` and `required`,
`optional_fields`, every `allowed:` enum, `claim.fields` with its
`required:` flags and its `allowed:` kinds, `claim.fields.id.pattern`,
`edges.kinds`, and `repository.*.directory`. Two more became data that
the plan had listed as code — `min_items`, which is what makes "an empty
`rationale` or `binds`" a rule the schema states, and `type:`, which is
what says which fields have to parse as a date. `doc/areas.yml` gives
`areas` as a mapping.

What stayed in code, and why:

```yaml
the two filename globs:
  "repository.*.filename_pattern is '<NNNN>-<slug>.md' -- a description
   of a name, not a glob. The plan said so, and it holds."

the id-to-filename rule:
  "The schema declares the id *pattern*; that ADR-0012 wants a file
   starting '0012-' and P001 one starting 'P001-' is a convention over
   it, not something it states."

four value meanings:
  "accepted, superseded, partial, preference. The vocabulary is read;
   what the supersede pair means, and that a preference needs an owner,
   is the rule."
```

## The prose half of `rests-on` scans bodies, not the whole file

A claim token in a record's frontmatter is a typed edge and is already
reported as one, so the prose scan reads only the body below the
frontmatter. Scanning the whole file would report every typed edge twice,
once in each half of an output whose point is to keep them apart.

## An unreadable record is carried, not raised

The loader was going to raise on a file whose frontmatter is missing or
will not parse. That is the wrong shape: `check` is the thing that has
to report exactly those, and a loader that refuses the corpus has
nothing to say about the one file that broke it. They are carried as
`Unreadable` beside the records instead — `check` turns them into
findings, and every other command answers with a warning on stderr.

## What `check` found in the corpus

Nothing, once the derived-edges comment was added to all 35 records. The
82 `binds` globs all match tracked files, the graph has no cycle and no
dangling reference, and the one supersede pair is well-formed. The risk
`the_corpus_fails_its_own_check` did not fire.
