# Plan

## Analysis

The `adr` group is six modules of concern behind one `cli.py`
(`bin/cairn_lib/adr/`). Every command loads one corpus through
`_load(arguments)` and renders text or `--json`; `graph.py`, `claims.py`
and `checking.py` each own their own result types rather than pushing
them into `model.py`. A seventh module follows that shape.

What already holds, and was verified rather than assumed:

```yaml
loading.py:
  DECISION_FILES:  "[0-9][0-9][0-9][0-9]-*.md"
  PRINCIPLE_FILES: "P[0-9][0-9][0-9]-*.md"
  # a .yml in doc/adr/ is invisible to the loader, so the ledger can sit
  # beside schema.yml without becoming an Unreadable finding

configuration.py:
  ADR_SCHEMA_FILE = "schema.yml"       # resolved as configuration.adr / name
  # the ledger resolves the same way: one property, no new cairn.yml key

model.py:
  Record.frontmatter_text, Record.body   # both kept; the hash has its input
```

The corpus this is about is **not in this repository**. cairn's own
`doc/adr/` holds no decisions — three principles and the two schemas. The
real corpus is keepclone's 31 decisions, and `bin/tests/project/` is the
fixture. Both are reachable, and the plan uses each for what it is for.

`doc/reference/adr.md` currently claims the group "writes nothing — not a
record, not the index, **not a cache**". The ledger is a cache of
verdicts. The clause that survives is *no command in this group writes*;
the page says so instead.

## Implementation Strategy

Split at the seam the friction inbox already uses — `friction list`
narrows, `workflow-retro` judges, a ledger marks what was judged. Here:
`adr audit` narrows, `adr-audit` judges, `audit-ledger.yml` remembers.

The ledger holds two lists:

```yaml
# doc/adr/audit-ledger.yml
passes:
  - date:    2026-08-19
    scope:   all              # which selection this pass read
    read:                     # record id -> content hash at read time
      ADR-0001: 3f9a1c2b7d40
    cost:
      records:    31
      wall_clock: 4m10s

verdicts:
  - id:      V001
    kind:    contradiction    # contradiction | tension | dismissed | metadata
    records: [ADR-0009, ADR-0023]
    claims:  [ADR-0009#r2, ADR-0023#r1]
    summary: one forbids plaintext on disk, the other requires an index
    judged:  2026-08-19
    at:                       # the hash each named record had when judged
      ADR-0009: 3f9a1c2b7d40
      ADR-0023: 88e0d1447aac
```

`at:` is the whole mechanism. A verdict is **current** while every hash in
it equals the record's hash now, and **stale** the moment one differs. A
record is **unread** when the newest pass's `read:` does not carry it, or
carries a different hash. Nothing else is derived and nothing is stored
twice.

The hash is `sha256` over the record file's bytes, first 12 hex — from
`hashlib`, so no dependency moves. Whole-file rather than
semantic: reformatting a record re-opens its verdicts, which is the cheap
direction to be wrong in.

`scope: all` is the only value the tool writes today. The field exists so
that a future heuristic has somewhere to say what it selected, and so a
ledger written under one scope is readable under the next. **Do not build
the heuristic** — the measurement in `10-description.md` is why.

Shapes rejected on the way:

```yaml
a command that calls a model:
  a fourth dependency, a key and money spent by a command. CLAUDE.md:
  a command that needs judgement is the wrong command

pair verdicts keyed by a pair hash:
  the original sketch. A verdict over a *set* of records subsumes it —
  a pair is a set of two — and today's set is the whole corpus

a dated prose note per pass:
  loses the mechanical staleness answer, which is the half a command can
  give and a reader cannot

a second schema file for the ledger:
  doc/friction/00-RULES.md is the precedent: the rules page beside the
  records carries the shape. doc/adr/00-RULES.md does the same

adr check reading the ledger:
  an unjudged corpus is not a broken graph, and the hook would then fail
  a commit for a record nobody has argued about yet
```

## Files to Modify

### New

| File | Why |
| --- | --- |
| `bin/cairn_lib/adr/auditing.py` | `Verdict`, `Pass`, `Ledger`, `Audit`; the loader for the ledger, the hash, and current/stale/unread. Frozen, and it reads only |
| `skills/adr-audit.md` | the pass — what to read, how to judge, what it may change, what it writes |
| `bin/tests/project/doc/adr/audit-ledger.yml` | the fixture's ledger, so a command run there answers something |

### Changed

| File | Why |
| --- | --- |
| `bin/cairn_lib/adr/cli.py` | `_add_audit_command`, `_run_audit`, both renderings; the module docstring says six commands, not five |
| `bin/cairn_lib/configuration.py` | an `adr_audit_ledger` property beside `adr_schema` — same pattern, no new `cairn.yml` key |
| `bin/cairn` | the usage block gains `bin/cairn adr audit [--json]` |
| `README.md` | the command tree: `audit` moves from planned to shipped, and the paragraph saying "everything but `adr audit` exists today" goes with it |
| `doc/toolbox.md` | a section for the question and a row for the command |
| `doc/reference/adr.md` | an `## adr audit` section; the command table gains a row; the "not a cache" clause is amended to "no command here writes"; the Structure tree gains `auditing.py` |
| `doc/adr/00-RULES.md` | the ledger's shape, and the rule that a verdict names claims rather than records |
| `CLAUDE.md` | § Decisions names the command and the skill |
| `bin/tests/test_adr.py` | the new tests |

## Task Checklist

1. `auditing.py`: the three frozen types, `record_hash`, `load_ledger`,
   and `audit(corpus, ledger)` returning current, stale and unread. A
   ledger file that is absent is an empty ledger, not an error — a
   repository that has never run a pass is the normal first case.
2. `configuration.py`: `adr_audit_ledger`, one property, one docstring
   line.
3. `cli.py`: the parser, the handler, the text rendering inside 80
   columns, and `--json`. Exit `0` always: "nothing has been judged" is an
   answer, not a finding. `EXIT_FINDINGS` stays `check`'s alone.
4. Tests, driven through the top-level parser: an absent ledger, a
   current verdict, a verdict gone stale because one named record changed,
   a record no pass has read, a verdict naming a record that no longer
   exists, both renderings, and a backstop that the group still writes
   nothing.
5. The fixture ledger, and a run in `bin/tests/project/` to see it answer.
6. `skills/adr-audit.md`.
7. The documentation, all of it, in this same pass.
8. Run the done gate.

## Boundaries

- **Nothing in `bin/cairn_lib/adr/` writes.** cairn reads the ledger; the
  skill writes it. This is the property the group is worth having, it is
  stated in its reference page, and the done gate greps for it.
- **Do not touch `checking.py`.** The ledger is not a `check` rule and
  must not reach `.githooks/pre-commit`; see the rejected shapes.
- **Do not touch `loading.py`'s two file globs.** They already exclude
  the ledger, and widening them would pull `schema.yml` in too.
- **Do not build the suspect-pair heuristic.** `scope: all`, and the
  field is the only trace of the future one.
- **Do not edit a single record** — not in `doc/adr/`, not in
  `doc/principles/`, and not in keepclone. Reading keepclone is how the
  command is measured; changing a decision there is a different session
  with a different owner.
- **Do not run the judging pass as part of this task.** Shipping the
  command, the skill and the ledger format is the work. The first real
  pass over keepclone is the maintainer's session, and it is what writes
  the first `cost:` block.
- **No new dependency.** `hashlib` and `yaml`, both already in.
- **`audit` does not call the roadmap provider.** `graph` is the only
  command that starts a second process, deliberately.

## Definition of done

```sh
python3 -m unittest discover -s bin/tests               # all green, nothing skipped
bin/cairn adr check                                     # "no findings", exit 0
sh .githooks/pre-commit                                 # exit 0 on a clean tree

bin/cairn adr audit                                     # 0 decisions here; says so, exit 0
bin/cairn adr audit --json | python3 -m json.tool >/dev/null   # parses

cd bin/tests/project && ../../cairn adr audit           # the fixture's ledger, one stale verdict
cd {keepclone}/keepclone && cairn adr audit     # 31 records, none read by any pass

# the group still writes nothing
grep -rnE "write_text|open\(.*['\"]w|mkdir|Path\(.*\)\.touch" bin/cairn_lib/adr/   # returns nothing

# every page that names the group names the command
grep -n "adr audit" README.md doc/toolbox.md doc/reference/adr.md CLAUDE.md bin/cairn

# and the README no longer promises it as unbuilt
grep -n "Everything but" README.md                      # returns nothing
```

No Flutter and no Gradle: cairn is Python, and no application code is
touched.

## Risks

| Risk | What would show it |
| --- | --- |
| Whole-file hashing re-opens verdicts on a reformat | a pass that reports everything stale after a whitespace-only commit. Accepted: cheap to re-judge, and the other direction is a verdict that is silently wrong |
| ~55k tokens of prose makes the pass slow and dear on keepclone | the first `cost:` block. That block is the acceptance criterion that turns this from a feeling into a number, and it is the trigger for the heuristic |
| The skill writes a wrong `binds` glob and `adr for` under-returns | `adr check`'s `paths` rule already refuses a glob matching no tracked file, and every edit is approved first. The glob that matches the *wrong* file is the residual, and it is why prose stays out of scope |
| A verdict names a record that has since been deleted | tested; `audit` reports it as stale with the record named, rather than raising |
| The fixture project has two decisions, so the fixture ledger is thin | the real exercise is keepclone, and the done gate runs there |
