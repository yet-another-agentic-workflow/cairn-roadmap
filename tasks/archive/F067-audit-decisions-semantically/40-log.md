# Log

## 2026-08-19 — execution

**The path constant was written twice and one copy removed.**
`auditing.py` opened with a `LEDGER_FILE` beside `SCOPE_ALL`, which is
the same concept `Configuration` already owns for `schema.yml`. The
ledger's path is now `configuration.adr_audit_ledger` and the module
does not know the file's name. Two names for one concept is what makes
a rename miss one of them.

**The plan expected the fixture ledger to be too thin to be worth
much.** It is not: three records are enough for one current verdict, one
verdict gone stale, and one record no pass has read — every state the
command distinguishes. No fixture record was added.

**Two rendering defects the plan's gate would not have caught**, both
found by running the command rather than the suite: a verdict summary is
prose of any length and ran past 80 columns, and the count line said
"1 records". The summary now wraps at the width `rests-on` already uses,
and a test asserts every line of the output is inside 80 columns — the
column limit was previously a convention no check enforced for command
output.

**`doc/reference/adr.md` claimed the pre-commit hook runs `task check`
before `adr check`.** This repository's hook runs the two suites and
`adr check`, and no `task check` at all. Corrected in the same pass; it
was the second item in this task's friction report and is now removed
from it.

**No ADR came out of this.** The one decision with reach — that the
ledger is read by cairn and written by the skill, so the group keeps its
"no command writes" property — is a harness decision, and
`doc/design-notes/2026-08-18-harness-and-product-split.md` settled that
those live in the tool's own rules page rather than in `doc/adr/`. It is
in `doc/adr/00-RULES.md` beside the record format.
