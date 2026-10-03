# Fix six small tool frictions from the October retro

# Abstract

Six small frictions in cairn and roady, each cheap on its own. The
maintainer asked for them to be worked as one pass rather than six
sessions.

# Context

Each item below recurred across tasks in keepclone's friction inbox. The
retro of 2026-10-03 judged each and the maintainer approved the change
named.

```yaml
1_context_path_forms:
  what: "cairn context answers 'outside every registry' for an absolute
         path inside a worktree, and for a path given from a component
         directory (cd frontend && cairn context lib/...), with nothing
         saying the path form is the cause"
  seen_in: [F062, F127]
2_context_repeats:
  what: "cairn context over several paths in one slice prints the same
         slice, reach, binds and read-next block once per path (29.8 KB
         for twelve paths)"
  seen_in: [F077, F086, B034]
3_skills_path_pointer:
  what: "cairn skills path task-prepare fails: the task skills are
         roady's. They are typed /cairn:task-prepare in a session, which
         invites the wrong tool"
  seen_in: [B143, B144, D022]
4_friction_frontmatter:
  what: "79 reports were written without the frontmatter 00-RULES.md
         asks for, and cairn friction list warns three times for each.
         The file name already carries skill and origin"
  seen_in: "about 70 origins; ledger revisit_if 'a fourth report' met"
5_roadmap_search:
  what: "task-create's duplicate search greps gen/tasks.csv, whose
         multi-line descriptions put most matches on a line with no id"
  seen_in: [task-create 2026-09-24, task-create 2026-09-27]
  note: "the ledger's search-against-the-wrong-board item weighed this
         same command and named another session's origin as the reason
         to reopen; these are two"
6_fvm_guard_other_checkouts:
  what: "cairn guard bash resolves the toolchain pins against the
         session's own checkout, so fvm is refused in every other
         worktree of the same repository"
  seen_in: [B031, F086, F101, U007, B071, session F122]
7_pkill_guard:
  what: "pkill -f <pattern> matches the shell running it, whose command
         line holds the pattern, and kills it; B109 lost its edits"
  seen_in: [F106, B109]
```

Item 7 is a guard and counted with item 6 as one guard change.

# Goal

Each of the frictions above stops happening.

# Acceptance Criteria

- `cairn context` gives the same answer for a repository-relative path,
  an absolute path inside the checkout, and a path relative to the
  current directory.
- `cairn context` over several paths prints what they share once.
- `cairn skills path <a roady skill>` names the roady command that
  prints it.
- `cairn friction list` reads skill and origin from the file name and the
  date from the file when the frontmatter is missing, and warns about
  nothing it could read; `doc/friction/00-RULES.md` says the frontmatter
  is optional.
- `roady roadmap search <term>` prints the id and title of each task
  whose files hold the term, and the store it searched.
- `cairn guard bash` lets `fvm` run in any checkout of the repository the
  hook belongs to, and refuses `pkill -f` and `pgrep -f` with a pattern.

# Evidence

- keepclone friction ledger, pass 2026-10-03; the origins per item are above.
