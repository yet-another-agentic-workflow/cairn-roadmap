# Plan

## Open to veto

Prepared under a lead with the maintainer away. The mechanism (`uv run
--script`, inline metadata, `requires-python = ">=3.11"`, `dependencies
= ["pyyaml"]`) is the maintainer's and not listed here. Each question
below was closed with the best-grounded default; veto any of them before
`task ready`.

| # | Question | Default taken | Grounds |
| - | -------- | ------------- | ------- |
| 1 | Which one command runs a suite, everywhere it is named? | `uv run --python 3.11 --with pyyaml -m unittest discover -s bin/tests` (roady's from `roady/`). Same string in CLAUDE.md, roady/CLAUDE.md, both READMEs, the reference pages and the pre-commit hook (which keeps its `-q`). | `--python 3.11` runs the suite on the **floor**, the version a newer-only construct breaks on; `'>=3.11'` (F079's example) would drift to whatever is newest. `--with-requirements bin/cairn` would read the launcher's dependency list but **ignores its `requires-python`** (probed with a `>=3.12` script: ran on 3.11), so it saves no repetition and reads as clever. F079's `<suite>` form (`… -m unittest test_arch.X` from `bin/tests`) works with it (probed). |
| 2 | How does the guard hook stay fail-open under uv? | `if command -v cairn >/dev/null 2>&1; then UV_OFFLINE=1 cairn guard bash \|\| exit 1; fi` | uv exits **2** on its own errors, and 2 is Claude Code's block: with today's string, no Python 3.11 → every Bash call refused (probed: 2); a cold cache with no reachable index → refused after 11.5 s of retries (probed: 2). `\|\| exit 1` turns any launcher failure into a non-blocking hook error; `guard bash` itself never exits non-zero, so a verdict is never touched. `UV_OFFLINE=1` keeps the hook off the network: the cold-cache case fails in 0.08 s instead of 11.5 s per call. Cost: on a machine whose uv cache never held PyYAML, the guard is off (with a notice) until cairn, roady or a suite has run once. A fresh worktree's environment builds offline from the cache (probed). |
| 3 | Does the hook skip silently when uv is missing, as it does when cairn is? | No. Missing uv shows `env: 'uv': No such file or directory` as a hook error on each call, and the call runs. | Same as today's `python3` missing. Silence stays reserved for "cairn is not installed here", which is a project's legitimate state; cairn on the PATH without uv is a broken installation the user should hear about. |
| 4 | Is "the suites run on 3.11" proven by anything but the command string? | Yes: **one test per suite** — the suite fails when its interpreter is below the floor its launcher declares, naming that floor. The floor is read from the launcher, not copied. | Three parallel worktrees still carry `python3 -m unittest` in their CLAUDE.md; on the machine's 3.10 that run passes silently until F079's `tomllib` lands. The test makes the wrong interpreter a named failure and gives the hook criterion a gate that can fail. |
| 5 | The `PyYAML is required` hint in both `documents.py` says `pip install pyyaml (or apt install python3-yaml)`. Change it? | Yes: the hint says to run the tool through its launcher, which uv gives PyYAML. One string in each of `bin/cairn_lib/documents.py` and `roady/bin/roady_lib/documents.py`; nothing else in either file. | Under uv the import can only fail when the launcher was bypassed (`python3 bin/cairn`). pip's advice would make that bypass run on 3.10, which F079 then breaks. Neither F078 nor T025 touches `documents.py`; no test pins the text. |
| 6 | `doc/reference/guard.md` "Turning it on" shows a `.claude/settings.json` block with `$CLAUDE_PROJECT_DIR/bin/cairn`, false since the plugin (e078044). Rewrite it here? | Yes: it describes the hook this task changes. It shows `hooks/hooks.json`'s command and says why `UV_OFFLINE=1` and `\|\| exit 1` are there, under a heading stating the claim ("uv's own errors exit 2, which Claude Code reads as a refusal"). **No `trap:` block.** | CLAUDE.md "Keep docs true" and "Document the surprise". This repository declares no slice registry, `cairn context` exits 1 here, and no page of cairn's carries a trap block; one would be unscanned, and a finding once roots exist. |
| 7 | keepclone's tracked `.claude/settings.json` carries **its own copy** of today's hook string beside the enabled plugin (so the guard runs twice per Bash call there). After T026, that copy blocks every Bash call in keepclone in the states row 2 names. Edit keepclone? | **No.** keepclone is read, never written; the lead takes it as a keepclone change after acceptance (delete the copy, or give it row 2's string). | The brief keeps T026 to cairn's launchers, hook, test commands and docs. Until keepclone changes, the risk there is row 2's "every Bash call refused", in the same rare states. |
| 8 | Where does roady/CLAUDE.md name the suite command? | A short `## Tests` section between the opening paragraph and "What roady must never assume". | F078 rewrites bullets in "What roady must never assume" and the whole of "Writing to a store" (the last section); this placement keeps the two diffs apart. |
| 9 | What does CLAUDE.md's "Explain what a new dependency buys" bullet say now? | The tools depend on **uv and git**; uv brings Python 3.11 or later and PyYAML, the one package the launchers declare. A package added to that list, or a raised floor, is a new dependency and a decision. | The bullet's job is to make a dependency costly to add; the list it counts is now the launchers' metadata. |

## Analysis

```yaml
launchers:
  bin/cairn, roady/bin/roady: >
    "#!/usr/bin/env python3", then the docstring, then
    sys.path.insert(0, Path(__file__).resolve().parent) and the cli
    import. Nothing else in either file.
  under_uv: >
    __file__ is the path as invoked; resolve() follows a symlink, so the
    sys.path line finds cairn_lib / roady_lib through ~/.local/bin, from
    the checkout and from a nested worktree (probed: guard deny, adr
    check, roady roadmap --help, all on 3.11.16 with libyaml).
    The docstring stays the module docstring after the comment block.

callers:
  ~/.local/bin/{cairn,roady}: symlinks to the main checkout — unchanged;
    they run whatever main's launcher says once T026 is merged
  hooks/hooks.json: "if command -v cairn …; then cairn guard bash; fi"
  .githooks/pre-commit: >
    clean python3 -m unittest … (both suites), exec bin/cairn adr check.
    core.hooksPath is the ABSOLUTE {cairn}/cairn/.githooks,
    so every worktree commits through main's copy: the new hook runs
    only once merged, and a worktree must run it by hand to test it.
  keepclone/.githooks/pre-commit: >
    command -v roady / cairn or skip; then roady task check, cairn adr
    check, cairn arch check from the PATH. Works unchanged through the
    symlinks; uv missing → env's 127 → commit blocked, as python3
    missing is today.
  keepclone/.claude/settings.json: a copy of today's hook string (row 7)

suites:
  spawn_a_launcher: >
    only test_context.py — it puts roady/bin on the PATH and cairn
    context runs `roady` by name, so after the change those calls go
    through uv. No test runs python3 or reads sys.executable; every
    other test imports the libraries via sys.path.
  probe: >
    scratch copy (git archive) with both launchers converted and the
    hook rewritten as row 1: sh .githooks/pre-commit → cairn 442 OK,
    roady 515 OK, "no findings", 6.9 s (today 7.4 s).
  outside_this_task: >
    test_configuration's "this repository declares where its records
    are" needs ../roadmap beside the checkout; a copy without it fails.

failure_modes_of_the_guard_hook:   # what the user sees, today's string → row 2's
  uv_missing:            env 127, hook error notice, call runs → same
  no_python_3_11:        uv 2, EVERY BASH CALL REFUSED → 1, notice, runs
  cold_cache_no_network: uv 2 after 11.5 s, REFUSED → 1 in 0.08 s, notice
  cold_cache_offline:    uv 1, notice → same
  warm_network_down:     answers normally in both (probed)
  cairn_not_installed:   silent in both

documents_naming_python3_or_pyyaml:
  CLAUDE.md: 50-51 (Commands), 77 (dependency bullet)
  README.md: 41-46 (Installation), 321 (Tests)
  roady/README.md: 42-46 (Installation), 268 (Tests)
  doc/toolbox.md: 40
  roady/doc/toolbox.md: 35
  doc/reference/guard.md: 228-263 (Turning it on, the needs sentence), 303
  doc/reference/{adr.md:416, arch.md:305, context.md:242, friction.md:104}
  roady/doc/reference/{roadmap.md:545, task.md:1064}
  bin/cairn_lib/documents.py:33-34, roady/bin/roady_lib/documents.py:40-41
  skills/, roady/skills/, WORKFLOW.md, design notes, principles: none
```

## Implementation Strategy

Put the maintainer's header on both launchers and change nothing below
it. Every caller keeps its path; what changes is the interpreter behind
it. The guard hook's fail-open moves from "nothing can exit 2" to an
explicit mapping, because uv can. The suites get one command that pins
the floor and a test that refuses to pass below it.

Rejected on the way:

```yaml
pyproject_or_venv_in_the_checkout: >
  a .venv per worktree, and roady ships separately (two projects);
  rejected in the description for the launcher, and for the same reason
  here
with_requirements_from_the_launcher: row 1
ge_3_11_in_the_suite_command: row 1
command_v_uv_in_the_hook: row 3
offline_in_the_shebang: >
  every interactive first run on a new machine would then fail instead
  of fetching PyYAML; only the hook runs on every call
```

## Files to Modify

| File | Why |
| ---- | --- |
| `bin/cairn`, `roady/bin/roady` | The shebang becomes the maintainer's header: `#!/usr/bin/env -S uv run --script --quiet` and the `# /// script` block. Nothing below line 1 moves. |
| `hooks/hooks.json` | Row 2's command. |
| `.githooks/pre-commit` | Both suite lines use row 1's command; the header comment says why uv. |
| `bin/tests/` and `roady/bin/tests/`, one new test each | Row 4. |
| `bin/cairn_lib/documents.py`, `roady/bin/roady_lib/documents.py` | The install hint only (row 5). |
| `CLAUDE.md` | Commands block (row 1); the dependency bullet (row 9). |
| `roady/CLAUDE.md` | `## Tests` (row 8). |
| `README.md`, `roady/README.md` | Installation: uv and git, what uv buys (3.11 and PyYAML per launcher, no change to the machine's `python3`) and costs (uv on every machine; about 5 ms a call; an environment per launcher path in uv's cache; the first run needs the network unless PyYAML is cached). Tests: row 1. |
| `doc/toolbox.md`, `roady/doc/toolbox.md` | The "needs Python 3 and PyYAML" sentence. |
| `doc/reference/guard.md` | Row 6, the "needs" sentence, the Tests block. |
| `doc/reference/{adr,arch,context,friction}.md`, `roady/doc/reference/{roadmap,task}.md` | The Tests block only. |

## Task Checklist

1. Baseline, recorded in `40-log.md`: both suites with today's command;
   the gate lines below; the median of a guard call through the hook's
   command (≥ 30 runs, a payload that passes) via `~/.local/bin/cairn`.
2. The two launchers.
3. The two floor tests. Claims:
   - the suite fails on an interpreter below the launcher's floor, and
     the failure names the floor
   - the floor is the launcher's `requires-python`, so the two cannot
     disagree
4. `.githooks/pre-commit`, then `hooks/hooks.json`.
5. The two `documents.py` hints.
6. The documents in Files to Modify.
7. The gate, from the worktree, with the new hook run by hand.

Claims the gate must show, each by a line that fails without this
change:

- a launcher reached through a symlink, from the checkout and from a
  worktree under `.claude/worktrees/`, runs and answers
- a launcher whose PATH has no uv refuses to start, naming uv
- the hook's command answers a call to refuse with the deny object
- a launcher failure that uv reports with 2 leaves the hook with a
  non-zero exit that is not 2
- a cold cache does not hold the hook on the network
- a guard call costs at most about 15 ms over the baseline median

## Boundaries

- **Launchers: line 1 and the metadata block only.** The docstring,
  the `sys.path` line and the import stay as they are. F078 rewrites
  `roady/bin/roady`'s usage block in the docstring.
- **No `pyproject.toml`, `uv.lock`, `.python-version` or `.venv`** in
  either tool.
- **The machine is not touched**: `~/.local/bin`, the PATH,
  `/usr/bin/python3`, uv's Python installs (`--default` is rejected in
  the description). The executor's symlinks for the gate go in its
  scratch directory.
- **No library code beyond row 5's two strings.** F078 owns roady's
  `cli.py`, `configuration.py` and `repository.py`; T025 owns cairn's
  context, configuration, skills, friction and guard modules. The
  guard's "never a non-zero exit" (`guard/cli.py`) is unchanged: the
  mapping lives in `hooks.json`.
- **No `tomllib`, no `tomli`, no new package.** The floor is F079's to
  use.
- **keepclone is read, never written** (row 7).
- **`bin/tests/project/` and `roady/bin/tests/project/` are
  untouched.**
- **roady/CLAUDE.md: only the new section** (row 8); roady/README.md:
  only Installation and the Tests code block, not the paragraph under
  it (F078's).

## Definition of done

Run from the executor's worktree. `$S` is a scratch directory with
`cairn` and `roady` symlinked to this worktree's launchers; `$H` is the
command string read out of `hooks/hooks.json`; `pass.json` and
`deny.json` are PreToolUse payloads for `git status` and `flutter test`.

**One baseline failure is expected in a nested worktree.**
`ThisRepositoryTest` in each suite's `test_configuration.py` resolves
`../roadmap` against the worktree and fails there today (probed in a
scratch nested worktree, on 3.11: one failure per suite). F078 (roady)
and T025 item 8 (cairn) fix it. Until both are on the branch, "OK"
below reads "no failure but `ThisRepositoryTest`", and the hook line
reads "the same, exit=1"; no other failure is acceptable.

```sh
uv run --python 3.11 --with pyyaml -m unittest discover -s bin/tests
                                                  # OK
(cd roady && uv run --python 3.11 --with pyyaml -m unittest discover -s bin/tests)
                                                  # OK
/usr/bin/python3 -m unittest discover -s bin/tests 2>&1 | grep -A3 "^FAIL:"
                                                  # the floor test, its message naming 3.11,
                                                  # beside the baseline's failures only
(cd roady && /usr/bin/python3 -m unittest discover -s bin/tests 2>&1 | grep -A3 "^FAIL:")
                                                  # same
sh .githooks/pre-commit; echo "exit=$?"           # two OKs, "no findings", exit=0
git grep -n "python3 -m unittest\|Python 3 and PyYAML\|pip install pyyaml\|python3-yaml"
                                                  # nothing
git grep -c "uv run --python 3.11 --with pyyaml -m unittest discover -s bin/tests"
                                                  # CLAUDE.md, roady/CLAUDE.md, both READMEs,
                                                  # .githooks/pre-commit:2, the 7 reference pages
head -n 5 bin/cairn roady/bin/roady               # the maintainer's header, twice
PATH=/usr/bin:/bin bin/cairn --help; echo "exit=$?"
                                                  # env: 'uv': No such file…, exit=127 (today: 0)
PATH=/usr/bin:/bin roady/bin/roady --help; echo "exit=$?"
                                                  # same
$S/cairn adr check && $S/roady skills list        # no findings; the skills
bin/cairn adr check && roady/bin/roady skills list
                                                  # same, from the nested worktree
PATH="$S:$PATH" sh -c "$H" < deny.json; echo "exit=$?"
                                                  # the deny object, exit=0
UV_PYTHON_INSTALL_DIR=$S/none UV_PYTHON_PREFERENCE=only-managed \
  PATH="$S2:$PATH" sh -c "$H" < deny.json; echo "exit=$?"
                                                  # uv's "No interpreter found", exit=1
                                                  # ($S2: a second symlink dir, no environment yet;
                                                  #  today's string gives exit=2)
time (UV_CACHE_DIR=$S/cold PATH="$S:$PATH" sh -c "$H" < deny.json); echo "exit=$?"
                                                  # "pyyaml was not found in the cache", exit=1, < 1 s
grep -c 'UV_OFFLINE=1 cairn guard bash || exit 1' hooks/hooks.json
                                                  # 1
/usr/bin/python3 --version; command -v python3; readlink ~/.local/bin/cairn ~/.local/bin/roady
                                                  # Python 3.10.12, /usr/bin/python3, the two
                                                  # main-checkout paths: as in the baseline
```

Measured, not grepped: the median of ≥ 30 runs of `$H` on `pass.json`
through `$S`, against step 1's baseline — no more than about 15 ms over.

Read, not grepped: each README's Installation names uv and git, says
what uv buys and what it costs, and `guard.md` explains row 2 under a
heading that states the claim.

## Risks

- **Merge contention, not a design clash.** F078 edits
  `roady/bin/roady`'s docstring, roady/README.md's Tests paragraph and
  roady/CLAUDE.md; T025 edits `guard.md` and possibly the toolboxes.
  Shown as a conflict on whichever lands second; both sides are kept.
- **A git client without `~/.local/bin` on its PATH** (an IDE, a GUI)
  cannot find uv, so cairn's pre-commit blocks the commit with `uv: not
  found` where today `/usr/bin/python3` was always found. Shown by the
  hook's output; the README's Installation should name it.
- **Environments accumulate**: one per launcher path in
  `~/.cache/uv/environments-v2/` (`cairn-<hash>`, `roady-<hash>`,
  about 0.4 MB hard-linked each), one per worktree, never removed with
  the worktree. `uv cache clean` followed by an offline start leaves the
  guard off with a notice (row 2's cost).
- **`env -S`** needs GNU coreutils ≥ 8.30 or a BSD `env`; busybox's
  lacks it. Shown by `env: invalid option -- 'S'`.
- **A worktree commit is checked by main's hook** until T026 is on
  main (core.hooksPath is absolute). The executor's own commits pass
  through today's hook; only the by-hand run proves the new one. In a
  nested worktree that hook already fails on `ThisRepositoryTest`
  (see the Definition of done) — not this task's to fix.
