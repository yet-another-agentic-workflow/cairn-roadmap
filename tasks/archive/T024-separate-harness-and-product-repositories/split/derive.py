#!/usr/bin/env python3
"""Derive the four path sets, and check they cover the tree.

    derive.py <output-directory>

The sets are written where they are asked for and never into the
repository: a list of task directories is a task named by its path,
which is the one thing `roady task check` refuses. The script is the
record; it is deterministic, so the sets are reproducible from it.

Nothing here moves a file. It reads ``git ls-files`` and the roadmap's
own metadata, assigns every tracked path to one of four repositories,
and refuses to print anything if a path lands in none — or in more than
one without being on the declared duplication list.

The duplication list is short and deliberate. A roadmap store has to be
readable on its own, so each store carries the schema and the rules it
is read against; three documents are written for two audiences and are
split by hand rather than moved. Everything else is in exactly one set.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import yaml

CAIRN = "cairn"
CAIRN_ROADMAP = "cairn-roadmap"
KEEPCLONE_ROADMAP = "keepclone-roadmap"
KEEPCLONE = "keepclone"

# The milestone whose tasks are the harness's own work.
HARNESS_MILESTONE = "v0"
HARNESS_EPIC = "E17"

# Read by whoever maintains a roadmap, in the store they maintain. Each
# store carries its own copy: a store that cannot be read without the
# tool's copy is not a store, it is half of one.
STORE_FORMAT = (
    "doc/roadmap/ROADMAP.md",
    "doc/roadmap/schema.yml",
    "doc/roadmap/00-RULES.md",
    "doc/roadmap/instructions.md",
    "doc/roadmap/task-meta.schema.json",
    "doc/roadmap/.gitignore",
)

# Written for two audiences, so they are split by hand into the
# repositories that need them rather than moved into one.
SPLIT_BY_HAND = {
    "doc/toolbox.md": (CAIRN, KEEPCLONE),
    "bin/README.md": (CAIRN,),
    "CLAUDE.md": (CAIRN, KEEPCLONE),
}

# The harness's own code, documentation and workflow.
CAIRN_PREFIXES = (
    "bin/",
    "doc/principles/",
    "doc/design-notes/",
    "doc/roadmap/skills/",
)


def tracked() -> tuple[str, ...]:
    listed = subprocess.run(["git", "ls-files", "-z"],
                            capture_output=True, text=True, check=True)
    return tuple(name for name in listed.stdout.split("\0") if name)


def harness_task_ids(root: Path) -> set[str]:
    """Every task id the harness milestone claims, from the task files.

    The milestone's own list is checked against this rather than used as
    the source: a task's ``milestone`` field is what ``roadmap status``
    reads, and a list that disagrees is a finding ``task check`` already
    reports.
    """
    found = set()
    for meta in (root / "doc" / "roadmap" / "tasks").rglob("00-meta.yml"):
        document = yaml.safe_load(meta.read_text(encoding="utf-8")) or {}
        if str(document.get("milestone", "")).strip() == HARNESS_MILESTONE:
            found.add(str(document.get("id", "")).strip())
    return found


def sets_for(path: str, harness_ids: set[str]) -> tuple[str, ...]:
    """Which repositories this path belongs to."""
    if path in SPLIT_BY_HAND:
        return SPLIT_BY_HAND[path]
    if path in STORE_FORMAT:
        return (CAIRN_ROADMAP, KEEPCLONE_ROADMAP)
    if any(path.startswith(prefix) for prefix in CAIRN_PREFIXES):
        return (CAIRN,)
    if path.startswith("doc/roadmap/"):
        return (_roadmap_set(path, harness_ids),)
    return (KEEPCLONE,)


def _roadmap_set(path: str, harness_ids: set[str]) -> str:
    """Which store one roadmap file belongs to."""
    parts = path.split("/")
    if parts[2] == "epics":
        return (CAIRN_ROADMAP if parts[3].startswith(HARNESS_EPIC)
                else KEEPCLONE_ROADMAP)
    if parts[2] == "milestones":
        return (CAIRN_ROADMAP
                if parts[3].startswith(f"{HARNESS_MILESTONE}-")
                else KEEPCLONE_ROADMAP)
    if parts[2] == "tasks":
        return (CAIRN_ROADMAP if _task_id(parts) in harness_ids
                else KEEPCLONE_ROADMAP)
    return KEEPCLONE_ROADMAP


def _task_id(parts: list[str]) -> str:
    """The id in a task path, whichever tier it sits in."""
    for part in parts[3:]:
        head = part.split("-")[0]
        if head[:1].isalpha() and head[1:].isdigit():
            return head
    return ""


def main() -> int:
    if len(sys.argv) < 2:
        print("usage: derive.py <output-directory>", file=sys.stderr)
        return 2
    sets = Path(sys.argv[1])
    root = Path(subprocess.run(["git", "rev-parse", "--show-toplevel"],
                               capture_output=True, text=True,
                               check=True).stdout.strip())
    harness_ids = harness_task_ids(root)
    assignment = {path: sets_for(path, harness_ids)
                  for path in tracked()}

    unassigned = [path for path, where in assignment.items() if not where]
    duplicated = {path: where for path, where in assignment.items()
                  if len(where) > 1}
    undeclared = {path for path in duplicated
                  if path not in SPLIT_BY_HAND and path not in STORE_FORMAT}
    if unassigned or undeclared:
        for path in unassigned:
            print(f"unassigned: {path}", file=sys.stderr)
        for path in sorted(undeclared):
            print(f"duplicated without a declaration: {path}",
                  file=sys.stderr)
        return 1

    for name in (CAIRN, CAIRN_ROADMAP, KEEPCLONE_ROADMAP, KEEPCLONE):
        paths = sorted(path for path, where in assignment.items()
                       if name in where)
        sets.mkdir(parents=True, exist_ok=True)
        (sets / f"{name}.txt").write_text(
            "\n".join(paths) + "\n", encoding="utf-8")
        print(f"{name:20} {len(paths):5} paths")
    print(f"{'tracked':20} {len(assignment):5} paths, "
          f"{len(harness_ids)} harness tasks, "
          f"{len(duplicated)} declared duplicates")
    return 0


if __name__ == "__main__":
    sys.exit(main())
