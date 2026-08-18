# Log

## The anchor is stricter than the plan sketched

The checklist wrote the Dart pattern as `^\s*import\s+'…'`, but the
Boundaries say "do not match `import` anywhere but at the start of a
line" and the Risks name a raw string holding an indented import. Both
patterns are therefore `^import`, with no leading whitespace allowed.
Measured first: no indented import and no `export` exists under
`frontend/lib` or `backend/src/main`, so nothing is lost and the raw
string risk is closed rather than mitigated.

## The join lives in `ports.py`, not in `checking.py`

The plan put the resolver in `ports.py`, both rule groups in
`checking.py`, and the usage rendering in `cli.py`. That leaves the
question "which declared port covers this crossing?" with no home:
`checking.py` needs it for both new rules, and `arch usage` needs the
same answer to count. Writing it twice is the failure the plan's "one
scanner" note is about, one level up from the scan.

So `ports.py` carries `Port` and `Surface` as well as `resolve`, and the
covering join is asked of a `Surface` by both readers. `checking.py`
holds only the rules, and `cli.py` only the tally and its two
renderings.

## The new rules broke five existing fixtures, and two of them were the rule's fault

Adding the `unused` group made every fixture that declares an edge but
writes no source file report a notice, which is technically true and
useless. Two of those were the rule being wrong rather than the fixture:

- **A port that names nothing is left to `ports`.** It already reports
  "names nothing that exists", and reporting it again as unused is one
  broken line counted twice — the principle `_entry_fields` already
  states about a missing port.
- **An edge whose `via` list is empty is left to `fields`.** Same
  reason.

The remaining fixtures gained the import they claim. That is better
coverage than they had: a `via` the target owns is now exercised by a
file that actually goes through it.

## Kotlin needed no package constant

The first draft filtered Kotlin imports on a `com.keepclone.` prefix.
It is not needed: a third-party import resolves against the tracked
files under the package its name spells, and nothing in this repository
sits under `org/springframework/…`, so it resolves to nothing and is not
a crossing. Dropping the constant is what keeps the claim "a third
component is one `registries:` block and no code change" true — a
package prefix in code would have been a second thing to edit.

A wildcard import (`com.a.*`) is read as its package rather than skipped.
None exists here; without it a legal Kotlin import would silently resolve
to nothing, which is the one silent skip the acceptance criteria names.

## The done gate's grep cannot return nothing

`grep -rn "F070" bin/ doc/ frontend/doc/ backend/doc/ | grep -v
roadmap/tasks` still returns three lines, and none of them is a
deferral:

```text
bin/tests/test_adr.py             a fixture task id in an unrelated test
doc/design-notes/…-agent-workflow the chronology of tasks the note produced
doc/roadmap/milestones/…/meta.yml the milestone's task list, which must keep it
```

Every deferral — the eight paragraphs and fields that said `F070` would
decide something — is gone. The gate's filter would have to exclude
`doc/roadmap/` and the design notes to read as written, and a task whose
id sits in a milestone can never satisfy it literally.
