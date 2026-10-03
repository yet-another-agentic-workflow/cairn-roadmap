# Find the store from every checkout, with one flag every command takes

# Abstract

roady loses the store from a worktree that sits inside the checkout, and
each command takes a different set of flags for naming it, so agents
learn the rules by trial and a commit can be blocked outright.

# Context

`.cairn/roady.yml` says `store: ../roadmap`, resolved from the checkout.
That holds for worktrees beside the repository. Claude Code puts its
worktrees two levels inside it (`<repo>/.claude/worktrees/<name>/`),
where `../roadmap` names `<repo>/.claude/worktrees/roadmap`. There,
`roady roadmap store` prints that missing directory, `roady task path`
fails, and a pre-commit hook running `roady task check` fails, so **no
commit can be made from that worktree** (U008). The sessions worked
around it with a symlink or with `--roadmap <abs path>` on every call.
keepclone's hook runs `task check`; cairn's own hook does not.

The override does not cover the commands evenly. Where `--roadmap` is
accepted, as of 2026-10-03:

```yaml
after the subcommand:
  - roadmap next, status, overview, store
  - task path, touching, deriving
nowhere:
  - task new, organize, place, check, ready, review, accept
  - skills list, path, install
before the group ("roady --roadmap X task path F001"):
  every command: "argument group: invalid choice", exit 2
between group and command ("roady task --roadmap X path F001"):
  every command: "argument command: invalid choice", exit 2
task check:
  refuses inside the store ("a store rather than a working tree");
  takes no task id, and `roady task check <ID>` answers
  "unrecognized arguments", exit 2
```

A board-wide `task check` run from a worktree answers `no findings`
without saying which store it read (F114, F120), which reads as success
whether or not it saw the right board.

The keepclone ledger dismissed "task check takes no id" on 2026-08-22 at
one origin. It has since been hit in ten.

**This change overturns a documented rule, on purpose.**
`roady/CLAUDE.md` ("Writing to a store"), `roady/README.md` and five
sentences in `roady/doc/reference/task.md` say the writing commands and
`check` take no `--roadmap`, and that `check` refuses in a store. The
third and fourth criteria below replace both rules; the plan lists the
documents it rewrites.

# Goal

Every roady command finds the store from any checkout of the repository,
wherever its worktree sits, and every command names the store the same
way.

# Acceptance Criteria

- From a worktree under `<repo>/.claude/worktrees/<name>/`,
  `roady roadmap store` prints the same store as the main checkout, with
  no flag and no symlink. A worktree beside the main checkout answers as
  it does today, and a store declared inside the checkout stays each
  worktree's own.
- Which repository a command works on is still the working directory's:
  from the nested worktree, `task check` scans that worktree's files and
  not the main checkout's.
- Every subcommand accepts `--roadmap <path>` before the group, between
  the group and the command, and after the command, and exits 0 when it
  succeeds; the store it names is the one read and, for a writing
  command, the one written.
- `roady task check` runs from the store directory as well as from a
  checkout, prints the store it read, and takes optional task ids that
  limit its findings to those tasks.
- A pre-commit hook running `roady task check` passes from a worktree
  inside the checkout.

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
- Reproduced at preparation in a scratch repository with a sibling
  store, a sibling worktree and one under `.claude/worktrees/`: the
  nested one printed `<repo>/.claude/worktrees/roadmap`, and a commit
  through a hook running `task check` exited 1 there and 0 from the
  other two.
