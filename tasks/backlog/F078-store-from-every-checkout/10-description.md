# Find the store from every checkout, with one flag every command takes

# Abstract

roady loses the store from a worktree that sits inside the checkout, and
each command takes a different set of flags for naming it, so agents
learn the rules by trial and a commit can be blocked outright.

# Context

`.cairn/roady.yml` says `store: ../roadmap`, resolved from the checkout.
That holds for worktrees beside the repository. Claude Code puts its
worktrees two levels inside it (`<repo>/.claude/worktrees/<name>/`),
where `../roadmap` names nothing. There, `roady roadmap store` prints a
missing directory, `roady task path` fails, and the pre-commit hook's
`roady task check` fails, so **no commit can be made from that worktree**
(U008). The sessions worked around it with a symlink or with
`--roadmap <abs path>` on every call.

The override does not cover the commands evenly:

```yaml
task path:     takes --roadmap, only after the subcommand; prints the
               path and still exits 2 when the flag comes first (T024)
roadmap status: takes it
task check:    takes none; refuses to run inside the store ("a store
               rather than a working tree"); takes no task id, and on
               `roady task check <ID>` answers argparse's usage line
task place:    takes none (B081 edited the milestone order by hand)
task organize: takes none (T065)
skills path:   takes none
roady --roadmap <store> <group> ...: "invalid choice"
```

A board-wide `task check` run from a worktree answers `no findings`
without saying which store it read (F114, F120), which reads as success
whether or not it saw the right board.

The keepclone ledger dismissed "task check takes no id" on 2026-08-22 at
one origin. It has since been hit in ten.

# Goal

Every roady command finds the store from any checkout of the repository,
wherever its worktree sits, and every command names the store the same
way.

# Acceptance Criteria

- From a worktree under `<repo>/.claude/worktrees/<name>/`,
  `roady roadmap store` prints the same store as the main checkout, with
  no flag and no symlink.
- Every subcommand accepts `--roadmap <path>`, before or after the
  subcommand, and exits 0 when it succeeds.
- `roady task check` runs from the store directory as well as from a
  checkout, prints the store it read, and takes an optional task id that
  limits its findings to that task.
- The pre-commit hook passes from a worktree inside the checkout.

# Evidence

- keepclone friction ledger, pass 2026-10-03: about 38 origins. Store not found: U007, U008, T099, F117, B109.
  `--roadmap` uneven: F112, F113, T024, B070, B081, B115, T065, F114,
  F116, F120, F125, B102, B105, B119, B133, B104, F149, B120. Refuses in
  the store: F104, D023, B070, B133, B104, task-create 2026-09-24,
  2026-09-26, 2026-09-27. Takes no id: B024, B012, F057, B030, F027,
  F110, F126, T090, B180, task-create 2026-09-26.
- The keepclone lead's memory carries the workaround as a rule:
  "`roady task check` takes no id and no `--roadmap`; read commands take
  `--roadmap` after the subcommand".
