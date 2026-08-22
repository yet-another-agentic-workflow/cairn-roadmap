# Log — F074

## Baseline, before the first edit

Mechanical gate, clean on `main`:

```text
(cd roady && python3 -m unittest discover -s bin/tests)   435 tests, OK
python3 -m unittest discover -s bin/tests                 413 tests, OK
bin/cairn adr check                                       no findings
roady/bin/roady task check                                no findings
```

The behavioural half, run from the repository root. The four regression
guards the plan annotates already pass; everything else fails, which is
the task:

```text
diff task path F074      | checkout vs store   DIFFERS (store refuses)
diff roadmap status      | checkout vs store   DIFFERS (store refuses)
diff task touching --json| checkout vs store   DIFFERS (store refuses)
B023 grep in the store                          exit 1
task check  in the store names "working tree"   exit 1 (says "no
                                                .cairn/roady.yml")
task accept in the store names "working tree"   exit 1 (same)

regression guards, passing on main:
task check from the checkout                    no findings
task check from the nested fixture store        no findings
no pointer file, no --link references           exit 0
git diff --quiet main -- bin/ README.md         exit 0
cairn refuses in the store                      exit 0
```

## The Analysis missed a sixth call site, and step 2 is what caught it

The plan listed five reads of `configuration.root` and said `task path`
was one of the "formats a path only" cases. True of the call, and the
formatting itself is a level down: `task/paths.py` `repository_relative`
takes `root` as an argument and calls `relative_to` on it directly,
without going through `Configuration.relative`. With no root that is a
`TypeError`, not a graceful absolute path.

Corrected in place — `repository_relative` now takes `Path | None` and
returns the absolute form when there is none, which is what it already
did for a path outside the root. The plan's Analysis has not been
rewritten: the risk table predicted exactly this ("a call site reads
root and gets None... a sixth would be an AttributeError at runtime"),
and the checklist step that found it did its job.

Two `Configuration.relative` and one `repository_relative` are now the
only places that know what a missing root means. Everything else reads
one of them.

## A store's declared paths have to be absolute

`Configuration.of(None, {"store": str(store)}, ...)` is how `for_store`
builds the configuration, and `_resolve` had nothing to hang a relative
path off. It now refuses one by name rather than crashing. Not reachable
through any command — `for_store` always passes the absolute directory
the walk ended at — but a public classmethod that accepts None for
`root` has to say what it does with a relative value.

## Checked by driving every command, not only the expected ones

The plan's risk table asked for this and it was worth doing: a scratch
checkout-plus-store pair, and every command in both groups run from
inside the store. `roadmap status|next|store|overview`, `task
path|touching|deriving|organize|new|place|ready`, and the two refusals.
`task new` allocates and writes; `task place`, `task ready` commit —
authored `board`, the identity the store's own file declares, which is
the property that made the configuration split worth keeping when the
F073 pointer was reverted.

## The refusal is raised, not refused

`Refusal` is the type for an answer about the task — "F074 is ready, not
review" — and reaches the user through `report_refusals` with its own
exit code. Running `accept` in a store is not that: it is the wrong
place to have asked. `TaskError`, caught by the entry point, which is
why the two gate lines check stderr rather than a refusal block.
