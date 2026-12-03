#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 the agent-sheets contributors
# cut.py remakes the committed images byte for byte; each is its panel's art at 1:1 on a pure white canvas, apart
# from the others; what it must refuse is refused and named. sharpness.py tells a sharp image from an enlarged one.
set -u
here=$(cd "$(dirname "$0")/.." && pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
fail=0
check() { if eval "$2"; then echo "ok   $1"; else echo "FAIL $1"; fail=1; fi; }
copy() { rm -rf "$work/r"; mkdir "$work/r"; cp -r "$here/scripts" "$here/sheets" "$work/r/"; }
cats="turnarounds expressions garments props"

copy
python3 -I "$work/r/scripts/cut.py" cut > "$work/out" 2>&1; rc=$?
same=1
for s in "$here"/sheets/*/; do
    n=$(basename "$s")
    for c in $cats; do
        if [ "$(cd "$s$c" && ls)" != "$(cd "$work/r/sheets/$n/$c" && ls)" ]; then
            echo "     $n/$c: the files differ: $(cd "$work/r/sheets/$n/$c" && ls | tr '\n' ' ')"; same=0
        fi
        for f in "$s$c"/*.png; do
            cmp -s "$f" "$work/r/sheets/$n/$c/$(basename "$f")" || { echo "     $n/$c/$(basename "$f"): bytes differ"; same=0; }
        done
    done
done
zv=$(python3 -c 'import zlib; print(zlib.ZLIB_RUNTIME_VERSION)')
check "cut.py on a copy remakes every committed image byte for byte (zlib $zv)" "[ $rc = 0 ] && [ $same = 1 ]"
[ $rc = 0 ] || cat "$work/out"

python3 -I "$here/scripts/cut.py" boxes > "$work/boxes.json" 2>"$work/err"; rc=$?
read_ok=$(python3 -c "import json; d = json.load(open('$work/boxes.json')); print(len(d), 'sheets,', sum(map(len, d.values())), 'images')" 2>&1)
check "cut.py boxes reads every board: $read_ok$(cat "$work/err")" "[ $rc = 0 ]"

cat > "$work/geometry.py" <<'EOF'
import json, sys
from pathlib import Path
from PIL import Image
root, plan = Path(sys.argv[1]), json.load(open(sys.argv[2]))
CANVAS = {"turnarounds": (264, 792), "expressions": (256, 256), "garments": (256, 256), "props": (256, 256)}
WHITE = (255, 255, 255)
problems = []
for sheet, crops in plan.items():
    board = Image.open(root / sheet / "board.png").convert("RGB")
    bp, (w, h) = board.load(), board.size
    shown = {}
    for c in crops:
        where = f"{sheet}/{c['category']}/{c['name']}"
        x0, y0, x1, y1 = c["box"]
        if not (0 <= x0 < x1 <= w and 0 <= y0 < y1 <= h):
            problems.append(f"{where}: box {c['box']} is not inside the {w}x{h} board")
            continue
        img = Image.open(root / sheet / c["category"] / f"{c['name']}.png")
        cw, ch = c["canvas"]
        least = CANVAS[c["category"]]
        if img.mode != "RGB" or img.size != (cw, ch) or cw < least[0] or ch < least[1]:
            problems.append(f"{where}: {img.mode} {img.size[0]}x{img.size[1]}; its canvas is RGB {cw}x{ch}, "
                            f"the category's at least {least[0]}x{least[1]}")
            continue
        ax, ay = c["at"]
        ip = img.load()
        padding = foreign = kept = 0
        for y in range(ch):
            for x in range(cw):
                p, bx, by = ip[x, y], x - ax + x0, y - ay + y0
                if x0 <= bx < x1 and y0 <= by < y1:
                    if p == bp[bx, by]:
                        kept += 1
                    elif p != WHITE:
                        foreign += 1
                elif p != WHITE:
                    padding += 1
        area = (x1 - x0) * (y1 - y0)
        if padding:
            problems.append(f"{where}: {padding} pixels around the art are not pure white")
        if foreign:
            problems.append(f"{where}: {foreign} pixels are neither the board's at 1:1 nor painted white")
        if kept < area // 2:
            problems.append(f"{where}: keeps {kept} of its box's {area} board pixels, under half")
        mine = {(x, y) for y in range(y0, y1) for x in range(x0, x1)
                if not any(r[0] <= x < r[2] and r[1] <= y < r[3] for r in c["paper"])}
        for other, theirs in shown.items():
            both = len(mine & theirs)
            if both:
                problems.append(f"{where} and {other}: {both} board pixels in both")
        shown[where] = mine
print("\n".join(problems) or f"{sum(len(c) for c in plan.values())} images")
sys.exit(1 if problems else 0)
EOF
python3 -I "$work/geometry.py" "$here/sheets" "$work/boxes.json" > "$work/out" 2>&1; rc=$?
check "every image is its art at 1:1 on a pure white canvas of its category's size, sharing no board pixel: $(tail -1 "$work/out")" "[ $rc = 0 ]"
[ $rc = 0 ] || cat "$work/out"

copy; printf 'x' > "$work/r/sheets/03-asugo/props/old_name.png"
python3 -I "$work/r/scripts/cut.py" cut 03-asugo > "$work/out" 2>&1; rc=$?
check "a stale image in a category is removed and named" "[ $rc = 0 ] && [ ! -e '$work/r/sheets/03-asugo/props/old_name.png' ] && grep -q '03-asugo/props/old_name.png: removed' '$work/out'"

cat > "$work/mutant.py" <<'EOF'
import sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import cut
if sys.argv[3] == "no-paper":
    cut.area_of = lambda box: 0  # no box is smaller than another: nothing is painted, the L-shaped panel shows Fangs
elif sys.argv[3] == "short-top":
    content = cut.content

    def shorter(where, c, *args):  # every image starts 6 rows lower: a hood or a head drawn up to the frame is cut
        content(where, c, *args)
        bw = c["box"][2] - c["box"][0]
        c["box"][1] += 6
        c["_mask"] = c["_mask"][6 * bw:]
    cut.content = shorter
try:
    cut.plan(Path(sys.argv[2]))
except cut.CutError as e:
    print(e)
    sys.exit(1)
print("no refusal")
EOF
python3 -I "$work/mutant.py" "$here/scripts" "$here/sheets/05-xuji" no-paper > "$work/out" 2>&1; rc=$?
check "an image that shows a neighbour's ink is refused, named: $(cat "$work/out")" "[ $rc = 1 ] && grep -q 'battleaxe: takes .* ink pixels of the shape at .1191, 756, 1335, 922.' '$work/out'"
python3 -I "$work/mutant.py" "$here/scripts" "$here/sheets/04-gena" short-top > "$work/out" 2>&1; rc=$?
check "an image that cuts its art short is refused, named: $(cat "$work/out")" "[ $rc = 1 ] && grep -q 'leaves out .* ink pixels of its panel.s art' '$work/out'"

copy; sed -i 's/"props": \["GLASSES", "NOTEBOOK", "PEN", /"props": ["GLASSES", "NOTEBOOK", /' "$work/r/scripts/cut.py"
python3 -I "$work/r/scripts/cut.py" boxes 01-aogo > /dev/null 2> "$work/out"; rc=$?
check "a label list short of its panels is refused, named: $(cat "$work/out")" "[ $rc = 1 ] && grep -q '01-aogo/props: 6 labels in LABELS, the layout has 7' '$work/out'"

copy; mkdir -p "$work/r/sheets/06-new" && cp "$here/sheets/01-aogo/board.png" "$work/r/sheets/06-new/"
python3 -I "$work/r/scripts/cut.py" cut 06-new > /dev/null 2> "$work/out"; rc=$?
check "a sheet with no labels is refused, named: $(cat "$work/out")" "[ $rc = 1 ] && grep -q '06-new: no labels in LABELS' '$work/out'"

python3 -I "$here/scripts/cut.py" crop > /dev/null 2> "$work/out"; rc=$?
check "an unknown command is refused, named: $(cat "$work/out")" "[ $rc = 2 ] && grep -q 'given: crop' '$work/out'"

python3 -I "$here/scripts/cut.py" cut 09-nobody > /dev/null 2> "$work/out"; rc=$?
check "an unknown sheet is refused, named: $(cat "$work/out")" "[ $rc = 1 ] && grep -q '09-nobody: no sheets/09-nobody/board.png' '$work/out'"

sharp="$here/sheets/04-gena/portraits/01_normal.png"
python3 -I -c "
from PIL import Image
im = Image.open('$sharp').convert('RGB')
im.resize((im.width // 3, im.height // 3), Image.Resampling.LANCZOS).resize(im.size, Image.Resampling.LANCZOS).save('$work/enlarged.png')
"
python3 -I "$here/scripts/sharpness.py" "$sharp" > "$work/out" 2>&1; rc=$?
check "a portrait drawn at its size is sharp: $(head -1 "$work/out" | sed 's|.*/||')" "[ $rc = 0 ] && grep -q ': sharp$' '$work/out'"
python3 -I "$here/scripts/sharpness.py" "$work/enlarged.png" > "$work/out" 2>&1; rc=$?
check "the same shrunk to a third and enlarged back is soft: $(head -1 "$work/out" | sed 's|.*/||')" "[ $rc = 1 ] && grep -q ': soft$' '$work/out'"
python3 -I "$here/scripts/sharpness.py" "$work/missing.png" > /dev/null 2> "$work/out"; rc=$?
check "a missing path is refused, named" "[ $rc = 2 ] && grep -q 'missing.png: no such file or folder' '$work/out'"

exit $fail
