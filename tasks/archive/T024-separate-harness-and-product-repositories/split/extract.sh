#!/bin/sh
# Extract the four repositories from a clone of this one.
#
#   extract.sh <source-repo> <work-dir> <sets-dir> <message-maps-dir>
#
# Nothing here touches the source: each repository is a fresh clone that
# filter-repo then reduces to its own paths. Run the partition check
# first — this script assumes the sets it is given are total and
# disjoint but for the declared duplicates, and cannot tell if they are
# not.
set -eu

SOURCE=$(realpath "$1")
WORK=$(realpath "$2")
SETS=$(realpath "$3")
MAPS=$(realpath "$4")

callback() {
    cat <<PYTHON
import json, pathlib
_pairs = json.loads(pathlib.Path("$1").read_text())
for _old, _new in _pairs:
    message = message.replace(_old.encode(), _new.encode())
return message
PYTHON
}

extract() {
    name=$1
    map=$2
    shift 2
    echo "--- $name"
    rm -rf "$WORK/$name"
    git clone --no-local --quiet "$SOURCE" "$WORK/$name"
    ( cd "$WORK/$name"
      git filter-repo --quiet --force \
          --paths-from-file "$SETS/$name.txt" \
          --message-callback "$(callback "$MAPS/$map")" \
          "$@" )
    echo "    $(cd "$WORK/$name" && git rev-list --count HEAD) commits, \
$(cd "$WORK/$name" && git ls-files | wc -l) files"
}

# cairn, with roady nested inside it. Order matters: filter-repo takes
# the first rename whose prefix matches, so the longer paths come first.
extract cairn harness.json \
    --path-rename bin/roady_lib/:roady/bin/roady_lib/ \
    --path-rename bin/roady_tests/:roady/bin/tests/ \
    --path-rename bin/doc/roadmap.md:roady/doc/reference/roadmap.md \
    --path-rename bin/doc/task.md:roady/doc/reference/task.md \
    --path-rename bin/roady:roady/bin/roady \
    --path-rename bin/doc/:doc/reference/ \
    --path-rename bin/README.md:README.md \
    --path-rename doc/roadmap/skills/design-sparring.md:skills/design-sparring.md \
    --path-rename doc/roadmap/skills/:roady/skills/ \
    --path-rename doc/principles/P002-four-kinds-of-content.md:roady/doc/principles/P002-four-kinds-of-content.md

extract cairn-roadmap harness.json --path-rename doc/roadmap/:
extract keepclone-roadmap product.json --path-rename doc/roadmap/:
extract keepclone product.json
