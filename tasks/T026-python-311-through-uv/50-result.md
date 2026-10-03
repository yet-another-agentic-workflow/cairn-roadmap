# Result

Branch `chore/T026-python-311-through-uv`, cut from main at 12a5c7b.
tip: `536c722`, the lead's commit on 12a5c7b.

## Commit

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
  not made. The tracked pre-commit hook fails in a .claude/worktrees/
  worktree on cairn's ThisRepositoryTest, so the change is left staged
  on the task branch and the lead commits it from the main checkout,
  where the hook runs. The message is above and in the session
  scratchpad as T026-commit-message.txt
veto_table: the lead accepted all nine defaults; row 7 (keepclone's own
  copy of the hook) is held for the maintainer, and keepclone is untouched
```

## Summary

Both launchers start with the maintainer's header, `#!/usr/bin/env -S
uv run --script --quiet` and a `# /// script` block declaring
`requires-python = ">=3.11"` and `dependencies = ["pyyaml"]`. Nothing
under it moved. Everything that runs a tool keeps its path, and what
changes is the interpreter behind it.

The guard hook is `UV_OFFLINE=1 cairn guard bash || exit 1`, because uv
reports its own failures with 2, Claude Code reads 2 as a refusal, and
an unreachable index held each call for seconds. The suites run as `uv
run --python 3.11 --with pyyaml -m unittest discover -s bin/tests` in
every place that names them, the pre-commit hook included. A new test
in each suite reads the floor out of its launcher and fails below it,
so running a suite on the wrong interpreter fails with a message naming
the floor instead of passing quietly.

Where to look: `doc/reference/guard.md`, which is rewritten, and the two
`test_interpreter.py`.

## Changes

| File | Now |
| ---- | --- |
| `bin/cairn`, `roady/bin/roady` | Line 1 and the metadata block. |
| `hooks/hooks.json` | Row 2's command. |
| `.githooks/pre-commit` | Both suites through uv on 3.11, with a header saying why and that uv must be on the client's PATH. roady's suite is run as `cd roady` … `cd ..` so the command stays one grep-able line within 80 columns. |
| `bin/tests/test_interpreter.py`, `roady/bin/tests/test_interpreter.py` | Floor tests (row 4): the floor comes from the launcher's `requires-python` through a line match, which works on the interpreters it refuses. |
| `bin/cairn_lib/documents.py`, `roady/bin/roady_lib/documents.py` | The install hint now says to run the launcher itself, not `python3 bin/…` (row 5). |
| `CLAUDE.md` | Commands block on the new command plus a warning against a bare `python3`; the dependency bullet (row 9). |
| `roady/CLAUDE.md` | `## Tests` (row 8). |
| `README.md`, `roady/README.md` | Installation: uv and git, what uv buys, what it costs (PATH of git clients, ~5 ms a call, one environment per launcher path, first run needs network). Tests block. cairn's README adds why the floor is on the floor. |
| `doc/toolbox.md`, `roady/doc/toolbox.md` | The "needs" sentence. |
| `doc/reference/guard.md` | "Turning it on" describes the plugin's hook. A new subsection, "uv's own errors exit 2, which Claude Code reads as a refusal", covers both clauses and every failure state, with no `trap:` block (row 6). Also changed: the needs sentence, "To turn it off" (disable the plugin), the harness-contract sentence `\|\| exit 1` made false, and the Tests block. |
| `doc/reference/{adr,arch,context,friction}.md`, `roady/doc/reference/{roadmap,task}.md` | Tests block only. |

## Tests

Run from the nested worktree unless the line says otherwise.

```yaml
suites_on_3.11:
  cairn: 448 run, 1 failure — ThisRepositoryTest (allowed, T025 item 8)
  roady: 566 run, OK
suites_on_/usr/bin/python3_3.10.12:
  cairn: 448 run, 2 failures — ThisRepositoryTest, and the floor test
    "this suite runs on Python 3.11 or later, the floor bin/cairn
    declares; this is 3.10.12"
  roady: 566 run, 1 failure — the floor test, naming 3.11 and bin/roady
pre_commit_by_hand:
  nested_worktree: exit 1 at cairn's suite on ThisRepositoryTest only
  main_checkout_layout: >
    the staged tree (git archive of git write-tree), git init-ed, with
    ../roadmap linked to the real store: 448 OK, 566 OK, "no findings",
    exit 0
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
hook_deny_payload: the deny object, exit 0; pass payload silent, exit 0
hook_no_python_3_11: >
  (fresh launcher path, empty managed install dir) "No interpreter
  found", exit 1, 0.04 s
hook_cold_cache: "pyyaml was not found in the cache", exit 1, 0.05 s
hook_uv_missing: env's error, exit 1
hook_cairn_not_installed: silent, exit 0
hook_new_launcher_path_warm_cache: answers offline, 0.13 s
hook_string_in_hooks.json: 1
machine: >
  /usr/bin/python3 3.10.12, python3 → /usr/bin/python3, both
  ~/.local/bin links → the main checkout, uv's installs unchanged
timing_median_of_30_x3_rounds_pass_payload:
  baseline_today_via_~/.local/bin: 93.2 / 92.9 / 91.9 ms
  new_hook_via_scratch_symlinks: 97.4 / 97.5 / 97.4 ms (first),
    96.7 / 98.2 / 98.7 ms (final tree)
  today_re-timed_at_the_end: 92.6 / 94.1 / 93.3 ms
  cost: about +5 ms, budget 15
```

Mutations. Each ran on a scratch copy or a scratch hooks file, never on
the worktree:

| Mutation | Expected | Seen |
| --- | --- | --- |
| hook without `\|\| exit 1`, no Python 3.11 | exit 2 (blocks) | exit 2 |
| today's hook string, no Python 3.11 | exit 2 | exit 2 |
| hook without `UV_OFFLINE=1`, cold cache, index on a closed port | held, then 1 | 8.04 s, exit 1 (with it: 0.06 s) |
| `below_floor` never refuses, suite on 3.10 | floor tests catch it | both refusal tests went red (errors on `None`, now an assertion first) |
| `declared_floor` returns a fixed 3.11 | launcher test catches it | `(3, 12) != (3, 11)` |
| cairn's launcher raised to `>=3.12`, suite on 3.11 | live test fails naming 3.12 | fails: "Python 3.12 or later … this is 3.11.16" |
| the same on roady's launcher | same | same, naming bin/roady |
| pre-commit back on bare `python3` (main-checkout layout) | fails on the floor test | exit 1, the floor test naming 3.11 |

Not repeated: the network-reachable cold-cache case, which would
download into a scratch cache and proves nothing the offline lines
don't.

## Documentation

Updated: every place named in the plan's Files to Modify. guard.md also
changed its harness-contract sentence and "To turn it off", because both
became false. Two guard.md tables and the hooks.json line go over 80
columns, as guard.md's existing tables already did. Left alone:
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
