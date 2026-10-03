# Run cairn and roady on Python 3.11 through uv

# Abstract

Both tools start with `#!/usr/bin/env python3`, so they run on whatever
Python the PATH names, with whatever PyYAML it has. On this machine that
is 3.10, which has no `tomllib`; F079 needs to read `Cargo.toml`.

# Context

F079 reads a Rust slice's edges from its `Cargo.toml`. Three ways to
read TOML were weighed with the maintainer on 2026-10-03: a narrow
hand-written reader, `tomli` as a fourth dependency, or a floor of
Python 3.11, where `tomllib` is in the standard library. They chose the
floor, provided through uv, which the machine already has.

```yaml
launcher: |
  #!/usr/bin/env -S uv run --script --quiet
  # /// script
  # requires-python = ">=3.11"
  # dependencies = ["pyyaml"]
  # ///
measured: >
  with a cached environment, uv run --script ~42 ms against python3
  ~34 ms; cairn guard bash today ~92 ms per call
rejected:
  python3_default: >
    uv python install 3.11 --default makes 3.11 the python3 of every
    program on the PATH, and PyYAML would still be a separate install
  venv_per_checkout: >
    a worktree has no venv of its own, so the launcher would have to
    find one elsewhere
```

What runs a tool today, and has to keep working:

- `~/.local/bin/cairn` and `~/.local/bin/roady` are symlinks to the
  launchers in the main checkout
- the plugin's `PreToolUse` hook runs `cairn guard bash` on every Bash
  call
- cairn's `.githooks/pre-commit` runs both suites and `cairn adr check`
- keepclone's pre-commit runs `roady task check`, `cairn adr check` and
  `cairn arch check` from the PATH
- the two suites, run as `python3 -m unittest discover -s bin/tests`

The machine has Python 3.11 installed through uv, and PyYAML for 3.11
in uv's cache.

What preparation found running the launcher shape on scratch copies
(2026-10-03, uv 0.12.9):

```yaml
uv_exits_2: >
  uv's own errors exit 2 — no reachable index with a cold cache (after
  11.5 s of retries), no Python 3.11 it may use. A PreToolUse hook that
  exits 2 blocks the tool call, so today's hook string would refuse
  every Bash call in that state. Missing uv is env's 127 instead.
environment_per_path: >
  uv keeps one environment per launcher path as invoked:
  ~/.local/bin/cairn, the main checkout's bin/cairn and each worktree's
  are three. The first call on a new path builds one from the cache in
  about 140 ms, network or not.
symlinks: >
  __file__ is the path as invoked and resolve() follows the link, so
  the launchers' sys.path line finds cairn_lib and roady_lib unchanged.
```

# Goal

cairn and roady run on Python 3.11 or later with PyYAML, wherever they
are called from, without changing which `python3` anything else on the
machine gets. Their stated dependencies are uv and git.

# Acceptance Criteria

- `bin/cairn` and `roady/bin/roady` run through uv on Python 3.11 or
  later, called directly, through the `~/.local/bin` symlinks, and from
  a worktree nested under `.claude/worktrees/`.
- Both suites run on Python 3.11 or later, and CLAUDE.md, roady's
  CLAUDE.md and the READMEs name the command that runs them.
- cairn's pre-commit hook runs both suites on Python 3.11 or later.
- The plugin's guard hook still answers, and a guard call costs no more
  than about 15 ms over today's.
- The guard hook still fails open: when uv cannot run the launcher, the
  Bash call runs.
- Each README's dependency list says uv and git, and why uv.
- `/usr/bin/python3` and the user's PATH are unchanged.

# Evidence

- F079's preparation, 2026-10-03: no `tomllib` on the machine's Python
  3.10.12, and `tomli` not installed.
- The maintainer's choice of the 3.11 floor through uv, 2026-10-03.
- T026's preparation, 2026-10-03: a guard call through the hook's
  command, median of 30 runs in three rounds, 92.0–92.6 ms today and
  97.1–98.3 ms through a uv launcher; both suites green on 3.11.16 with
  the launchers through uv, in a scratch copy of the repository.
