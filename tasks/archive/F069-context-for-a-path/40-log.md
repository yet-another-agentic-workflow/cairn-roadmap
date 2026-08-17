# Log — F069

## The plan missed the toolbox backstop

`bin/tests/test_toolbox.py` reads the parser tree as *groups holding
commands*, and `context` is neither: it is a group whose second token is a
path. Both halves of that test break on it, in opposite directions.

* Forward, `shipped_commands()` walks group → subcommand, so a group with
  no subcommands contributes nothing and the page is never asked for a row
  at all. The command that most needs a row would have been the one command
  the backstop could not see.
* Backward, the `INVOCATION` regex reads the two bare words after
  `bin/cairn`, so the toolbox's own example resolves to
  `("context", "frontend")` and fails as a command the tree does not
  register.

So the test learns what a bare-verb group is: it has to carry a
`bin/cairn <group>` row, and the token after it is an argument rather than a
command. That is one more changed file than the plan's list, and the plan
has been corrected to name it.

## Why the trap scan reads every markdown file, not only the roots

The format's own rule — a `trap:` block outside the scanned roots is a
finding rather than a silent miss — means the scanner cannot restrict
itself to the roots: it has to see the blocks it is about to call
misplaced. The two exclusions are carved out of the whole question instead,
so a block in a task directory or a design note is neither a trap nor a
finding. Both are working documents where a block is routinely quoted
rather than declared, and this task's own `30-plan.md` is the first
example.

The nesting that makes that safe is fence length: a ` ```yaml ` block
inside a ` ````text ` fence is content of the outer fence, and the scanner
tracks the run length rather than looking for three backticks. Without
that, every document explaining the format would register a trap nobody
wrote.
