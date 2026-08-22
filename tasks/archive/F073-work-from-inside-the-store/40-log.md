# Log — F073

## Baseline, before the first edit

Both suites green and cairn's records clean on `main`:

```text
python3 -m unittest discover -s bin/tests            413 tests, OK
(cd roady && python3 -m unittest discover -s bin/tests)  430 tests, OK
bin/cairn adr check                                  no findings
```

Every behavioural line of the gate fails, which is the task:

```text
diff <(task path F073) <(cd store && task path F073)
    error: no .cairn/roady.yml in <store> or any directory above it
(cd store && roadmap overview && grep -qi ... gen/tasks.csv)   exit 1
(cd store && cairn adr for CLAUDE.md)                          exit 1
grep -q "^identity:" .cairn/roady.yml                          matches
grep -q "^identity:" <store>/.cairn/roady.yml                  no file
git -C <store> check-ignore -q .cairn/repository.local.yml     exit 1
```

## The plan named `link.py` as raising `ConfigurationError`, which the
## module layout could not give without a cycle

`configuration.discover` has to call `link.read`, and `link.read` has to
raise the error `configuration` defined. Whichever way the import went,
one module imported a partially-executed one.

Resolved by moving `ConfigurationError` down beside the base, in
`errors.py`, in both tools — where it belongs on the same reasoning the
plan gives for the pointer file itself: it is raised before any group is
chosen, so it is not a group's. `configuration` still imports it and
every existing `from .configuration import ConfigurationError` keeps
working, which is why no call site moved.

`CONFIGURATION_DIRECTORY` had the same shape and went the other way: it
is declared in `link.py`, the module below, and re-exported by
`configuration`. The alternative was the constant `".cairn"` written out
twice per tool.

## `discover_root` became `discover`, returning a `Repository`

The walk now answers two things — which root, and whether it was reached
through a pointer — and the plan puts the second on `Configuration` as
`linked`. A frozen pair carries it out of the walk; a bare `Path` could
not, and a tuple would have been the same thing without a name. cairn
keeps `discover_root(start) -> Path`: nothing there reads `linked`.

## `--link` refuses a store the repository does not name

Not in the plan, and it follows from it: discovery cross-checks the
pointer against the repository's `store:`, so `--link --roadmap
<somewhere-else>` would have written a file guaranteed to fail on its
first read. A tool that writes a broken file it could have refused is
worse than one that refuses.

## `overview` now resolves against the store, not the repository

It had to. The key moved into the store's own file, and a relative path
in a file is read against that file's directory — otherwise the one key
whose home moved would still be resolved from its old one.

## The real store's pointer is not something a test may write

`ThisRepositoryTest` gained a check that the checkout and the store give
one answer, and it skips in a clone where `roadmap store --link` has not
been run: the pointer is machine-local, and a suite that wrote one into
the real store would be writing a path no other clone has. The
behavioural gate in the plan is what proves it here.

## Left alone

The overview command prints its output path unresolved
(`…/cairn/../roadmap/gen/tasks.csv`). That predates this branch —
`Configuration.store` has always been the declared path joined to the
root, and only `roadmap store` resolves it for printing. Out of scope
here; noted in the result as follow-up.
