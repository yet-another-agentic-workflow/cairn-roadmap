# Result

Branch `chore/T026-python-311-through-uv`, cut from main at 12a5c7b.
tip: `0d28217`, the lead's rework-2 commit on 57dbf4f (the lead's rework commit on
536c722, itself the lead's commit on 12a5c7b).

## Commit

Three commits. The second rework, on top:

```text
fix(meta): tell a usage mistake's 2 from an answer, and pin the check

The Exit codes sentences said a 2 with an error: line is uv's, but a
usage mistake exits 2 with one too, after a usage: line. They now say
a stderr line beginning error: is uv's, and name the usage mistake.

LauncherFloorTest let the floor check move below the library import,
which succeeds on the suite's 3.11; the below-floor run now blocks the
import, as an old interpreter would. The worktree hook test ran the
launcher on sys.executable and errored on 3.10; it runs the launcher,
as a project's hook does. The refusal now names UV_PYTHON, which is
how bin/cairn itself lands below the floor.

Second rework of T026.
```

`57dbf4f`, the first rework, beneath it:

```text
fix(meta): refuse a python below 3.11, and tell uv's 2 from an answer

UV_PYTHON naming 3.10 made uv only warn, which --quiet hid, and both
tools ran on 3.10; so did python3 bin/cairn. Each launcher now refuses
an interpreter below 3.11 with exit 1, naming the floor and the Python
it found, and a test runs the real launcher below and at the declared
floor so the check and the metadata cannot drift.

uv returns 2 for its own failures, the code the tools keep for an
answer. Every Exit codes section now says a 2 from uv comes with an
error: line, which the tools print only with 1. The README quotes what
the pre-commit hook prints without uv, and guard.md's table names a
state the hook can reach.

Rework of T026.
```

And `536c722`, beneath it:

```text
chore(meta): run cairn and roady on python 3.11 through uv

Both launchers ran on whatever python3 the PATH named, here 3.10,
which has no tomllib for F079. They now carry uv's inline script
metadata, requires-python >=3.11 and pyyaml, and leave the machine's
python3 alone. The suites and the pre-commit hook run on the 3.11
floor, and each suite fails by name below the floor its launcher
declares. The guard hook maps uv's exit 2 to 1 and runs offline, so a
uv failure no longer refuses every Bash call. The docs name uv and git.

Closes T026
```

## Steps the lead's brief took over

```yaml
status: not set to in-progress or review by the executor
roady_task_review: not run; the lead commits 40-log.md and 50-result.md
commit: >
  not made, in any round. The tracked pre-commit hook fails in a
  .claude/worktrees/ worktree on cairn's ThisRepositoryTest, so each
  change was left staged on the task branch for the lead to commit. The
  messages are above and in the session scratchpads as
  T026-commit-message.txt, T026-rework-commit-message.txt and
  T026-rework2-commit-message.txt
launcher_boundary: >
  the lead relaxed "line 1 and the metadata only" for the floor check
  (rework item 2)
veto_table: the lead accepted all nine defaults; row 7 (keepclone's own
  copy of the hook) is held for the maintainer, and keepclone is untouched
```

## Summary

Both launchers start with the maintainer's header, `#!/usr/bin/env -S
uv run --script --quiet` and a `# /// script` block declaring
`requires-python = ">=3.11"` and `dependencies = ["pyyaml"]`, and refuse
an interpreter below 3.11 before importing anything of their own: uv
only warns when `UV_PYTHON` names an older one, `--quiet` hides that,
and `python3 bin/cairn` never reads the metadata. Everything that runs
a tool keeps its path, and what changes is the interpreter behind it.

The guard hook is `UV_OFFLINE=1 cairn guard bash || exit 1`, because uv
reports its own failures with 2, Claude Code reads 2 as a refusal, and
an unreachable index held each call for seconds. The suites run as `uv
run --python 3.11 --with pyyaml -m unittest discover -s bin/tests` in
every place that names them, the pre-commit hook included. A new test
in each suite reads the floor out of its launcher and fails below it,
so running a suite on the wrong interpreter fails with a message naming
the floor instead of passing quietly; two more run the real launcher
just below and at that floor, which keeps the launcher's check and its
metadata in step.

uv returns `2` for its own failures, the code both tools keep for an
answer. Every Exit codes section and both launcher docstrings say how to
tell them apart: a `2` from uv comes with a stderr line beginning
`error:`, which the tools print only with `1`, and a usage mistake exits
`2` too, after a `usage:` line.

Where to look: `doc/reference/guard.md`, which is rewritten, and the two
`test_interpreter.py`.

## Changes

| File | Now |
| ---- | --- |
| `bin/cairn`, `roady/bin/roady` | Line 1 and the metadata block; a check refusing Python below 3.11 with exit 1 and a one-line message naming `UV_PYTHON` as the likely cause, before the library import; the Exit codes docstring names the launcher's own failures and the usage mistake. |
| `hooks/hooks.json` | Row 2's command. |
| `.githooks/pre-commit` | Both suites through uv on 3.11, with a header saying why and that uv must be on the client's PATH. roady's suite is run as `cd roady` … `cd ..` so the command stays one grep-able line within 80 columns. |
| `bin/tests/test_interpreter.py`, `roady/bin/tests/test_interpreter.py` | Floor tests (row 4): the floor comes from the launcher's `requires-python` through a line match, which works on the interpreters it refuses. `LauncherFloorTest` runs the real launcher with `sys.version_info` set one minor below and at that floor: refused with the exact message and exit 1, and `--help` at the floor. Below the floor the library's import is blocked, as on a real old interpreter, so a check moved after the import fails the test. The launcher's floor is a literal, kept in step by these tests rather than by parsing its own file on every call. |
| `roady/bin/tests/test_worktrees.py` | The pre-commit hook in the nested-worktree test runs the launcher itself, through uv, instead of `sys.executable bin/roady`, which errored on 3.10. |
| `bin/cairn_lib/documents.py`, `roady/bin/roady_lib/documents.py` | The install hint now says to run the launcher itself, not `python3 bin/…` (row 5). |
| `CLAUDE.md` | Commands block on the new command plus a warning against a bare `python3`; the dependency bullet (row 9). |
| `roady/CLAUDE.md` | `## Tests` (row 8). |
| `README.md`, `roady/README.md` | Installation: uv and git, what uv buys, what it costs (PATH of git clients, quoting what the hook prints, ~5 ms a call, one environment per launcher path, first run needs network), and that the launcher refuses Python below 3.11. Exit codes: the launcher's own failures, and a usage mistake's `2`. Tests block. cairn's README adds why the floor is on the floor. |
| `doc/toolbox.md`, `roady/doc/toolbox.md` | The "needs" sentence. |
| `doc/reference/guard.md` | "Turning it on" describes the plugin's hook. A new subsection, "uv's own errors exit 2, which Claude Code reads as a refusal", covers both clauses and every failure state the hook can reach — `UV_PYTHON` below the floor, a new launcher path on a warm cache — with no `trap:` block (row 6). Also changed: the needs sentence, "To turn it off" (disable the plugin), the harness-contract sentence `\|\| exit 1` made false, and the Tests block. |
| `doc/reference/{adr,arch,context}.md`, `roady/doc/reference/{roadmap,task}.md` | Tests block; one sentence at each exit-code passage telling uv's `2` and a usage mistake's from the command's. |
| `doc/reference/friction.md` | Tests block only. |

## Tests

Run from the nested worktree unless the line says otherwise.

```yaml
suites_on_3.11:
  cairn: 450 run, 1 failure — ThisRepositoryTest (allowed, T025 item 8)
  roady: 568 run, OK
suites_on_/usr/bin/python3_3.10.12:
  cairn: 450 run, 2 failures — ThisRepositoryTest, and the floor test
    "this suite runs on Python 3.11 or later, the floor bin/cairn
    declares; this is 3.10.12"
  roady: >
    568 run, 1 failure — the floor test, naming 3.11 and bin/roady.
    (Rework 1 also had test_worktrees' hook test erroring here, its
    hook running `sys.executable bin/roady`; the hook now runs the
    launcher, and test_worktrees is 12/12 OK on 3.11 and on 3.10)
launcher_on_3.10:
  /usr/bin/python3 bin/cairn --help: >
    "cairn needs Python 3.11 or later, this is 3.10.12; run bin/cairn
    itself, which starts it through uv, or, if you did, check
    UV_PYTHON", exit 1 (before round 1: usage, exit 0)
  /usr/bin/python3 roady/bin/roady --help: the same for roady, exit 1
  UV_PYTHON=3.10 bin/cairn adr check: the refusal, exit 1 (before: ran
    on 3.10, "no findings", exit 0)
  UV_PYTHON=3.10 roady/bin/roady roadmap next: the refusal, exit 1
  UV_PYTHON=/usr/bin/python3 bin/cairn --help, the same for roady: the
    refusal naming UV_PYTHON, exit 1 (rework 2)
usage_mistakes: >
  bin/cairn adr chek, adr check --bogus, arch check --bogus, context
  with no path; roady/bin/roady roadmap nxt, roadmap next --bogus, task
  check --bogus, task accept with no id: "usage: …", then "<prog>:
  error: …", exit 2 each. Only uv's line and cli.py's (exit 1) begin
  with error:
pre_commit_by_hand:
  nested_worktree: exit 1 at cairn's suite on ThisRepositoryTest only
  without_uv: >
    "env: 'uv': No such file or directory" (‘uv’ under a UTF-8 locale),
    exit 1
  main_checkout_layout: >
    round 0's tree only (git archive, git init-ed, ../roadmap linked):
    448 OK, 566 OK, "no findings", exit 0. Not re-run on the rework:
    the isolation guard refuses `env -C <dir> sh`; its lines ran apart
    (both suites above, `bin/cairn adr check` "no findings")
grep_old_strings: nothing
grep_new_command: >
  .githooks/pre-commit:2, CLAUDE.md:2, README.md, roady/CLAUDE.md,
  roady/README.md, and the 7 reference pages, 1 each
head_of_launchers: the maintainer's header, twice
PATH=/usr/bin:/bin launcher --help: >
  "/usr/bin/env: 'uv': No such file or directory", exit 127, both
  (baseline 0)
symlinks_in_scratch: cairn adr check "no findings", roady skills list
  the five skills
nested_worktree_direct: same, and roady task path T026 finds the store
system_only_probe: >
  UV_PYTHON_PREFERENCE=only-system bin/cairn: "No interpreter found for
  Python >=3.11", exit 2. The launcher does not fall back to 3.10
uv_exit_codes_probed: >
  no interpreter: "error: No interpreter found …", 2. Cold cache,
  index on a closed port: "error: Request failed after 3 retries", 2.
  Cold cache offline: "× No solution found …", 1. Every 2 came with an
  error: line; cairn and roady print error: only with 1
hook_deny_payload: the deny object, exit 0; pass payload silent, exit 0
hook_no_python_3_11: >
  (fresh launcher path, empty managed install dir) "No interpreter
  found", exit 1, 0.05 s
hook_UV_PYTHON_3.10: the launcher's refusal on stderr, exit 1, 0.05 s
hook_cold_cache: "pyyaml was not found in the cache", exit 1, 0.08 s
hook_uv_missing: env's error, exit 1
hook_cairn_not_installed: silent, exit 0
hook_new_launcher_path_warm_cache: answers offline, 0.14 s
hook_string_in_hooks.json: 1
machine: >
  /usr/bin/python3 3.10.12, python3 → /usr/bin/python3, both
  ~/.local/bin links → the main checkout, uv's installs unchanged
timing_median_of_30_x3_rounds_pass_payload:
  round_0:
    baseline_today_via_~/.local/bin: 93.2 / 92.9 / 91.9 ms
    new_hook_via_scratch_symlinks: 97.4 / 97.5 / 97.4 ms (first),
      96.7 / 98.2 / 98.7 ms (final tree)
    today_re-timed_at_the_end: 92.6 / 94.1 / 93.3 ms
    cost: about +5 ms, budget 15
  rework, 31 runs, 536c722's launcher / the reworked one, interleaved:
    noise_with_both_identical: 109.0/107.7, 115.8/111.2, 109.0/111.6
    with_the_floor_check: 106.8/100.4, 98.6/98.7, 111.3/106.7
    cost: none measurable
```

Mutations. Through rework 1 each ran on a scratch copy or a scratch
hooks file, never on the worktree; rework 2's last three ran on the
worktree, with each file copied to the scratchpad first and back after:

| Mutation | Expected | Seen |
| --- | --- | --- |
| hook without `\|\| exit 1`, no Python 3.11 | exit 2 (blocks) | exit 2 |
| today's hook string, no Python 3.11 | exit 2 | exit 2 |
| hook without `UV_OFFLINE=1`, cold cache, index on a closed port | held, then 1 | 8.04 s, exit 1 (with it: 0.06 s) |
| `below_floor` never refuses, both suites | both refusal tests fail, not error | both FAIL "unexpectedly None", each suite |
| the launcher's check removed (`if False:`), each launcher | refusal test fails | `1 != 0`, each suite |
| the check stricter, `< (3, 12)`, each launcher | at-floor test fails | `0 != 1`, the refusal naming 3.11.0, each suite |
| metadata raised to `>=3.12`, check left at 3.11, each launcher | refusal test fails on its own | `1 != 0`, beside the suite floor test, each suite |
| the refusal message names 3.10 as the floor, each launcher | refusal test fails | message diff, each suite |
| `declared_floor` returns a fixed 3.11 | launcher test catches it | `(3, 12) != (3, 11)` |
| cairn's launcher raised to `>=3.12`, suite on 3.11 | live test fails naming 3.12 | fails: "Python 3.12 or later … this is 3.11.16" |
| the same on roady's launcher | same | same, naming bin/roady |
| pre-commit back on bare `python3` (main-checkout layout) | fails on the floor test | exit 1, the floor test naming 3.11 |
| L4: the floor check moved below the library import, each launcher, suite on 3.11 | refusal test fails | message != traceback (import halted), each suite; survived before rework 2 |
| H: the hook test back on `sys.executable bin/roady`, suite on 3.10 | the hook test errors | ERROR, "a commit through a hook running check lands"; 12/12 OK without it |
| M: the `UV_PYTHON` clause dropped from the refusal, each launcher | refusal test fails | message diff, each suite |

Not repeated: the network-reachable cold-cache case, which would
download into a scratch cache and proves nothing the offline lines
don't.

## Documentation

Updated: every place named in the plan's Files to Modify. guard.md also
changed its harness-contract sentence and "To turn it off", because both
became false, and "uv reports its own failures with `2`", which the
offline resolver failure (exit 1) made too broad. Both READMEs no longer
say a launcher run as `python3 bin/…` "runs on whatever `python3` is".
Two guard.md tables and the hooks.json line go over 80 columns, as
guard.md's existing tables already did. Left alone:
roady/README.md's paragraph under Tests (F078's), skills, WORKFLOW.md
and the design notes, none of which name the interpreter.

## Follow-up

- **keepclone's `.claude/settings.json`** still carries today's hook
  string beside the enabled plugin (row 7, held for the maintainer).
  Once this is on main, the states in guard.md's table refuse every
  Bash call there: no Python 3.11, or a cold cache with no index.
- **`roady/bin/roady_lib/documents.py` line 10** is 120 columns in the
  module docstring. That is outside row 5's one-string boundary and is
  not fixed here.
- **`cairn friction store` from a nested worktree** prints
  `.claude/worktrees/friction`, which does not exist. This is the same
  sibling resolution as the allowed `ThisRepositoryTest` failure,
  presumably T025 item 8.
- **Three parallel worktrees still carry `python3 -m unittest`** in
  their CLAUDE.md (per the plan). On 3.10 their suites now fail by name
  on the floor test once they rebase.
- **Known limit, not fixed:** uv reads an enclosing `[tool.uv]`
  configuration for a launcher called by a `..` relative path, and a
  parent `pyproject.toml` for the suite command; nothing in today's
  layout encloses either.
