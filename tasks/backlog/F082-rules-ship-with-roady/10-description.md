# Ship roady's workflow rules with roady, not a copy in each store

# Abstract

`instructions.md` and `00-RULES.md` sit in every store as byte-identical
copies, though most of what they say describes roady's behaviour. Each
change to roady has to be mirrored into every store by hand, and a copy
that is missed describes a roady that no longer exists.

# Context

On 2026-10-03 the copies in cairn's store and keepclone's store had no
diff line between them. F080 and F077 each change what the rules must
say (`task start`, accept for work already on main, `place` committing,
what the commands stage and commit); until this task lands, the lead
mirrors each such edit into both stores.

The maintainer had kept both copies because it was unclear whether any
rule is keepclone's own or holds for every project. A single source of
truth needs the rules to live in the tool; how an agent then learns
them is the open part.

```yaml
shapes_weighed:
  tool_owns_store_points: >
    roady ships the rules and a command prints them (as `skills path`
    does for skills); the store keeps only what is the project's own,
    and a line naming the command. One source, versioned with the code
    it describes. A board cannot be read without roady installed.
  generated_copy: >
    roady writes or refreshes the store's copy. Readable in the store,
    but two copies again, with a sync step that can be forgotten.
  drift_check: >
    both copies stay; `task check` warns when the store's differs from
    roady's. Smallest; still a duplicate.
leaning: tool_owns_store_points
```

# Goal

roady's workflow rules have one home, in roady, and every project's
agents find them through a roady command; a store holds only the rules
that are its project's own.

# Acceptance Criteria

- Each rule in today's `instructions.md` and `00-RULES.md` is judged
  roady's or the project's, and the judgement is recorded.
- A roady command prints roady's rules; the skills and CLAUDE.md files
  that send an agent to the store's copy name the command instead.
- cairn's and keepclone's stores hold only their own rules, and no text
  in either repeats one of roady's.

# Evidence

- 2026-10-03, the v0 lead: the store-rule edits F080 and F077 need had
  to be made twice, in two stores, by hand.
- F080's and F077's preparations found rules both copies carried that
  the code had already made false (accept amends the tip; no command
  stages or commits on the maintainer's behalf).
