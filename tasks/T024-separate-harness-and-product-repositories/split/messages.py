#!/usr/bin/env python3
"""The commit messages that stop being true when the repository splits.

Four, and only four. The test is the one the done gate uses: after the
split, no message in the harness repositories may name a product path,
and no message in the product repositories may name a harness module.
Only the harness side fails it, and only where a commit described the
tool by naming the project it was built against.

Everything else is left alone. A message that says *why* the work was
done, or names the tool a project uses, is true in either repository —
159 of 178 are untouched by the plan's count, 174 of 181 by this one. A
sweep over all of them is how a history becomes fiction.

The replacements are fragments rather than whole messages, so a rewrite
cannot quietly drop a paragraph. Each one is asserted to be present
before anything runs.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

# sha -> (what it says now, what it says in the harness repositories).
# The measurements stay: "197 cross-slice imports on the client" is
# evidence, and evidence is not a path.
HARNESS_SIDE = {
    "f46da8da3c48": [
        ("reads every import under frontend/lib and backend/src/main, "
         "resolves it\nto the slice that owns it",
         "reads every import under the source roots the registries "
         "declare,\nresolves it to the slice that owns it"),
    ],
    "e3a37aaa1b84": [
        ("Two\nregistries now hold it as data -- frontend/doc/slices/ and\n"
         "backend/doc/slices/, one directory per slice, a meta.yml a "
         "program\nreads beside a page a person reads -- against one "
         "schema at the root.",
         "Two\nregistries now hold it as data, one per component, each a "
         "directory\nper slice, a meta.yml a program reads beside a page "
         "a person reads\n-- against one schema at the root."),
    ],
    "ce4eeabeaa": [
        ("The registry moves next to the code it describes: "
         "frontend/doc/slices/\nand backend/doc/slices/, with one schema "
         "and the C4 mapping at the root.",
         "The registry moves next to the code it describes: one "
         "directory per\ncomponent, with one schema and the C4 mapping "
         "at the root."),
    ],
    "e164a945efad": [
        ("CLAUDE.md said fvm runs from frontend/ and was sharpened twice",
         "The project's rules said fvm runs from its client directory "
         "and were\nsharpened twice"),
        ("command carrying a working directory, and refuses fvm outside\n"
         "frontend/, fvm where the directory cannot be established",
         "command carrying a working directory, and refuses fvm outside\n"
         "that directory, fvm where the directory cannot be "
         "established"),
    ],
}

# Nothing on the product side fails the gate: no message names a harness
# module. Several name the tool — `bin/cairn`, `roadmap.py` — and those
# stay, because a project's commit saying which tool it used is true.
PRODUCT_SIDE: dict = {}


def message_of(sha: str) -> str:
    return subprocess.run(["git", "log", "-1", "--format=%B", sha],
                          capture_output=True, text=True,
                          check=True).stdout


def pairs(side: dict) -> list[list[str]]:
    """Every replacement, checked against the message it is about."""
    found = []
    for sha, replacements in side.items():
        message = message_of(sha)
        for old, new in replacements:
            if old not in message:
                raise SystemExit(
                    f"{sha}: the fragment to replace is not in the "
                    f"message:\n{old}")
            found.append([old, new])
    return found


def main() -> int:
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "message-maps")
    out.mkdir(exist_ok=True)
    (out / "harness.json").write_text(
        json.dumps(pairs(HARNESS_SIDE), indent=2), encoding="utf-8")
    (out / "product.json").write_text(
        json.dumps(pairs(PRODUCT_SIDE), indent=2), encoding="utf-8")
    print(f"harness: {len(pairs(HARNESS_SIDE))} replacements")
    print(f"product: {len(pairs(PRODUCT_SIDE))} replacements")
    return 0


if __name__ == "__main__":
    sys.exit(main())
