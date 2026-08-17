# Result

## Commit

```text
feat(meta): refuse a flutter toolchain call outside its pin

CLAUDE.md said fvm runs from frontend/ and was sharpened twice; agents
kept running it from the repository root, where it fails with
"Can't load Kernel binary" and costs a retry every time. P003 says what
follows from a second failed sharpening: the rule stops arguing and
becomes something that fails.

bin/cairn guard bash answers a PreToolUse hook on Bash. It walks the
command carrying a working directory, and refuses fvm outside
frontend/, fvm where the directory cannot be established, and flutter
or dart in command position anywhere. Only the word naming the program
decides, so grep -rn "flutter test" doc/ passes; the refusal carries
the command to send instead, relative to where the call was made, so
the agent corrects itself without a round trip.

The enforcement prose leaves CLAUDE.md. The commands stay.

Closes F064
```

## Summary

The repository gains a second guard, and its first one in the harness
rather than in git. `.claude/settings.json` is tracked and runs
`bin/cairn guard bash` before every Bash call; the command reads the
hook payload on stdin and answers with a deny object or with silence.

For a reviewer deciding where to look: `bin/cairn_lib/guard/command.py`
is the whole decision and the only file with edge cases — a hand-written
shell scanner, the working-directory walk, and the rule table.
Everything else is wiring, wording or documentation.

## Changes

| File | What it now does |
| --- | --- |
| `bin/cairn_lib/guard/command.py` | New. `Word`, `Segment`, `Violation`, `segments()`, `inspect()`. A pure function over a command string, a working directory and a repository root: cuts the line into commands, carries a directory across `cd` and subshells, and returns the first call that must not run |
| `bin/cairn_lib/guard/payload.py` | New. Both directions of the harness contract — `read_request()` off a stream, `deny()` into the object the harness reads. Reading never raises |
| `bin/cairn_lib/guard/cli.py` | New. `add_group()`, the `bash` handler, and the wording of a refusal. Exits 0 on every path, including its own bugs |
| `bin/cairn_lib/guard/__init__.py` | New. Re-exports the group's public names |
| `bin/cairn_lib/cli.py` | `GROUPS` gains the guard; the docstring says a group need not read a record |
| `bin/cairn` | The group and its usage line |
| `bin/tests/test_guard.py` | New. 55 tests: the directory table, subshells, unknown directories, prefixes, mentioned-not-run, segmentation, the payload, and the command end to end |
| `bin/doc/guard.md` | New. What is refused and what is not, how the effective directory is derived, why the correction follows the payload's `cwd`, what the guard cannot see, and how to inspect or disable it |
| `bin/README.md` | The group table, the command tree, a "tool hook" section beside the commit-hook one, the exit-code exception, and the new backstop test |
| `.claude/settings.json` | New, tracked. One `PreToolUse` hook on `Bash` |
| `CLAUDE.md` | The enforcement clause is gone; the four commands stay, with one line pointing at the guard |
| `README.md` | "Working in this repository" names the second guard, and that it needs no install line but does need approval per worktree |

## Tests

```text
python3 -m unittest discover -s bin/tests     217 tests, OK
```

55 of those are new. Every payload in the plan's done gate was run by
hand and answered as specified: `fvm flutter test` and `cd frontend &&
flutter analyze` refused with `cd frontend && fvm flutter test` and `cd
frontend && fvm flutter analyze` in the reason; `cd frontend && fvm
flutter test`, `fvm flutter test` from `frontend/`, `grep -rn "flutter
test" doc/` and `not json` all silent, exit 0.

Latency, five runs on an unrelated command: **0.06 s** each, against the
150 ms gate.

`bin/cairn task check` reports no findings.

**Not verified end to end.** The one check no command settles — a live
session refusing `fvm flutter test` — could not be made from the session
that wrote the hook: Claude Code loads project hooks at session start and
asks the maintainer to approve them per worktree, so `fvm --version` from
the root still ran here. What stands in for it: the installed Claude Code
2.1.233 carries `hookSpecificOutput`, `permissionDecision` and
`permissionDecisionReason`, so the deny shape is the one this version
reads.

No Flutter or Gradle check ran. Neither toolchain is in this task's
scope, and the plan's done gate names neither.

## Documentation

Written: `bin/doc/guard.md`, and the guard's place in `bin/README.md`
and `README.md`.

Deliberately left alone:

```yaml
frontend/CLAUDE.md, frontend/README.md: >-
  they document commands run from inside frontend/, where the rule does
  not bind. Their fvm lines are correct as they stand.
doc/principles/P003-*.md: already names this task under derives.
doc/adr/: >-
  no decision outlives the task. P003 is the decision; this is the
  first thing it produced.
.githooks/pre-commit: >-
  a wrong Bash call is not a wrong commit, and task check keeps its
  single job.
```

## Follow-up

```yaml
approve_the_hook_per_worktree: >-
  four worktrees, one /hooks approval each, and the end-to-end refusal
  confirmed once. Until then the guard is inert.
the_indirections_it_cannot_see: >-
  bash -c, xargs, a script that shells out. Documented rather than
  fixed; no recorded violation looks like any of them, and catching
  them means executing the string.
gradlew_outside_backend: >-
  the same shape, deliberately not built. No violation recorded, and
  P003's trigger is two.
a_second_group_in_the_harness: >-
  guard/ is now the place a PreToolUse rule goes. The next one is an
  entry in the rule table plus its tests, not a second mechanism.
```

## Friction

```yaml
the_hook_contract_costs_a_session: >-
  a project hook cannot be verified by the session that writes it, so
  the last line of the done gate is always someone else's. Everything
  else was closable by hand, which is why the plan's "verify against a
  real session" step read as doable and was not.
the_word_guard_now_means_two_things: >-
  bin/README.md called task check "the guard" throughout, and this task
  added a group called guard. One sentence had to be reworded to stay
  readable. A group name that is also the repository's word for a
  concept costs a little every time either is written about.
the_plan_s_rule_was_one_word_too_literal: >-
  "the first word of a segment decides" is the right idea and the wrong
  implementation; `time fvm flutter test` walks past it. The rule
  survived, the reading of it did not. A plan that names a mechanism
  precisely is worth more than one that names it loosely — this one was
  precise enough to be found wrong, which is the point.
python_startup_is_the_price_of_the_group: >-
  60 ms on every Bash call, most of it importing the roadmap group's
  PyYAML through the shared entry point. Under the gate and not worth
  a second entry point today, but it is a cost the next PreToolUse rule
  does not pay again and the one after that does not either.
```
