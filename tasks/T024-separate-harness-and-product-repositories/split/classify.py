#!/usr/bin/env python3
"""Which repositories each commit touches, and which ones span both.

A commit spanning the harness/product divide becomes two commits, one
in each repository, and each needs a message describing what its own
half did. This finds them and prints the list; the messages themselves
are judgement and are written by hand into ``messages.py``.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from derive import (  # noqa: E402
    CAIRN,
    CAIRN_ROADMAP,
    KEEPCLONE,
    KEEPCLONE_ROADMAP,
    harness_task_ids,
    sets_for,
)

# Which side of the divide each repository is on. A commit is "spanning"
# when it wrote to both sides — that is the one a single message cannot
# describe once the two are apart.
HARNESS = {CAIRN, CAIRN_ROADMAP}
PRODUCT = {KEEPCLONE, KEEPCLONE_ROADMAP}


def commits() -> tuple[str, ...]:
    listed = subprocess.run(
        ["git", "log", "--format=%H", "--reverse", "main"],
        capture_output=True, text=True, check=True)
    return tuple(line for line in listed.stdout.splitlines() if line)


def files(sha: str) -> tuple[str, ...]:
    listed = subprocess.run(
        ["git", "show", "--name-only", "--format=", "-z", sha],
        capture_output=True, text=True, check=True)
    return tuple(name for name in listed.stdout.split("\0") if name)


def subject(sha: str) -> str:
    return subprocess.run(["git", "log", "-1", "--format=%s", sha],
                          capture_output=True, text=True,
                          check=True).stdout.strip()


def main() -> int:
    root = Path(subprocess.run(["git", "rev-parse", "--show-toplevel"],
                               capture_output=True, text=True,
                               check=True).stdout.strip())
    harness_ids = harness_task_ids(root)
    counts: dict[str, int] = {}
    spanning = []
    for sha in commits():
        where = set()
        for path in files(sha):
            where.update(sets_for(path, harness_ids))
        key = "".join(sorted(_letter(name) for name in where))
        counts[key] = counts.get(key, 0) + 1
        if where & HARNESS and where & PRODUCT:
            spanning.append((sha, key, subject(sha)))

    for key in sorted(counts, key=lambda k: -counts[k]):
        print(f"{key:6} {counts[key]:4}")
    print(f"\n{len(spanning)} commits span the divide:\n")
    for sha, key, line in spanning:
        print(f"{sha[:12]}  {key:5}  {line}")
    return 0


def _letter(name: str) -> str:
    return {CAIRN: "C", CAIRN_ROADMAP: "c",
            KEEPCLONE_ROADMAP: "k", KEEPCLONE: "K"}[name]


if __name__ == "__main__":
    sys.exit(main())
