# Log

Execution of D011, on branch `doc/D011-a-toolbox-page`.

## The diff-stat gate decided the sentence

`git diff --stat bin/doc/` is in the done gate as *3 files, 3 insertions,
0 deletions*, which is a tighter constraint than it looks. One added line
per file, and no edit to an existing one: a standalone paragraph needs a
blank line around it, which is two insertions, and appending to the end of
the last line is an insertion plus a deletion. The only shape that
satisfies it is a new final line **inside** the opening paragraph — which
is what the plan asked for anyway ("states once, in its opening
paragraph"), and it holds the sentence to one physical line of about 72
characters. That is why the line reads

    The overview above this reference is [the toolbox](../../doc/toolbox.md).

rather than spelling out both halves of the boundary rule. All three
pages carry it identically.

## `assertIn` printed the whole page

The forward check first read `assertIn(f"bin/cairn {group} {command}",
text)`. unittest renders the haystack on failure, so a single missing row
printed the entire toolbox into the failure message and buried the one
line it was about. It is `assertTrue(needle in text, …)` with a message
naming the invocation instead. Worth knowing before writing the next
test that asserts over a document.

## What the deliberate failure showed

Renaming `place` to `situate` throughout the page failed both directions
at once, as intended. Renaming only the row's **heading** failed the
reverse direction alone — the examples underneath still carried
`bin/cairn task place`, so the forward walk stayed satisfied. That is the
right sensitivity: a row is its invocations, not its heading, and a
heading is where a page is most likely to be edited for prose reasons.

## A fifth skill gap, of the same kind as the four

The plan's gap table lists four. Closing them surfaced one more:
`task-split` §5 asks the agent to validate that "ids are unique", which
is exactly `bin/cairn task check`'s duplicate sweep — and it is a
question this checkout cannot answer alone, since the sweep reads every
branch and working tree. Closed here under the fourth acceptance
criterion rather than left as a follow-up, and the plan's table now
carries the row so it still describes the work.

## Two facts checked rather than assumed

* `roadmap status --details` shows `depends_on`, so
  `bin/cairn roadmap status -d | grep <ID>` is a complete answer to "who
  is waiting on this?" — plus the task's own line, which `task-update`
  now says.
* `overview` registers `task-overview` as an argparse alias, so
  `choices` maps two names onto one parser object. The dedupe is by
  `id(parser)`, and the page's mention of the old name passes the
  reverse scan because aliases resolve.
* The plan and the description both say twelve commands ship. The tree
  registers **ten** — three `roadmap`, six `task`, one `guard` — eleven
  names counting the `task-overview` alias. The page has a row for each
  of the ten, which is what the forward walk asserts; the count in the
  prose drove nothing and was left as the preparation wrote it.
