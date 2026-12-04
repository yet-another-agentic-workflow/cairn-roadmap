# Refuse a commit that carries a home path or a device serial

# Abstract

Tools print absolute paths, and agents copy them into logs, results and
commit messages, so the maintainer's username, folder layout and phone
serial end up in repositories that are about to be published. On
2026-12-04 four histories were rewritten to take them out; nothing stops
them coming back with the next commit. A check that refuses such a commit,
and names what to write instead, keeps the published repositories clean
without anyone having to remember.

# Context

On 2026-12-04 the histories of keepclone, its store, cairn and cairn's
store were rewritten before publishing on GitHub. Home paths became one
placeholder per project folder, `{keepclone}/…` and `{cairn}/…` (for
example `{keepclone}/roadmap`, `{keepclone}/agent2`, `{cairn}/cairn`);
paths of tools under the home directory became `~/…`; the phone's serial
was removed and the phone is named by its model. The tooling and the
review lists of that rewrite are local and unpublished.

The leaks are not careless writing. `roady roadmap store`, the hooks and
other commands print absolute paths, and an agent quoting their output
in `40-log.md` quotes the path. Claude Code's own folder names encode the
path as well (`~/.claude/projects/-home-<user>-…`).

Commits happen in four kinds of place, and today none of them looks at
content:

```yaml
checkouts:   keepclone's pre-commit runs roady task check, cairn adr check,
             cairn arch check; cairn's runs its two suites and adr check
stores:      core.hooksPath is .githooks, but no hook exists; roady commits
             through commit_paths (repository.py), a plain `git commit`
friction:    two repositories since 2026-12-04, with no hook; agents write
             reports as files and nothing commits them yet
```

Decided in the session that filed this task:

* Decided: the placeholders are the ones above; the refusal names the
  one to use.
* Decided: a serial is never written into a published repository, not
  even as the pattern the check looks for. The list of serials is local,
  unpublished configuration.
* Decided: references to commits that are on no branch (task states
  before landing) are an accepted gap, not this task's concern.

Defaults taken here, open to veto:

* What is refused: the committing user's own home directory (from
  `$HOME`) and its encoded form `-home-<user>-`, plus every string on the
  local list. Not a generic `/home/*` pattern, so a document that writes
  `/home/<user>` as an example still commits.
* Only lines a commit adds are read, not the whole tree.
* The replacement named for a path under a project folder is
  `{<name of the folder that holds the main worktree and its store>}/…`;
  for any other path under the home directory it is `~/…`.

# Open questions

1. Where does the local list live: an untracked, ignored file in each
   repository (for example beside `.cairn/cairn.yml`), or one file per
   user outside every repository?
2. How are a store's commits checked: a hook in the store's `.githooks/`,
   which git already looks in, or roady running the check inside
   `commit_paths` before it commits?
3. Are the friction repositories in scope now, or with the task that
   decides who commits friction reports?

# Goal

A commit that would add the committer's home directory, its encoded
form or a listed serial is refused in every place the workflow commits,
with a message saying which file and line, and what to write instead.

# Acceptance Criteria

- In a checkout, a commit whose staged change adds a line containing the
  committer's home directory is refused. The message names the file, the
  line and the placeholder to use.
- The same holds for the encoded form and for a string on the local list.
- No tracked file of any repository contains a listed string; the check's
  own tests use a fake home directory and a fake serial.
- roady's commits to a store (`task new`, `place`, `ready`, `accept`) run
  the same check and refuse the same way.
- Without a local list the home-directory check still runs, and the
  output says that no serials are configured, rather than passing
  silently.
- A change without such content commits exactly as before; the existing
  checks in both hooks are unchanged.
- A checkout without the tools on the `PATH` still commits, saying so, as
  the hooks do today.
- `doc/toolbox.md` has a row for the check, and the placeholder
  convention is written down where an agent writing a record will find
  it.

# Evidence

- The scan before the 2026-12-04 rewrite found 783 home-path
  occurrences and 33 serial occurrences across the four repositories and
  the two friction folders. No check had refused any of them.
- During a commit in keepclone on 2026-11-26, the pre-commit hook printed
  the store's absolute path (`Store: /home/<user>/…`): the tools
  themselves produce what an agent then copies.
- Both stores set `core.hooksPath` to `.githooks`, and neither has a hook
  there.
