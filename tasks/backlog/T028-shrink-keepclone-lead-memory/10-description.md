# Shrink keepclone's lead memory to what is keepclone's own

# Abstract

The `milestone-lead` skill now carries the general rules of keepclone's
memory file `how-a-lead-works.md`. The memory file still holds all 69
rules, so a keepclone lead loads the general ones twice, and the two
texts can drift apart.

# Context

This is the maintainer's step. The file is in keepclone's memory
(`~/.claude/projects/{keepclone}-keepclone/memory/`),
which a cairn lead does not shrink on its own. The archived task F085
has the table in its `50-result.md`: every rule M01 to M69 as moved
(46), stays as keepclone's own (19) or dropped (4).

One exception stands, allowed by the maintainer on 2026-10-05 and
written into the memory file: `screenshots/phone-checks-<sha>.md`
stays until the in-flight phone checks and the open decisions are
checkpointed. Then the open phone steps and the decisions in
`decisions-for-maintainer-2026-09-24.md` move into keepclone's store as
RFCs and both files are removed.

# Goal

keepclone's lead memory holds only what is keepclone's own (cargo
targets, devices, the fvm guard) and one line naming the
`milestone-lead` skill.

# Acceptance Criteria

- The memory file holds the 19 rules that stay and names the skill.
- The phone-checks exception is ended or still marked as one.
- A keepclone lead's kickoff names the skill, not the memory file's
  general rules.

# Evidence

- F085's result: the rule table.
