# Log

## It landed at 177 lines against a target of 120-160

Every acceptance criterion is one section, and the sections that could
have been cut are the ones the risk table exists to protect: the crossing
example, the three rules under the notation table, and the reason a claim
is *not* marked. Two rewriting passes took it from 196 to 186 by wording
alone, which is the tell that there was no fat left — the remaining
distance is content.

What did come out was duplication rather than prose: `Output` had been
restating step 4's three homes, and the routing block was carrying in
twelve quoted yaml lines what four table rows say.

## The routing in step 4 is a table because the wrap rule pays for it

A `>-` yaml value wraps at 80 like prose and needs a continuation indent;
a table row is exempt from that rule and holds `doc/principles/`, what
goes there and where its shape is defined on one line each. Same four
destinations, six lines instead of twelve, and the column headings say
what the yaml keys were spelling out.

## The key in `00-RULES.md` is `arguing_a_design:`

The header block aligns every value at one column, and the honest key —
`sparring_over_design:` — is 21 characters, one past what that alignment
allows. Naming the activity in the gerund the two task rows already use
keeps the change at the one row the plan asked for, instead of
re-indenting six.
