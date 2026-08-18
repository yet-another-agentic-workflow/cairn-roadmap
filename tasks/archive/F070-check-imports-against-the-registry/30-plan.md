# Plan

## Analysis

### What exists

`bin/cairn_lib/arch/` is five modules and reads no import anywhere:

```text
model.py     Slice, Dependency, ApprovedException, Registry, Vocabulary,
             Trap, TrapFormat, Architecture. Architecture.owning(path,
             registry) gives the deepest owner of one file.
loading.py   both schemas -> registries, slices, traps
traps.py     the markdown walk
checking.py  eight rule groups; check(architecture, tracked) ->
             tuple[Finding, ...]; Finding(path, rule, message), one
             severity, __str__ is "path: message"
cli.py       _run_check, _print_findings, EXIT_FINDINGS = 2
```

Three pieces are reused rather than rebuilt:

- `adr/globs.matches(glob, path)` — the one segment-aware matcher, already
  shared by `owns`, `binds` and `via`.
- `checking._resolve` / `_class_files` / `_declares` — a `via` is already
  resolved as a path glob or as a fully qualified class, and the class half
  handles Kotlin's several-classes-per-file (`RegistrationPolicy` lives in
  `RegistrationProperties.kt`).
- `Registry.source_roots` / `test_roots` — `may_depend_on` governs the
  first only, and the schema says why.

### What the code actually looks like

Measured over `git ls-files`; these are the facts the scanner has to hold:

```yaml
dart:
  relative imports:  517 under frontend/lib — the dominant form
  package imports:     3 under frontend/lib (`package:keepclone/...`),
                       many more under frontend/test
  exports:             none
  deferred/conditional: none
  part / part of:      only into `lib/_gen/**`, which each slice owns and
                       which git does not track — never a crossing
kotlin:
  com.keepclone imports: 46 under src/main, 13 of them cross-slice
  wildcard imports:      none
  inline FQ references:  only inside KDoc — `account/KeyMaterial.kt` names
                         `...sync.Snapshot`, `server/ApiVersionFilter.kt`
                         names `...auth.DeviceTokenAuthFilter`. Anchoring
                         on `^import ` is what stops those becoming two
                         invented edges.
```

`package:keepclone/x` resolves to `frontend/lib/x`. The prefix is derived,
not hardcoded: a source root whose last segment is `lib` with a
`pubspec.yaml` beside it contributes `package:<pubspec name>/` → `<root>/`.

`bin/cairn arch check` currently runs in 0.22 s. The prototype scan of
~250 Dart and ~50 Kotlin files added well under a second.

## Implementation Strategy

**One scanner, two readers.** `imports.py` produces the crossings;
`checking.py` turns them into findings and `cli.py` renders them as usage.
`arch usage` must not grow a second scan — that is how two answers about
one repository start to disagree.

**One port resolver.** Extract `_resolve` / `_class_files` / `_declares`
out of `checking.py` into `arch/ports.py` and have both callers use it, for
the reason the group already reuses `adr/globs.py` rather than carrying a
second matcher.

**Language follows the file extension**, not a registry field: `.dart`
takes the Dart rules, `.kt` the Kotlin ones. A third component in either
language is then one `registries:` block and no code change — which is the
property the schema already claims for itself.

**Severity, not a second command.** `Finding` gains `severity`, defaulting
to error. `check()` returns everything; `cli.py` computes the exit code
from the errors alone, so a notice prints at the commit that caused it and
refuses nothing.

Two rule groups are added:

```text
imports   an import the registry does not permit                  error
unused    an approved_exceptions entry no import matches          error
          a `via` or an edge no import uses                       notice
```

A `via` is used at **one** matching import. An edge is used when any of its
`via`s is, so "unused edge" is the case where all of them are — the two
rules nest and one finding is emitted, on the edge.

### Shapes rejected

| Rejected | Why |
|---|---|
| A baseline file of today's violations | There are none. The file would be an empty second mechanism beside `approved_exceptions`, which already records exactly this per import, with a reason and an end condition |
| Repairing the two exceptions here | Meta-only task; both repairs touch `frontend/lib` and each is a design decision of its own (move `Session` to `auth/domain/`, publish a device-preference read) |
| Unused `via`s as errors | Several `via`s sit at exactly one import, so removing one line would fail a commit for over-permission, which is not a defect |
| A `--unused` flag instead of notices | A smell nobody runs the flag for is a smell nobody sees |
| `arch check --counts` instead of `arch usage` | A check that prints non-findings blurs what it is for; "how expensive is it to forbid this port?" is a different question and earns its own row |
| Extending `may_depend_on` to the test roots | Would legalise ~11 fixture reach-throughs; the schema states the exemption and F068 decided it |
| A `language:` or `package:` field on `registries:` | Both derive — from the extension, and from the `pubspec.yaml` beside a `lib` root |

## Files to Modify

| File | Why |
|---|---|
| `bin/cairn_lib/arch/imports.py` *(new)* | the scan: read tracked source files under each registry's `source_roots`, extract imports, resolve to a repo-relative path, attribute source and target slice |
| `bin/cairn_lib/arch/ports.py` *(new)* | the one port resolver, moved out of `checking.py` and called by both |
| `bin/cairn_lib/arch/model.py` | `Crossing` — file, line, source slice, target slice, what was written, what it resolved to — beside the other records |
| `bin/cairn_lib/arch/checking.py` | `Finding.severity`; `_import_rules` and `_unused_rules`; `_resolve` delegates to `ports.py`; the docstring stops saying nothing here reads an import |
| `bin/cairn_lib/arch/cli.py` | exit code from errors only, notice rendering in text and JSON, the `usage` subcommand with `--json`, docstrings |
| `bin/tests/test_arch.py` | a fixture per new rule — permitted, forbidden, excepted, stale exception, unused `via`, unused edge — plus backstops over this repository: no findings, no notices, every edge and `via` used |
| `bin/doc/arch.md` | the two groups in the table, the severity split, `arch usage`, the structure list; the "reads no imports" paragraph is replaced by what it does read and what it still cannot see |
| `doc/toolbox.md` | the `arch check` row loses its last paragraph; a `bin/cairn arch usage` row is added — `test_toolbox.py` fails without it |
| `doc/architecture/slices/schema.yml` | the `rejected: imports:` block becomes the rule: what is compared, the error/notice line, and the decision that the check started clean with `approved_exceptions` as the only baseline |
| `doc/architecture/slices/README.md` | "which is what `F070` will do with them" becomes what it does |
| `frontend/doc/slices/README.md` | the two-exceptions paragraph states the decision instead of deferring |
| `backend/doc/slices/README.md` | "What this registry cannot see" gains the KDoc-reference limit beside the raw-SQL one |
| `frontend/doc/slices/notes/meta.yml` | the exception's `why` stops saying `F070` decides |
| `frontend/doc/slices/sync/meta.yml` | same |
| `backend/doc/slices/sync/sync.md` | "`F070`'s import scan will not find it either" names the command |
| `bin/doc/context.md` | both "that comparison is `F070`" paragraphs name `arch check` and `arch usage` |

## Task Checklist

1. Extract `ports.py` from `checking.py` with no behaviour change; the
   existing `ports` tests pass untouched.
2. Add `Crossing` to `model.py`.
3. Write `imports.py`: per registry, per tracked source file under
   `source_roots`, extract and resolve imports into crossings. Dart —
   `^\s*import\s+'…'`, relative against the file's directory, `package:`
   against the derived prefix, `dart:` and third-party skipped. Kotlin —
   `^import\s+…`, `com.keepclone…` only, resolved through `ports.py`.
4. Add `severity` to `Finding`; keep `__str__` for errors byte-identical and
   mark a notice.
5. Add the `imports` rule: a crossing whose target slice differs from the
   source, with no `may_depend_on` entry whose `via` matches, and no
   `approved_exceptions` entry covering it.
6. Add the `unused` rules: a stale exception (error), an unused `via`, an
   unused edge (notice).
7. `cli.py` — exit from errors only; JSON gains `severity`.
8. Add `arch usage` and `--json`: per registry, slice, edge and `via`, the
   count and the files that import through it.
9. Tests: the fixtures, then the backstops over this repository.
10. Run the check and the usage command over this repository; both must be
    clean and the numbers must match the description's Evidence block.
11. Update the documentation in the table above, in the same pass.
12. `grep -rn "F070"` outside the task directory returns nothing.

## Boundaries

- **Do not touch `frontend/lib/**` or `backend/src/**`.** F070 is meta-only.
  The two approved exceptions are the decided baseline, not a repair list;
  repairing either is separate work with its own design decision.
- **Do not add a baseline file, a cache or an index.** The `arch` group is
  read-only and its module docstring says so. Nothing here writes.
- **Do not change `EXIT_FINDINGS = 2`, the `no findings` line, or the text
  of any existing finding.** The hook and `test_arch.py` both depend on
  them, and a reworded message is a diff nobody can review.
- **Do not extend `may_depend_on` to the test roots.** Ownership covers
  them; the dependency rule does not, and the schema states why.
- **Do not touch `traps.py` or the trap rules.** D012 owns that format.
- **Do not read untracked files.** `frontend/lib/_gen/**` is ignored and
  rebuilt; every rule in this group joins against `git ls-files`.
- **Do not match `import` anywhere but at the start of a line.** The KDoc
  references in `account/KeyMaterial.kt` and `server/ApiVersionFilter.kt`
  would invent an `account → sync` and a `server → auth` edge.
- **Do not let a `via` count as used only when everything under it is
  imported.** One matching import is use; the port is a surface.
- **Do not soften the new rules if they fail a commit.** A cross-slice
  import the registry does not permit is meant to fail; the fix is a
  `may_depend_on` entry with a `why`, or an exception argued for.

## Definition of done

```sh
python3 -m unittest discover -s bin/tests    # all green
bin/cairn arch check                         # "no findings", exit 0
bin/cairn arch check --json                  # valid JSON, with severity
bin/cairn arch usage                         # 34 edges, 55 vias, none at 0
bin/cairn arch usage --json                  # valid JSON
time bin/cairn arch check                    # well under a second

# nothing outside the task directory still defers to this task
grep -rn "F070" bin/ doc/ frontend/doc/ backend/doc/ \
  | grep -v roadmap/tasks
```

Plus one negative check the fixtures own rather than the repository: a
fixture slice importing across a boundary it does not declare produces one
`imports` finding and exit `2`, and the same import listed as an
`approved_exception` produces none.

## Risks

| Risk | What would show it |
|---|---|
| A Dart `import` at the start of a line inside a raw string is read as an import | The backstop: `arch check` over this repository must stay at zero findings |
| Extracting the port resolver changes `ports` behaviour | The existing `ports` fixtures must pass with no edit; do the extraction as its own step |
| `arch usage` and `arch check` disagree | One scanner, called by both; the backstop asserts every declared edge and `via` is used, which is the same data the notices read |
| Severity changes the JSON shape for a consumer | Nothing consumes it today — `grep -rn "arch check --json"` before and after |
| The stricter hook blocks unrelated work | Intended, and there are no violations today. A legitimate new edge is one `may_depend_on` entry with a `why` |
| The `package:` prefix derivation misses a component | Only one Dart package exists; a source root ending in `lib` with no `pubspec.yaml` beside it must be skipped, not guessed at |
