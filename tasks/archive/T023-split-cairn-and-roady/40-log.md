# Log — Split the tool into cairn and roady

## The coupling was two files, not one

The plan measured one: `context/cli.py` importing `roadmap.loading` and
`roadmap.touching`. Two more turned up on the first import error.

**`adr/cli.py` loads the roadmap too.** `adr graph <id>` prints the
tasks whose `derives_from` names the record, and that field is a task's.
So the seam carries two questions rather than one, and roady gained a
second command:

```sh
roady task touching <path>... --json --roadmap <store>
roady task deriving <ID>      --json --roadmap <store>
```

`deriving_tasks` moved out of `adr/graph.py` into
`roady_lib/roadmap/deriving.py` unchanged but for the field order of
`TaskLink`.

**`roadmap/touching.py` imports `adr/globs.py`** — the coupling running
the other way, which nothing had noticed because it was inside one
package. roady got its own glob matcher, carrying `overlaps` and not
`matches`: whether a glob covers one exact file is a question only
`adr check` asks.

## The JSON is per path, not per call

The plan sketched `{"tasks": [...]}`. `context` takes several paths in
one invocation and the risk table asks for one subprocess per
invocation rather than one per path, so the document is
`{"paths": [{"path": ..., "tasks": [...]}]}` and cairn keys its answer
by the path it asked about.

## Where the overview key went

T022 put `output.overview` in `cairn.yml`. `roadmap overview` is roady's
command now, so the key moved to `roady.yml` and cairn's `output`
section is gone. Leaving it would have been a key cairn validates and
never reads, which is the thing T022 refused to build.

`roadmap.store` stayed in `cairn.yml` and is live: cairn passes it to
the provider as `--roadmap`, so the store a project declares is the
store its questions are answered from, and the two files cannot answer
differently for cairn's questions.

## How cairn finds roady

`shutil.which`, then beside cairn's own entry point. Installed, the two
sit in one directory; in a checkout they sit in one `bin/`. Both are
"beside cairn", which is why the fallback is not a configuration key —
and why the gate's `PATH=/usr/bin:/bin` line does not degrade here: the
sibling is still there. The real degrade is driven in
`bin/tests/test_provider.py`, which is where every failure mode is.

## What could not be renamed

36 archived task files name `bin/cairn task …`. They were left alone: a
finished task is the record of what was true when it was written, which
is the same reason `path_references` does not scan the archive.

`T024`'s plan and `F072`'s name `bin/cairn_lib` in trees they will build.
Correcting another task's plan is not this task's to do; both are named
in the result's follow-up instead.

## Two counts in the gate were wrong, not the tree

`bin/cairn --help | grep -cE "adr|arch|context|guard"` counts lines, not
groups, and the help text names a group on more than one line. What the
line was asking is true: cairn's help has 0 lines naming `roadmap` or
`task`, and roady's has 5 naming them.
