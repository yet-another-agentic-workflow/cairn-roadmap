# Fix seven small tool frictions from the October retro

# Abstract

Seven small frictions in cairn and roady, each cheap on its own. The
maintainer asked for them to be worked as one pass rather than seven
sessions. Six came out of the retro; the seventh is cairn's half of
F078, added by the lead.

# Context

Items 1–7 recurred across tasks in keepclone's friction inbox. The
retro of 2026-10-03 judged each and the maintainer approved the change
named. Item 8 was found while preparing F078.

```yaml
1_context_path_forms:
  what: "cairn context answers 'outside every registry' for an absolute
         path inside a worktree, and for a path given from a component
         directory (cd frontend && cairn context lib/...), with nothing
         saying the path form is the cause"
  seen_in: [F062, F127]
  reproduced: "bin/tests/project: an absolute path, and notes/note.dart
               from lib/, both answer 'outside every registry'"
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
         worktree of the same repository, and the correction points
         back at the session's own tree"
  seen_in: [B031, F086, F101, U007, B071, session F122]
7_pkill_guard:
  what: "pkill -f <pattern> matches the shell running it, whose command
         line holds the pattern, and kills it; B109 lost its edits"
  seen_in: [F106, B109]
8_store_from_a_nested_worktree:
  what: "from a worktree under <repo>/.claude/worktrees/<name>/, a
         relative path that leaves the checkout resolves against that
         worktree: `cairn friction store` prints
         <repo>/.claude/worktrees/friction, and `cairn context` hands
         its own wrong store to roady as --roadmap, overriding roady's
         answer"
  seen_in: "F078's preparation; reproduced from this repository's own
            nested worktree"
  rule: "F078's, for roady: a relative path that leaves the checkout
         resolves against the main worktree, the first record of
         `git worktree list --porcelain`; one inside the checkout stays
         each worktree's own; an absolute path is untouched; no git, or
         a bare main, resolves as today. cairn follows it with its own
         code — it does not import roady"
```

Item 7 is a guard and counted with item 6 as one guard change.

Item 5 is built on F078: after it, every roady subcommand takes
`--roadmap` from the parser class, so `roadmap search` declares none of
its own.

# Goal

Each of the frictions above stops happening.

# Acceptance Criteria

- `cairn context` gives the same answer for a repository-relative path,
  an absolute path inside the checkout, and a path relative to the
  current directory; a path outside the checkout is refused by name.
- `cairn context` over several paths prints what they share once, and
  over one path prints what it prints today.
- `cairn skills path <a roady skill>` names the roady command that
  prints it.
- `cairn friction list` reads skill and origin from the file name and the
  date from the file when the frontmatter is missing, and warns about
  nothing it could read; `doc/friction/00-RULES.md` says the frontmatter
  is optional.
- `roady roadmap search <term>` prints the id and title of each task
  whose files hold the term, and the store it searched.
- Every answer of `cairn guard bash` about the toolchain — letting a
  call run or suggesting a correction — uses the pins of the checkout
  the command runs in, for any worktree of the repository the hook
  belongs to: `fvm` runs in that worktree's pin, and a refused bare
  `flutter` or `dart` there is corrected into that worktree's pin, not
  the hook's checkout. (Widened by the maintainer, 2026-10-03: the first
  wording named only `fvm`, which left the correction of a bare call
  pointing into another checkout.)
- `cairn guard bash` refuses `pkill -f` and `pgrep -f` with a pattern
  that matches the call's own command line.
- From a worktree under `<repo>/.claude/worktrees/<name>/`,
  `cairn friction store` prints the same store as the main checkout,
  and the store `cairn context` hands roady is the main checkout's. A
  path declared inside the checkout stays each worktree's own.

# Evidence

- keepclone friction ledger, pass 2026-10-03; the origins per item are above.
- Item 8: F078's plan, "cairn's half"; `cairn friction store` run from
  this repository's nested worktree printed `.claude/worktrees/friction`.
