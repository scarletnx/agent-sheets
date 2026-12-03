#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 the agent-sheets contributors
# The repo verifies as it is, and each kind of damage on a copy of it is caught and named.
set -u
here=$(cd "$(dirname "$0")/.." && pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
fail=0
check() { if eval "$2"; then echo "ok   $1"; else echo "FAIL $1"; fail=1; fi; }
copy() { rm -rf "$work/r"; mkdir "$work/r"; cp -r "$here/scripts" "$here/sheets" "$work/r/"; }
run() { python3 -I "$work/r/scripts/sheets.py" verify > "$work/out" 2>&1; echo $? > "$work/rc"; }

copy; run
check "the repo verifies: $(tail -1 "$work/out")" "[ \"\$(cat '$work/rc')\" = 0 ]"

copy; printf 'x' >> "$work/r/sheets/01-aogo/expressions/smile.png"; run
check "a changed byte is named" "[ \"\$(cat '$work/rc')\" = 1 ] && grep -q '01-aogo/expressions/smile.png: sha256 is' '$work/out'"

copy; rm "$work/r/sheets/05-xuji/props/ring.png"; run
check "a missing file is named, and the short category" "[ \"\$(cat '$work/rc')\" = 1 ] && grep -q '05-xuji/props/ring.png: in the manifest, missing on disk' '$work/out' && grep -q '05-xuji/props: 6 images, the layout has 7' '$work/out'"

copy; rm "$work/r/sheets/04-gena/portraits/08_sleepy.png"; run
check "a missing portrait is named, and the short category" "[ \"\$(cat '$work/rc')\" = 1 ] && grep -q '04-gena/portraits: 7 images, the layout has 8' '$work/out'"

copy; cp "$work/r/sheets/02-afugo/props/mug.png" "$work/r/sheets/02-afugo/props/extra.png"; run
check "a file the manifest does not list is named" "[ \"\$(cat '$work/rc')\" = 1 ] && grep -q '02-afugo/props/extra.png: on disk, not in the manifest' '$work/out'"

copy; printf 'not a png' > "$work/r/sheets/04-gena/board.png"; run
check "a board that is not a PNG is named" "[ \"\$(cat '$work/rc')\" = 1 ] && grep -q 'is not a PNG' '$work/out'"

python3 -I "$here/scripts/sheets.py" check > "$work/out" 2>&1; rc=$?
check "an unknown command is refused, named: $(cat "$work/out")" "[ $rc = 2 ] && grep -q 'given: check' '$work/out'"

exit $fail
