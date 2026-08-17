# Log

## The shell parser the plan did not name

The plan says "segment the command on `&&`, `||`, `;`, `|` and newlines"
and leaves the tokenizer open. `shlex` is the obvious candidate and does
not fit: with `punctuation_chars=True` it splits operators correctly but
treats a newline as ordinary whitespace, so a two-line command merges
into one segment and the `cd` silently applies to a command that never
saw it. Removing `\n` from `shlex.whitespace` makes it part of a word
instead of a separator, which is worse.

So `command.py` carries a hand-written scanner, ~50 lines: quotes,
backslash escapes, `$(…)` and backticks kept inside their word, and the
operators as tokens. It is the piece with the most edge cases and the
one the tests spend most of their table on.

## The correction is relative to the hook's cwd, not to the violation

The plan's done gate expects `cd frontend && flutter analyze` to be
answered with `cd frontend && fvm flutter analyze` — a correction that
keeps the `cd`, although the effective directory at the offending
segment already *is* `frontend/`. Building the prefix from the effective
directory would have dropped it and produced `fvm flutter analyze`,
which fails when the agent sends it back from the repository root.

The rule that makes both cases right: the correction is a command the
agent will send from where the tool call started, so the prefix is
derived from the **hook payload's `cwd`** — nothing when that is
`frontend/` itself, `cd frontend && ` from the root, `cd ../frontend && `
from `backend/`, and the absolute path when the cwd is unknown or
outside the repository.

## "The first word of a segment" was one word too literal

The plan says the first word of a segment decides. Taken literally,
`time fvm flutter test` from the repository root reads as a call to
`time` and passes — the exact violation the guard exists for, with four
characters in front of it. So the rule became *the first word that is
not a prefix*: an assignment, a `(`, or one of `time`, `do`, `then`,
`else`, `elif`, `!`, `exec`, `command`, `env`, `nohup`.

The boundary it does not cross is the plan's: nothing new is *matched*,
only what is skipped on the way to the word that was always the subject.
`grep fvm` still passes.

Dropping the prefix is also what forced the correction to be rebuilt
from the program word rather than from the whole segment. Inserting the
pin at the front of `do dart format "$f"` would have produced `fvm do
dart format "$f"` — a suggestion that does not run.

## Heredoc bodies are data

`bash <<'EOF'` … `EOF` puts lines that start with `flutter` in the
command string without running them there. Splitting on newlines would
have made every such line a segment and rejected the call — exactly the
false positive the plan's boundary forbids. The scanner drops heredoc
bodies before segmenting.

## The live check the executing session cannot make

Checklist step 5 asks for the contract verified against a real session.
It could not be closed from inside the session that wrote the file:
Claude Code loads project hooks at session start and asks the maintainer
to approve them per worktree, so `fvm --version` from the repository root
still ran here — with the `Can't load Kernel binary` error that is the
whole evidence for this task.

What was verified instead: every payload of the done gate by hand, and
that the installed Claude Code (2.1.233) carries `hookSpecificOutput`,
`permissionDecision` and `permissionDecisionReason` in its binary, so
the deny shape is the one this version reads. The end-to-end refusal is
the maintainer's first session after approving the hook, and if it does
not fire, the fallback the plan names — exit 2 with the reason on
stderr — is a change to `cli.py`'s handler and one section of
`bin/doc/guard.md`.
