# Log — Give cairn its paths as configuration

## The plan's configuration sketch was wrong about two keys

**`output.overview`.** The plan wrote `output: {overview: gen/tasks.csv}`
and the rule "relative paths resolve against the repository root". Those
two together move the file: today `roadmap overview` writes to
`<store>/gen/tasks.csv`, which is `doc/roadmap/gen/tasks.csv`, not
`gen/tasks.csv`. Keeping one resolution rule and keeping the behaviour
identical are only compatible if the *default* is derived rather than a
constant, so an absent `output.overview` means "beside the store", and
the key is present-but-empty in this repository's file.

**`records.principles`.** The plan listed the key; the loader read the
record directories out of `doc/adr/schema.yml`'s `repository:` block, so
the key would have been decoration. Two sources for one fact is the bug
T024 walks into — it ships the schema with the tool and leaves the
records with the project, and then the schema's declared directory is
the tool's guess about somebody else's repository. So the configuration
became the single source: `_declared_directories` is gone, and the
schema block now carries a comment saying where the tool reads the
layout from.

## `--roadmap` lost its default value rather than gaining a new one

`build_parser()` is walked by `bin/tests/test_toolbox.py` with no
repository in hand, so the parser cannot be built from a configuration.
The flag defaults to `None` and each handler falls back to the
configured store. The help text names the configured store instead of
`doc/roadmap/`.

## The guard finds the root itself

Every other group takes the configuration from the entry point. `guard`
does not: it answers a `PreToolUse` hook in front of every Bash call and
its whole contract is that every failure mode is silence. A missing
configuration would have become `error: no .cairn/cairn.yml …` on
stderr before any Bash call. It carries `reads_records=False`, discovers
the root inside its own `except`, and stays silent when there is none.

## Two gate lines could not be run as written

`cd /tmp && {keepclone}/agent1/bin/cairn adr check` names
a worktree that no longer exists — the maintainer removed all of them
before this ran. The equivalent from this checkout was run instead, and
it refuses with the message naming `.cairn/cairn.yml`.

`python3 -m unittest discover -s bin/tests` must run from the repository
root. Running it from `bin/` fails one pre-existing guard test that
builds its fixture from `Path.cwd()`. That is not new behaviour, but
discovery makes the working directory matter to the tool as well, so it
is worth naming: the suite has a working directory.
