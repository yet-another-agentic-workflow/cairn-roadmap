# Result

## Commit

```text
feat(adr): say which decisions still have to be judged for meaning

`adr check` proves the graph is well-formed and never reads a word of
what a record says. Two decisions that contradict each other pass it
cleanly, and nothing else asks. `adr audit` is the half of that
question a command can answer: which records a pass would be handed,
which recorded verdicts still describe the records they were made
about, and which records nothing has read. The judging is
skills/adr-audit.md's -- P001, and the same seam friction already has.

A verdict carries the hash each record it named had when it was
judged, so it expires when one of them is edited and not before. That
holds for a dismissal too, which is what stops a settled false alarm
being re-argued every pass.

The suspect-pair heuristic the sketch had is dropped rather than
deferred. Over a real 31-record corpus `area` proposes 178 of 465
pairs and narrows nothing, `binds` and the edges are routinely written
after the records they describe, and the whole corpus is one read. The
scope is `all`, and the ledger records that so a narrower one fits the
same file later.

cairn reads the ledger and the skill writes it, so no command in the
group writes -- a backstop over every module in it says so.

Closes F067
```

## Summary

One new read-only command, one skill, and a ledger format. Nothing in
`bin/cairn_lib/adr/` writes: the ledger is the skill's to write and
cairn's to read, which is what keeps the group's one property intact
while still giving the pass a memory.

The shape is the seam this repository already uses for friction —
`friction list` narrows, `workflow-retro` judges, a ledger marks what was
judged. Here `adr audit` narrows, `adr-audit` judges, `audit-ledger.yml`
remembers.

Where to look first: `bin/cairn_lib/adr/auditing.py` (the three record
types and what makes a verdict stale), `doc/adr/00-RULES.md` § *The
audit ledger* (the format, beside the record format), and
`skills/adr-audit.md` (what the pass may change, and what it may not).

## Changes

### New

| File | What it does now |
| --- | --- |
| `bin/cairn_lib/adr/auditing.py` | `Verdict`, `Pass`, `Ledger`, `Judged`, `Audit`; `record_hash`, `load_ledger`, `audit`. Frozen, and it reads only. An absent ledger is an empty one, not an error |
| `skills/adr-audit.md` | the pass: read everything before judging, separate contradiction from tension from metadata gap, propose before applying, write the ledger |
| `bin/tests/project/doc/adr/audit-ledger.yml` | the fixture's ledger — one current verdict, one gone stale, and a record no pass has read |

### Changed

| File | What changed |
| --- | --- |
| `bin/cairn_lib/adr/cli.py` | `_add_audit_command`, `_run_audit`, both renderings, and a summary wrapped at the width `rests-on` already used |
| `bin/cairn_lib/configuration.py` | `adr_audit_ledger`, beside `adr_schema`. Not a `cairn.yml` key, for the same reason the schema's is not |
| `bin/cairn` | the usage block names `adr audit` |
| `README.md` | `audit` is no longer the tree's planned half; the paragraph saying so now says what the tree is *for* |
| `doc/toolbox.md` | a section for the question and the command |
| `doc/reference/adr.md` | an `## adr audit` section: the output, the ledger, what "stale" means, and why there is no heuristic — with the measurement. "writes nothing … not a cache" becomes "**No command here writes**", which is the clause that survives |
| `doc/adr/00-RULES.md` | § *The audit ledger remembers what was judged for meaning* — the format, `at:` as the mechanism, and that a verdict names claims |
| `CLAUDE.md` | § Decisions names the command and the skill |
| `bin/tests/test_adr.py` | 24 new tests |

## Tests

```sh
python3 -m unittest discover -s bin/tests   # 388 tests, OK, nothing skipped
sh .githooks/pre-commit                     # exit 0
```

364 before, 388 now. `AuditTest` covers an absent ledger, a record read
and a record edited since, a verdict current and one gone stale, a
verdict naming a record the corpus lost, a dismissal expiring the same
way a finding does, the hash being over the file's bytes, principles
being audited beside decisions, the union across passes, and four
refusals of a malformed ledger. Nine more drive the command through the
top-level parser, and one backstop reads every module in the group for a
write.

The done gate, run:

```sh
bin/cairn adr check                            # "no findings", exit 0
bin/cairn adr audit                            # 3 records, no ledger, exit 0
bin/cairn adr audit --json | python3 -m json.tool   # parses
cd bin/tests/project && ../../cairn adr audit  # 1 current, 1 stale, 1 unread
cd <keepclone> && cairn adr audit              # 31 records, none read
grep -rnE "write_text|open\(.*'w|mkdir|\.touch\(" bin/cairn_lib/adr/   # nothing
grep -n "Everything but" README.md             # nothing
```

Every line of `adr audit`'s output is inside 80 columns, and a test
asserts it — a verdict's summary is prose of any length.

No Flutter and no Gradle: cairn is Python, and no application code is
touched.

## Documentation

Updated: `doc/adr/00-RULES.md`, `doc/reference/adr.md`, `doc/toolbox.md`,
`README.md`, `CLAUDE.md`, `bin/cairn`'s docstring, plus the new
`skills/adr-audit.md`.

Deliberately left alone:

```yaml
doc/design-notes/2026-08-17-agent-workflow.md:
  "Dated thinking. Its still_open list asks whether the audit converges
   cheaply enough to run often; that is answered by the first real
   pass, not by this task."
the records themselves:
  "The plan forbids editing one. Reading keepclone measured the
   command; changing a decision there is a different session."
doc/adr/README.md's index table:
  "F066's follow-up, still stale in six rows, still one paste."
```

No ADR came out of this. The decision with reach — cairn reads the
ledger, the skill writes it — is a harness decision, and the
harness/product split settled that those live in the tool's own rules
page. It is in `doc/adr/00-RULES.md`.

## Follow-up

**The first real pass has not been run.** The command is measured; the
*judging* is not, and its cost is the number `10-description.md` asks
for. It arrives in the first `cost:` block the skill writes, over
keepclone's 31 records — a session for the maintainer, not a done-gate
item here.

**A verdict is not validated against the schema.** `check` reads records
against `doc/adr/schema.yml`; the ledger is read against nothing but the
loader's own refusals — not a list, not a mapping, a hash that is a
string. A `kind` outside the four is accepted and printed. That is the
same trade `doc/friction/00-RULES.md` makes for its ledger ("nothing
here is validated by a schema; this page is the shape"), and it should
be revisited for both at once or for neither.

**`audit` will hand over 31 records on a corpus of 300.** The `scope`
field is where the answer goes when that day comes, and the unit being a
*set* of records rather than a pair is what keeps a narrower selection
from needing a migration. Nothing is built for it, deliberately.

**cairn's own corpus has nothing to audit.** Three principles, no
decisions, so `adr audit` here reports three records and no ledger. The
command is exercised against the fixture project and against keepclone.
That a cairn task's numbers have to come from another repository's
checkout is the one item left in this task's friction report.
