# Plan

## Analysis

Nothing in the repository enforces this today. The rule lives in prose:

| Where | What it says |
| --- | --- |
| `CLAUDE.md:57` | `cd frontend && fvm dart format .` + *"must cd into frontend before using fvm; always use fvm and not a OS installation!"* |
| `CLAUDE.md:58-60` | three more commands, each already prefixed with `cd frontend &&` |
| `frontend/CLAUDE.md:21-31` | the same commands without the prefix — correct there, because that file is read from inside `frontend/` |

The only guard the repository has is `.githooks/pre-commit`, three lines
running `bin/cairn task check` (T021). That one fires at commit time. This
one has to fire before the command runs, which is a different mechanism:
a `PreToolUse` hook on `Bash`, configured in `.claude/settings.json`.

`bin/cairn` is the entry point for what the repository enforces:
`cairn_lib/cli.py` holds `GROUPS` and nothing else about any command;
a group is one module exposing `add_group(groups)`
(`cairn_lib/task/cli.py:80`). `cairn_lib/repository.py:REPOSITORY_ROOT`
resolves from `__file__`, so in each of the four worktrees it is that
worktree's root — which is what makes one tracked settings file work for
all of them.

Measured: `import cairn_lib.cli` costs 80 ms, bare Python 10 ms. That is
the per-Bash-call price of putting the guard in cairn, and it is under the
150 ms gate.

## Implementation Strategy

A new `guard` group, `bin/cairn guard bash`, reading the hook payload on
stdin and answering on stdout.

**Analysis is a pure function over (command string, hook cwd).** Segment
the command on `&&`, `||`, `;`, `|` and newlines; walk the segments in
order carrying a working directory; for each, take the first word after
stripping leading `NAME=value` assignments and `(`/`)`:

```text
cd <literal>   -> the carried directory moves; a non-literal target
                  (variable, substitution, no argument) makes it unknown
(  ... )       -> push on `(`, pop on `)`; a subshell's cd does not escape
fvm            -> allowed only when the carried directory is known and
                  inside frontend/
flutter | dart -> rejected always; the pin is not optional
anything else  -> not this guard's business
```

Only the first word of a segment is inspected, so `grep -rn "flutter
test" doc/` and `echo "run dart format"` pass — the guard rejects what
runs, never what is mentioned. `fvm dart format .` is one word `fvm` and
one argument, so the `dart` rule never sees it.

**Fail closed on doubt**, as decided: an unknown directory in front of
`fvm` is a rejection. The Bash tool keeps its own working directory
between calls and the payload's `cwd` may not follow it, so a shell that
already `cd frontend`-ed can be rejected. The rejection carries the
corrected command, so the cost is one retry — while the alternative is a
guard that any drifted shell walks straight past.

**Never fail a call it has no opinion about.** A non-`Bash` tool,
unparsable JSON, a missing `command`: exit 0, no output. The guard's
failure mode is silence, not an error.

**The verdict is a deny payload**, not an exit code:

```json
{"hookSpecificOutput": {"hookEventName": "PreToolUse",
                        "permissionDecision": "deny",
                        "permissionDecisionReason": "…"}}
```

exit 0. It carries the reason the model reads, and it keeps cairn's exit
codes meaning what they mean elsewhere (2 is `task check`'s "findings").

The reason is one line plus the command to send instead, rebuilt from the
offending segment: `cd frontend && ` in front, `fvm ` inserted where it
was missing.

Rejected on the way:

| Shape | Why not |
| --- | --- |
| A third sharpening of `CLAUDE.md` | P003: two produced no change |
| A POSIX shell hook | 3 ms instead of 80, but `cd`/`&&`/quoting parsing in `sh` is the code that gets quietly wrong, and it is the hardest to test |
| A standalone `.claude/hooks/*.py` | Faster to start, but a second home for what the repository enforces |
| Substring matching on the whole command | Rejects `grep flutter`; a guard with false positives on reading gets turned off |
| Also guarding `./gradlew` outside `backend/` | No recorded violation. A guard without evidence is a rule the harness now has to be right about |

## Files to Modify

| File | Why it changes |
| --- | --- |
| `bin/cairn_lib/guard/command.py` | New. The pure analysis: `Segment`, `Violation`, `segments()`, `inspect()`. No I/O, no JSON, no repository access beyond the root it is given |
| `bin/cairn_lib/guard/payload.py` | New. Reading the hook JSON off a stream and rendering the deny object. Both directions of the harness contract in one place, so `command.py` never sees a dict |
| `bin/cairn_lib/guard/cli.py` | New. `add_group()`, the `bash` handler, the reason text |
| `bin/cairn_lib/guard/__init__.py` | New. Re-exports the group's public names, as `task/__init__.py` does |
| `bin/cairn_lib/cli.py` | `GROUPS` gains the guard group, and the docstring gains its line. The only change the top level needs |
| `bin/cairn` | Docstring: the group and its usage |
| `bin/README.md` | The group table, the planned command tree (which has no `guard` yet), and a section on the `PreToolUse` hook beside the commit-hook one |
| `bin/doc/guard.md` | New. What is rejected and what is not, how the effective directory is derived, what the guard cannot see, and how the maintainer inspects or disables it |
| `bin/tests/test_guard.py` | New. The table of commands above, the cwd walk, the payload contract, the silent passes |
| `.claude/settings.json` | New, tracked. `PreToolUse` on `Bash` running `$CLAUDE_PROJECT_DIR/bin/cairn guard bash` |
| `CLAUDE.md` | The commands stay; the enforcement clause goes, replaced by one pointer to the guard |
| `README.md` | The "Working in this repository" section names the second guard beside the commit hook |

## Task Checklist

1. `bin/cairn_lib/guard/command.py`: segmentation, the cwd walk with
   subshell push/pop, and `inspect()` returning a `Violation | None`.
2. `bin/tests/test_guard.py`: drive `inspect()` over the table — root,
   `frontend/`, a deeper directory, `cd backend &&`, `cd $VAR &&`, a
   subshell, `fvm dart format .`, bare `flutter`, `grep flutter`,
   `echo "dart"`, a pipeline, a heredoc.
3. `bin/cairn_lib/guard/payload.py` + `cli.py`: stdin to verdict to
   stdout, wired into `GROUPS`.
4. Extend the tests through `main(["guard", "bash"])` with a payload on a
   redirected stdin: deny shape, allow silence, non-`Bash` tool,
   unparsable input.
5. `.claude/settings.json`, then **verify the contract against a real
   session**: `fvm flutter test` at the root is refused with the reason
   visible, `cd frontend && fvm flutter --version` is not. If
   `permissionDecision: deny` is not honoured by this Claude Code
   version, fall back to exit code 2 with the reason on stderr and record
   which one worked in `bin/doc/guard.md`.
6. Time it: `time bin/cairn guard bash < payload.json` on an unrelated
   command, under 150 ms.
7. Docs: `bin/doc/guard.md`, `bin/README.md`, `bin/cairn`, `README.md`.
8. `CLAUDE.md`: drop the enforcement clause, keep the commands, point at
   the guard in one line.
9. `50-result.md`, and the Friction section — this task is P003's first
   harness guard, and what the hook contract cost to establish is exactly
   what the next one should not pay again.

## Boundaries

- **Do not touch `bin/cairn_lib/task/` or `roadmap/`.** The guard reads no
  records; it shares only `REPOSITORY_ROOT`.
- **Do not add anything to `.githooks/pre-commit`.** A wrong Bash call is
  not a wrong commit, and `task check` must keep its single job.
- **Do not import YAML, the roadmap loader, or git into the guard path.**
  Its cost is paid on every Bash call in every session.
- **Do not match on the command string as a whole.** Only the first word
  of a segment decides. A guard that rejects `grep -rn fvm doc/` will be
  disabled within a day, and then it guards nothing.
- **Do not exit non-zero, ever, from `guard bash`.** Deny is a payload;
  every other outcome is silence.
- **Do not extend the scope** — no `gradlew`, no `npm`, no `python`. The
  guard covers what P003 recorded plus the second half of the same
  `CLAUDE.md` line, and nothing else.
- **Do not edit `frontend/CLAUDE.md` or `frontend/README.md`.** They
  document commands run from inside `frontend/`, where the rule does not
  bind, and their `fvm` lines are correct as they stand.
- **Do not touch `doc/principles/P003-*.md`.** It already names this task
  under `derives`.
- **Do not rewrite `.claude/settings.json` beyond this hook.** It is a new
  tracked file every worktree will read; one key, one purpose.

## Definition of done

```sh
python3 -m unittest discover -s bin/tests          # all green

# rejected, with the corrected command in the reason
echo '{"tool_name":"Bash","cwd":"'"$PWD"'","tool_input":{"command":"fvm flutter test"}}' \
  | bin/cairn guard bash                           # deny + "cd frontend && fvm flutter test"
echo '{"tool_name":"Bash","cwd":"'"$PWD"'","tool_input":{"command":"cd frontend && flutter analyze"}}' \
  | bin/cairn guard bash                           # deny + "cd frontend && fvm flutter analyze"

# allowed, silently
echo '{"tool_name":"Bash","cwd":"'"$PWD"'","tool_input":{"command":"cd frontend && fvm flutter test"}}' \
  | bin/cairn guard bash                           # no output, exit 0
echo '{"tool_name":"Bash","cwd":"'"$PWD"'/frontend","tool_input":{"command":"fvm flutter test"}}' \
  | bin/cairn guard bash                           # no output, exit 0
echo '{"tool_name":"Bash","cwd":"'"$PWD"'","tool_input":{"command":"grep -rn \"flutter test\" doc/"}}' \
  | bin/cairn guard bash                           # no output, exit 0
echo 'not json' | bin/cairn guard bash             # no output, exit 0

# the latency gate
time (echo '{"tool_name":"Bash","cwd":"'"$PWD"'","tool_input":{"command":"ls"}}' \
  | bin/cairn guard bash)                          # under 150 ms

grep -n "must cd into frontend" CLAUDE.md          # returns nothing
git ls-files .claude/settings.json                 # tracked
```

Plus the one check no command settles: in a live session, `fvm flutter
test` from the repository root is refused and the reason is readable.

## Risks

| Risk | What would show it |
| --- | --- |
| The payload's `cwd` does not follow the Bash tool's own working directory, so an already-`cd`-ed shell is rejected | A live session: `cd frontend` in one call, `fvm flutter test` in the next. Accepted by the fail-closed decision — the reason carries the fix, so it costs one retry |
| `permissionDecision: deny` is not honoured by this Claude Code version | Step 5. The fallback is exit 2 with the reason on stderr, which the harness has always fed back |
| Project hooks need the maintainer's approval before they run, per worktree | The guard is inert until then. Verify with `/hooks` in one worktree and say so in `README.md` |
| Indirection the guard cannot see — `bash -c "flutter test"`, `xargs`, a script that shells out | Not fixed, documented in `bin/doc/guard.md`. It catches what an agent types, which is where the evidence is |
| 80 ms of Python on every Bash call across four worktrees | Measured, under the gate. If it ever bites, the group is one module and a shell reimplementation is mechanical |
