# A toolbox page: which command answers which question

# Abstract

E17 adds a dozen commands, and nothing tells the maintainer — or an agent —
which one to reach for.

# Context

The maintainer today uses two things: `roadmap status --sort milestone |
grep v1`, and asking an agent. That works while there is one tool. With
`accept`, `new`, `place`, `path`, `archive`, `adr`, `arch` and `context` it
does not, and the failure mode is not confusion but forgetting the tool
exists at all.

Agents have the mirror problem: they have been observed reaching for
`--help` to work out how to call something the skill should have named
outright. That is a symptom of a missing reference, not of a missing flag.

So one page serves both. There is no reason to hide it from agents — it is
their command reference, and reading it is cheaper than exploring.

F058 left two pages that already describe these commands by structure:
`bin/README.md` for the tool and its command tree, `bin/doc/roadmap.md`
for what each roadmap command answers. A page organised by question is
the third document over the same commands, so which one owns a command's
flags — and which one only links — was settled rather than assumed:
**`bin/doc/*.md` is the reference and keeps every flag; the toolbox is
front matter and carries none.**

Front matter means: what exists, why it exists, who it is for, and one or
two invocations you would actually type — parameters included, because an
example without them teaches nothing. It is not a flag list. A reader who
needs to know what a flag does follows the link on that row; a reader who
needs to know the tool exists at all never should have to.

The toolbox is not a `cairn` reference either. `cairn` is twelve of its
rows; the toolchains, the unittest suite, the two by-hand stack checks
and the two one-per-clone installs are the rest, because "which command
answers which question" is not a question about one tool.

# Goal

One page, organised by the question being asked rather than by the tool's
structure, covering every command run in this repository: what it exists
for, who it is for, and how it is used day to day.

# Acceptance Criteria

- `doc/toolbox.md` lists every command with the question it answers, why
  it exists, who it is for — maintainer, agent, or both — one or two
  day-to-day invocations with their parameters, and a link to the page
  that documents it in full. Not only `bin/cairn`: the frontend and
  backend toolchains, `python3 -m unittest discover -s bin/tests`,
  `backend/tool/smoke_test.py`, `frontend/tool/golden_path_check.py`, and
  the two installs (`task check --install-hook`,
  `docker compose up --build -d`) each have a row.
- A row marked for the agent says what the agent would otherwise do by
  hand. That is the row's whole point: a command is deterministic, fast
  and free of tokens where reasoning it out is none of the three (P001).
- It is linked from `README.md` and from `CLAUDE.md`. `CLAUDE.md` keeps
  its four toolchain command lines — the fvm guard exists because those
  were missed twice (P003) — and gains the link beside them.
- It is organised by question ("who is working on what?", "is the board
  still honest?"), not by subcommand tree.
- Each roadmap skill names the exact command for each of its steps, and
  points at `doc/toolbox.md` for what it does not cover, so no agent
  needs `--help` to follow a skill. This is P001 applied: a skill that
  asks an agent to work out what a command answers is a latent defect.
- A command without a row is treated as unshipped, and
  `bin/tests/test_toolbox.py` enforces it in both directions — every
  command in the real parser tree has a row, and every `bin/cairn` row
  names a command that exists. The test reads only.
- Only shipped commands get rows. `adr`, `arch`, `context` and
  `roadmap friction` are absent; `bin/README.md` keeps the planned tree.
- `doc/toolbox.md` and `bin/doc/*.md` do not both carry a command's
  flags. `bin/doc/*.md` is the reference, keeps every flag it documents
  today, and says so once. The toolbox enumerates nothing: it shows the
  day-to-day invocation and links to that reference, and it links to
  every one of the three pages.

# Evidence

Requested by the maintainer on 2026-08-17: *"damit ich nicht vergesse was
es sie gibt und wie ich das nutze"*, together with the observation that
agents inspect `--help` before using `bin/cairn`.

Scope, flag ownership, the treatment of planned commands, enforcement and
`CLAUDE.md`'s Commands block were settled with the maintainer on
2026-08-17, during preparation. Four skill gaps found in the same pass —
`task-split` never naming `task new`, `task-create` naming no way to
search the board, `task-execute` never naming `task accept`,
`task-update` naming none for finding referencing tasks — are what the
fourth criterion is measured against.
