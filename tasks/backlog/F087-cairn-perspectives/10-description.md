# Give cairn its own perspective files, so its RFCs can be reviewed

# Abstract

An RFC is reviewed by a fresh agent from the project's perspectives:
short files saying what the user, engineering, cost and vision
perspectives care about. cairn has none, so `rfc-review` cannot run on
an RFC in cairn, and every RFC here needs the maintainer.

# Context

F084 built the review and deliberately wrote no perspective files for
cairn: a vision file sets the direction of the product, which is the
maintainer's. The fixture project has four example files. A
perspective file changes only through an RFC the maintainer reviews,
so the first set comes in the same way. keepclone has none either;
that is keepclone's own step.

# Goal

cairn has perspective files the maintainer has signed off, and an RFC
in cairn can be reviewed by an agent before it reaches them.

# Acceptance Criteria

- An RFC proposes the first set of perspective files for cairn, with
  the maintainer as a required reviewer, and is accepted.
- The files are in the place `roady rfc perspective` reads.
- One RFC in cairn has been reviewed with `rfc-review` from them.

# Evidence

- F084's plan, veto row 13, and its result.
