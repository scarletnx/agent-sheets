# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 the agent-sheets contributors
"""Cut each sheet's board.png into its category images, by the panels the board itself draws.

    python3 scripts/cut.py cut [SHEET...]           # write turnarounds/ expressions/ garments/ props/ from board.png
    python3 scripts/cut.py boxes [SHEET...]         # print where each image comes from on its board, as JSON
    python3 scripts/cut.py contact DIR [SHEET...]   # write DIR/<sheet>.png: every image with its name under it

SHEET is a folder name under sheets/ (01-aogo, ...); none means every sheet.

How a board is read:
1. Ink is every pixel darker than INK_BELOW (luminance). Its 8-connected components are found by row runs.
2. The header ends at the lowest ink line in the board's top third that spans most of its width; nothing above
   it is a panel.
3. A panel (a tile) is a component at least MIN_PANEL pixels each way, at most half the board wide, that no
   other such component's box contains: its frame, with whatever art and label touch the frame. Art inside a
   frame is a component of its own inside the frame's box.
4. Sections are split along gaps between panels that carry a divider: a straight ink line across most of the
   section. Each section is named by its panel count (COUNTS), so 3/8/4/7 panels must come out, one section each.
5. In a section, panels are read in rows (by their tops), each row left to right, and take the labels of LABELS
   in that order. A name is its label lowercased, with each run of other characters turned into "_".

What is kept of a panel is its art, at 1:1, without its frame or label:
6. The frame: on each side, the line is the straight ink run that is longest within FRAME_BAND pixels of the
   panel's edge, taken at its outermost row or column (art drawn across the frame is shorter). At each position
   along it, its depth is how far its ink goes from there, plus its soft inner pixel, so a line that tilts or
   steps is followed; where art touches it, the nearest position seen stands in. A corner's radius comes from
   where the line starts (a circle of radius r leaves it about r - sqrt(r) in), within CORNER_MIN and CORNER_MAX.
7. The label: going up from the frame's bottom, the first rows whose light pixels, less neutral grey, are mostly
   warm (the cream, and its letters' soft edges) give its columns; within them it grows while rows read so; with
   LABEL_OUTLINE more rows for its outline. A label as wide as the panel ends the art; a narrower one (the
   battleaxe's, in the middle of its L) is painted PAPER.
8. Art drawn across the frame (SPILL pixels or more past its outer edge) is kept, with the part of the frame
   line it crosses; the rest of the line is painted PAPER. Where a panel's reach (its box and MARGIN pixels of
   its frame's soft edge) overlaps a smaller panel's (an L-shaped panel around a neighbour), the neighbour's
   reach is painted PAPER too.
9. Every image is checked pixel by pixel before anything is written: it shows all of its panel's art (what is
   not frame, label or a neighbour's), and no ink from outside its panel. One that fails is refused, named.
10. The art is centred on a PAPER canvas of its category's CANVAS size, grown where the art does not fit with
   PAD_MIN pixels around it.

The images are written as PNG by this script (one IDAT, the Up filter on every row, zlib level 9), not by
Pillow, so the bytes depend only on zlib's deflate, not on Pillow's version or the zlib it bundles.
"""

import json
import math
import re
import struct
import sys
import zlib
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
SHEETS = ROOT / "sheets"
COUNTS = {"turnarounds": 3, "expressions": 8, "garments": 4, "props": 7}
INK_BELOW = 200
MIN_PANEL = 40
MARGIN = 2
PAPER = (255, 255, 255)
# A gap between panels splits a section when a straight ink line in it covers this share of the section.
DIVIDER_SHARE = 0.75
FRAME_BAND = 16
CORNER_MIN, CORNER_MAX = 4, 12
LABEL_OUTLINE = 3
SPILL = 3
# Rows below the art that are not label (paper, or a neighbour's area) skipped before the label is given up on.
LABEL_SKIP = 12
CANVAS = {"turnarounds": (264, 792), "expressions": (256, 256), "garments": (256, 256), "props": (256, 256)}
PAD_MIN = 4

# Each board's labels as printed, per category, in reading order (rows top to bottom, each left to right).
LABELS = {
    "01-aogo": {
        "turnarounds": ["FRONT", "SIDE", "BACK"],
        "expressions": ["NORMAL", "SMILE", "THINKING", "SURPRISED", "READING", "CONFIDENT", "EMBARRASSED", "LAUGH"],
        "garments": ["BLOUSE", "CORSET", "DRESS (SKIRT)", "CAPELET"],
        "props": ["GLASSES", "NOTEBOOK", "PEN", "BOOKMARK", "TEACUP", "POCKET WATCH", "BAG"],
    },
    "02-afugo": {
        "turnarounds": ["FRONT", "SIDE", "BACK"],
        "expressions": ["NORMAL", "SMILE", "THINKING", "SURPRISED", "POUT", "TIRED", "EMBARRASSED", "LAUGH"],
        "garments": ["BLOUSE", "CORSET", "DRESS (SKIRT)", "COAT"],
        "props": ["GLASSES", "NOTEBOOK", "BOOK", "MUG", "BOOKMARK", "LANTERN", "HAIRCLIP (AF)"],
    },
    "03-asugo": {
        "turnarounds": ["FRONT", "SIDE", "BACK"],
        "expressions": ["NORMAL", "SMILE", "THINKING", "SURPRISED", "EXCITED", "WINK", "EMBARRASSED", "LAUGH"],
        "garments": ["BLOUSE", "CORSET", "DRESS (SKIRT)", "COAT"],
        "props": ["HEADPHONES", "CAMERA", "PHONE", "KEY CHARM", "TUMBLER", "HAIRCLIP (AS)", "CHRYSANTHEMUM MOTIF"],
    },
    "04-gena": {
        "turnarounds": ["FRONT", "SIDE", "BACK"],
        "expressions": ["NEUTRAL", "SMILE", "WINK", "LAUGH", "SURPRISED", "THINKING", "POUT", "SLEEPY"],
        "garments": ["TOP", "JACKET", "SHORTS", "SOCKS"],
        "props": ["VISOR (ON / OFF)", "CAT EARS", "HAIRPIN (4-POINT STAR)", "CHOKER", "UTILITY POUCH", "ID CARD",
                  "GEMINI CUBE"],
    },
    "05-xuji": {
        "turnarounds": ["FRONT", "SIDE", "BACK"],
        "expressions": ["NEUTRAL", "SMILE", "WINK", "LAUGH", "SURPRISED", "THINKING", "ANNOYED", "TEASING"],
        "garments": ["DRESS (CORSET)", "SKIRT (OVERLAY)", "SLEEVES (DETACHABLE)", "STOCKINGS (GARTER)"],
        "props": ["BATTLEAXE", "CHOKER", "HAIR RIBBONS", "BAT WINGS (DECOR)", "FANGS (VAMPIRE)", "RING", "TOME (LOGS)"],
    },
}


class CutError(Exception):
    pass


def slug(label):
    return re.sub(r"[^a-z0-9]+", "_", label.lower()).strip("_")


def ink_rows(board):
    w, h = board.size
    data = board.convert("L").point(lambda v: 1 if v < INK_BELOW else 0).tobytes()
    return [data[y * w:(y + 1) * w] for y in range(h)]


def components(rows):
    """8-connected components of the ink, by union-find on row runs: [{"box": [x0, y0, x1, y1], "runs": [(y, x0, x1)]}],
    x1 and y1 exclusive."""
    parent = []

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    runs, prev = [], []
    for y, row in enumerate(rows):
        cur = []
        for m in re.finditer(rb"\x01+", row):
            x0, x1 = m.start(), m.end()
            rid = len(parent)
            parent.append(rid)
            for px0, px1, pid in prev:
                if px0 <= x1 and px1 >= x0:
                    a, b = find(rid), find(pid)
                    if a != b:
                        parent[max(a, b)] = min(a, b)
            cur.append((x0, x1, rid))
            runs.append((y, x0, x1, rid))
        prev = cur
    comps = {}
    for y, x0, x1, rid in runs:
        c = comps.setdefault(find(rid), {"box": [x0, y, x1, y + 1], "runs": []})
        b = c["box"]
        b[0], b[1], b[2], b[3] = min(b[0], x0), min(b[1], y), max(b[2], x1), max(b[3], y + 1)
        c["runs"].append((y, x0, x1))
    return sorted(comps.values(), key=lambda c: (c["box"][1], c["box"][0]))


def longest_run(row, x0, x1):
    return max((len(r) for r in re.findall(rb"\x01+", row[x0:x1])), default=0)


def header_bottom(rows, width):
    """The row past the header's rule: the lowest ink line in the top third spanning 80% of the board.

    The board's own border is such a line too, at the top, so it takes the lowest, not the first."""
    lines = [y for y, row in enumerate(rows[: len(rows) // 3]) if longest_run(row, 0, width) >= 0.8 * width]
    if len(lines) < 2 or lines[-1] < 20:
        raise CutError(f"no header rule: the ink lines over {int(0.8 * width)} pixels in the top third are at "
                       f"rows {lines}, none below the border")
    return lines[-1] + 1


def inside(outer, inner):
    return outer[0] <= inner[0] and outer[1] <= inner[1] and outer[2] >= inner[2] and outer[3] >= inner[3]


def find_panels(comps, rows, size):
    """The panels (components) and the header's last row."""
    width, height = size
    top = header_bottom(rows, width)
    cands = [c for c in comps
             if c["box"][1] >= top and c["box"][2] - c["box"][0] >= MIN_PANEL and c["box"][3] - c["box"][1] >= MIN_PANEL
             and c["box"][2] - c["box"][0] <= width // 2]
    return [c for c in cands if not any(o is not c and inside(o["box"], c["box"]) for o in cands)], top


def gaps(panels, axis):
    """Intervals along axis (0 = x, 1 = y) that no panel covers, with panels on both sides."""
    spans = sorted((p["box"][axis], p["box"][axis + 2]) for p in panels)
    out, reach = [], spans[0][1]
    for s0, s1 in spans[1:]:
        if s0 > reach:
            out.append((reach, s0))
        reach = max(reach, s1)
    return out


def has_divider(rows, axis, gap, area):
    """A straight ink line inside the gap covering DIVIDER_SHARE of the area across it."""
    x0, y0, x1, y1 = area
    if axis == 1:  # a gap in y: look for a horizontal line
        need = DIVIDER_SHARE * (x1 - x0)
        return any(longest_run(rows[y], x0, x1) >= need for y in range(*gap))
    need = DIVIDER_SHARE * (y1 - y0)
    for x in range(*gap):
        run = best = 0
        for y in range(y0, y1):
            run = run + 1 if rows[y][x] else 0
            best = max(best, run)
        if best >= need:
            return True
    return False


def split_sections(rows, panels, area):
    """Split the area along divider gaps until none is left; return [(area, panels)]."""
    if not panels:
        return [(area, [])]
    for axis in (0, 1):
        for gap in gaps(panels, axis):
            if has_divider(rows, axis, gap, area):
                cut = (gap[0] + gap[1]) // 2
                first = [p for p in panels if p["box"][axis + 2] <= cut]
                rest = [p for p in panels if p["box"][axis] >= cut]
                a1, a2 = list(area), list(area)
                a1[axis + 2], a2[axis] = cut, cut
                return split_sections(rows, first, a1) + split_sections(rows, rest, a2)
    return [(area, panels)]


def reading_order(panels):
    """Rows by their tops (a panel starts a new row when its top is half a panel below the row's first), then x."""
    boxes = [p["box"] for p in panels]
    tol = min(b[3] - b[1] for b in boxes) // 2
    rows = []
    for p in sorted(panels, key=lambda p: (p["box"][1], p["box"][0])):
        if rows and p["box"][1] - rows[-1][0]["box"][1] <= tol:
            rows[-1].append(p)
        else:
            rows.append([p])
    return [p for row in rows for p in sorted(row, key=lambda p: p["box"][0])]


def area_of(b):
    return (b[2] - b[0]) * (b[3] - b[1])


def intersect(a, b):
    r = (max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3]))
    return r if r[0] < r[2] and r[1] < r[3] else None


def plan(sheet):
    """Every image of a sheet: its category, label and name, its panel, and what content() keeps of it."""
    name = sheet.name
    if name not in LABELS:
        raise CutError(f"{name}: no labels in LABELS (sheets with labels: {', '.join(LABELS)})")
    board = Image.open(sheet / "board.png").convert("RGB")
    rows = ink_rows(board)
    comps = components(rows)
    panels, top = find_panels(comps, rows, board.size)
    sections = split_sections(rows, panels, [0, top, board.size[0], board.size[1]])
    by_count = {}
    for area, members in sections:
        by_count.setdefault(len(members), []).append(members)
    found = sorted(len(m) for _, m in sections)
    want = sorted(COUNTS.values())
    if found != want or any(len(v) != 1 for v in by_count.values()):
        raise CutError(f"{name}: sections of {found} panels found, the layout has {want}")
    w, h = board.size
    crops, owners = [], []
    for category, count in COUNTS.items():
        labels = LABELS[name][category]
        if len(labels) != count:
            raise CutError(f"{name}/{category}: {len(labels)} labels in LABELS, the layout has {count}")
        for label, p in zip(labels, reading_order(by_count[count][0])):
            f = p["box"]
            reach = (max(f[0] - MARGIN, 0), max(f[1] - MARGIN, 0), min(f[2] + MARGIN, w), min(f[3] + MARGIN, h))
            crops.append({"category": category, "label": label, "name": slug(label), "panel": list(f),
                          "reach": list(reach)})
            owners.append(p)
    names = [(c["category"], c["name"]) for c in crops]
    if len(set(names)) != len(names):
        raise CutError(f"{name}: two crops share a name: {sorted(n for n in names if names.count(n) > 1)}")
    px = board.load()
    for c, own in zip(crops, owners):
        where = f"{name}/{c['category']}/{c['name']}"
        neighbours = [o["reach"] for o in crops if o is not c and area_of(o["reach"]) < area_of(c["reach"])
                      and intersect(o["reach"], c["reach"])]
        content(where, c, own, px, neighbours, board.size)
        check_crop(where, c, own, comps)
    return board, crops


def own_mask(own):
    """The panel's own ink, as rows of 0/1 bytes over its box."""
    x0, y0, x1, y1 = own["box"]
    m = [bytearray(x1 - x0) for _ in range(y1 - y0)]
    for y, a, b in own["runs"]:
        m[y - y0][a - x0:b - x0] = b"\x01" * (b - a)
    return m


def run_in(seq):
    """The longest run of 1s in seq: (length, start, end)."""
    best = (0, 0, 0)
    for m in re.finditer(rb"\x01+", bytes(seq)):
        if m.end() - m.start() > best[0]:
            best = (m.end() - m.start(), m.start(), m.end())
    return best


def frame_of(where, own):
    """The frame, in board coordinates: its outer edges (end exclusive), per side how deep the line goes from its
    outer edge at each position along it (its soft inner pixel included), and its corner radii."""
    m = own_mask(own)
    bx0, by0 = own["box"][0], own["box"][1]
    h, w = len(m), len(m[0])
    cols = [bytes(m[y][x] for y in range(h)) for x in range(w)]
    lines = {}
    for side in ("top", "bottom", "left", "right"):
        seqs, span = (m, w) if side in ("top", "bottom") else (cols, h)
        n = len(seqs)
        if side in ("top", "left"):
            order = list(range(min(FRAME_BAND, n)))
        else:
            order = list(range(n - 1, max(n - 1 - FRAME_BAND, -1), -1))
        runs = [(run_in(seqs[i]), i) for i in order]
        best = max(r[0][0] for r in runs)
        if best < span // 4:
            raise CutError(f"{where}: no frame line on its {side} side: the longest straight ink within "
                           f"{FRAME_BAND} pixels of it is {best} of {span}")
        (length, start, end), at = next(r for r in runs if r[0][0] >= 0.75 * best)
        step = 1 if side in ("top", "left") else -1
        # a line tilted by a pixel or two has ink outside its longest row: take the frame's edge out to it
        for _ in range(2):
            out = at - step
            if 0 <= out < n and sum(seqs[out][start:end]) >= 0.1 * (end - start):
                at = out
            else:
                break
        # at each position along the line, how far from the outer edge its ink ends, where nothing else touches it
        deep = [None] * span
        for j in range(start, end):
            k = 0
            while k < 3 and 0 <= at + k * step < n and not seqs[at + k * step][j]:
                k += 1
            ink = 0
            while 0 <= at + (k + ink) * step < n and ink < 8 and seqs[at + (k + ink) * step][j]:
                ink += 1
            if k < 3 and 1 <= ink <= 5:
                deep[j] = k + ink
        known = [j for j in range(span) if deep[j] is not None]
        if not known:
            raise CutError(f"{where}: art touches all of its frame's {side} line, so the line's depth cannot be seen")
        # where art touches the line, and past the line's straight part, the nearest position seen stands in
        nearest, k = [], 0
        for j in range(span):
            while k + 1 < len(known) and abs(known[k + 1] - j) <= abs(known[k] - j):
                k += 1
            nearest.append(deep[known[k]] + 1)  # and the line's soft inner pixel
        typical = sorted(deep[j] for j in known)[len(known) // 2]
        band = bytearray(len(seqs[at]))
        for k in range(typical):
            if 0 <= at + k * step < n:
                band = bytearray(a | b for a, b in zip(band, seqs[at + k * step]))
        _, start, end = run_in(band)
        origin = by0 if side in ("left", "right") else bx0
        lines[side] = {"at": at, "start": start, "end": end, "typical": typical,
                       "depth": {origin + j: d for j, d in enumerate(nearest)}}
    o = (bx0 + lines["left"]["at"], by0 + lines["top"]["at"],
         bx0 + lines["right"]["at"] + 1, by0 + lines["bottom"]["at"] + 1)

    def radius(offset):
        x0 = max(offset, 0)
        return min(max(x0 + math.isqrt(x0) + 1, CORNER_MIN), CORNER_MAX)

    top, bottom, left, right = (lines[k] for k in ("top", "bottom", "left", "right"))
    corners = {
        "tl": radius(max(top["start"] - left["at"], left["start"] - top["at"])),
        "tr": radius(max(right["at"] + 1 - top["end"], right["start"] - top["at"])),
        "bl": radius(max(bottom["start"] - left["at"], bottom["at"] + 1 - left["end"])),
        "br": radius(max(right["at"] + 1 - bottom["end"], bottom["at"] + 1 - right["end"])),
    }
    return o, lines, corners


def in_rounded(x, y, rect, radii):
    """Whether (x, y) lies in rect (end exclusive) with rounded corners of the given radii (tl, tr, bl, br)."""
    x0, y0, x1, y1 = rect
    if not (x0 <= x < x1 and y0 <= y < y1):
        return False
    tl, tr, bl, br = radii["tl"], radii["tr"], radii["bl"], radii["br"]
    # each corner: its circle's centre, radius, and on which side of the centre the corner lies
    for cx, cy, r, left, up in ((x0 + tl, y0 + tl, tl, True, True), (x1 - 1 - tr, y0 + tr, tr, False, True),
                                (x0 + bl, y1 - 1 - bl, bl, True, False), (x1 - 1 - br, y1 - 1 - br, br, False, False)):
        if (x < cx if left else x > cx) and (y < cy if up else y > cy):
            return (x - cx) ** 2 + (y - cy) ** 2 <= r * r
    return True


def is_warm(p):
    """The label's cream and the warm grey of its letters' soft edges: light, red over blue by 8 or more."""
    return sum(p) >= 600 and p[0] - p[2] >= 8


def label_row(px, y, xs):
    """Whether row y over columns xs reads as label: its light pixels, less neutral grey (a tenth of them at least,
    the letters being dark), are mostly warm: the cream, and the letters' soft edges over it."""
    light = [p for p in (px[x, y] for x in xs) if sum(p) >= 600 and not (max(p) - min(p) < 8 and sum(p) < 735)]
    return len(light) >= 0.1 * len(xs) and sum(1 for p in light if is_warm(p)) >= 0.6 * len(light)


def label_of(where, px, inner, painted):
    """The label: (top, bottom, x0, x1). Going up from the frame's inner bottom, the first rows that read as label
    give its columns; within those, the band grows up and down while rows still read as label."""
    x0, y0, x1, y1 = inner
    width = x1 - x0
    y, skipped, seed = y1 - 1, 0, []
    while y > y0:
        xs = [x for x in range(x0, x1) if not painted(x, y)]
        if len(xs) < width // 2:  # a row mostly given to a neighbour: the narrow arm of an L-shaped panel
            y -= 1
            continue
        if label_row(px, y, xs):
            seed.append(y)
        elif len(seed) >= 3:
            break
        else:  # a row or two that read as label are the soft edge of the outline, not the label
            skipped += 1 + len(seed)
            seed = []
            if skipped > LABEL_SKIP:
                raise CutError(f"{where}: no label: no 3 rows that read as label in the {LABEL_SKIP} above its "
                               f"frame's bottom")
        y -= 1
    if not seed:
        raise CutError(f"{where}: no label: no row inside its frame reads as label")
    # the label's columns: cream or letter (anything but paper) in most of those rows
    on = bytes(1 if sum(1 for yy in seed if is_warm(px[x, yy]) or sum(px[x, yy]) < 600) >= 0.5 * len(seed) else 0
               for x in range(x0, x1))
    # a white highlight inside a letter leaves a column or two of paper: close gaps of up to 3
    on = re.sub(rb"(?<=\x01)\x00{1,3}(?=\x01)", lambda m: b"\x01" * len(m.group()), on)
    _, a, b = run_in(on)
    cols = range(x0 + a, x0 + b)
    top, bottom = min(seed), max(seed) + 1
    while top - 1 > y0 and label_row(px, top - 1, cols):
        top -= 1
    while bottom < y1 and label_row(px, bottom, cols):
        bottom += 1
    return top, bottom, cols.start, cols.stop


def content(where, c, own, px, neighbours, size):
    """Fill c with what is kept of its panel: box, frame, label, paint mask, canvas and where the art sits on it."""
    o, lines, corners = frame_of(where, own)
    d = {side: l["depth"] for side, l in lines.items()}
    # the art's edges: inside the line where it is shallowest; where it goes deeper, the ring paints it
    inner = (o[0] + min(d["left"].values()), o[1] + min(d["top"].values()),
             o[2] - min(d["right"].values()), o[3] - min(d["bottom"].values()))
    paper = list(neighbours)

    def under_paper(x, y):
        return any(r[0] <= x < r[2] and r[1] <= y < r[3] for r in paper)

    top, bottom, lx0, lx1 = label_of(where, px, inner, under_paper)
    slack = max(l["typical"] for l in lines.values()) + 4
    banded = lx0 <= inner[0] + slack and lx1 >= inner[2] - slack
    if banded:
        label = (o[0], top - LABEL_OUTLINE, o[2], o[3])
        art = (inner[0], inner[1], inner[2], top - LABEL_OUTLINE)
    else:
        label = (lx0 - LABEL_OUTLINE - 1, top - LABEL_OUTLINE, lx1 + LABEL_OUTLINE + 1, bottom + LABEL_OUTLINE + 1)
        art = inner
    # art drawn across the frame: the panel's ink SPILL pixels or more outside the frame's outer edges (nearer
    # is the line itself, a pixel or two off where it is tilted); it keeps the part of the line it crosses
    far = [(x, y) for y, a, b in own["runs"] for x in range(a, b)
           if y < o[1] - SPILL + 1 or y >= o[3] + SPILL - 1 or x < o[0] - SPILL + 1 or x >= o[2] + SPILL - 1]
    keep = {"top": set(), "bottom": set(), "left": set(), "right": set()}
    box = list(art)
    for x, y in far:
        box = [min(box[0], x - 1), min(box[1], y - 1), max(box[2], x + 2), max(box[3], y + 2)]
        if y < o[1]:
            keep["top"].update((x - 1, x, x + 1))
        if y >= o[3]:
            keep["bottom"].update((x - 1, x, x + 1))
        if x < o[0]:
            keep["left"].update((y - 1, y, y + 1))
        if x >= o[2]:
            keep["right"].update((y - 1, y, y + 1))
    box = [max(box[0], 0), max(box[1], 0), min(box[2], size[0]), min(box[3], size[1])]
    outer = (o[0] - SPILL, o[1] - SPILL, o[2] + SPILL, o[3] + SPILL)
    typical = max(l["typical"] for l in lines.values()) + 1
    inner_r = {k: max(v - typical, 0) for k, v in corners.items()}

    def deep(side, at):
        return d[side].get(at, 0)

    def ring(x, y):
        if not (outer[0] <= x < outer[2] and outer[1] <= y < outer[3]):
            return False
        on_line = (y < o[1] + deep("top", x) or y >= o[3] - deep("bottom", x)
                   or x < o[0] + deep("left", y) or x >= o[2] - deep("right", y))
        if not on_line and in_rounded(x, y, inner, inner_r):
            return False
        if y < inner[1] and x in keep["top"] or y >= inner[3] and x in keep["bottom"]:
            return False
        if x < inner[0] and y in keep["left"] or x >= inner[2] and y in keep["right"]:
            return False
        return True

    def painted(x, y):
        return under_paper(x, y) or ring(x, y) or (label[0] <= x < label[2] and label[1] <= y < label[3])

    bw, bh = box[2] - box[0], box[3] - box[1]
    near = max(corners.values()) + max(max(v.values()) for v in d.values()) + 1
    mask = bytearray(bw * bh)
    for y in range(box[1], box[3]):
        edge_row = y < inner[1] + near or y >= inner[3] - near
        for x in range(box[0], box[2]):
            if edge_row or x < inner[0] + near or x >= inner[2] - near or under_paper(x, y) \
                    or (label[0] <= x < label[2] and label[1] <= y < label[3]):
                if painted(x, y):
                    mask[(y - box[1]) * bw + (x - box[0])] = 255
    cw, ch = CANVAS[c["category"]]
    cw, ch = max(cw, bw + 2 * PAD_MIN), max(ch, bh + 2 * PAD_MIN)
    c.update({"frame": list(o), "box": box, "label_box": list(label), "paper": [list(r) for r in paper],
              "canvas": [cw, ch], "at": [(cw - bw) // 2, (ch - bh) // 2]})
    c["_mask"], c["_painted"] = bytes(mask), painted


def check_crop(where, c, own, comps):
    """The image shows all of its panel's art (ink that is not frame, label or a neighbour's), and of any other
    ink nothing."""
    box, mask, painted = c["box"], c["_mask"], c["_painted"]
    bw = box[2] - box[0]
    cut_off, taken = [], {}
    for k in comps:
        if intersect(k["box"], c["reach"]) is None and k is not own:
            continue
        ours = k is own or inside(own["box"], k["box"])
        for y, a, b in k["runs"]:
            for x in range(a, b):
                visible = box[0] <= x < box[2] and box[1] <= y < box[3] and not mask[(y - box[1]) * bw + (x - box[0])]
                if ours and not visible and not painted(x, y):
                    cut_off.append((x, y))
                elif not ours and visible:
                    taken[tuple(k["box"])] = taken.get(tuple(k["box"]), 0) + 1
    for shape, n in taken.items():
        raise CutError(f"{where}: takes {n} ink pixels of the shape at {list(shape)}, outside its panel {own['box']}")
    if cut_off:
        xs, ys = [p[0] for p in cut_off], [p[1] for p in cut_off]
        raise CutError(f"{where}: leaves out {len(cut_off)} ink pixels of its panel's art (not frame, label or a "
                       f"neighbour's), within {[min(xs), min(ys), max(xs) + 1, max(ys) + 1]}; its box is {box}")


def crop_image(board, c):
    """The art on its canvas: the board's pixels at 1:1 where kept, PAPER where painted and around."""
    art = board.crop(tuple(c["box"]))
    art.paste(Image.new("RGB", art.size, PAPER), (0, 0), Image.frombytes("L", art.size, c["_mask"]))
    canvas = Image.new("RGB", tuple(c["canvas"]), PAPER)
    canvas.paste(art, tuple(c["at"]))
    return canvas


def png_bytes(im):
    """An RGB PNG: signature, IHDR, one IDAT (every row filter 2, Up; zlib level 9), IEND."""
    w, h = im.size
    raw = im.convert("RGB").tobytes()
    stride = w * 3
    rows, prev = [], bytes(stride)
    for y in range(h):
        row = raw[y * stride:(y + 1) * stride]
        rows.append(b"\x02" + bytes((a - b) & 255 for a, b in zip(row, prev)))
        prev = row

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(b"".join(rows), 9)) + chunk(b"IEND", b""))


def cut(sheet):
    board, crops = plan(sheet)
    for category in COUNTS:
        folder = sheet / category
        folder.mkdir(exist_ok=True)
        keep = {f"{c['name']}.png" for c in crops if c["category"] == category}
        for c in crops:
            if c["category"] == category:
                (folder / f"{c['name']}.png").write_bytes(png_bytes(crop_image(board, c)))
        for old in sorted(folder.glob("*.png")):
            if old.name not in keep:
                old.unlink()
                print(f"{sheet.name}/{category}/{old.name}: removed, no panel of the board has that label")
    print(f"{sheet.name}: {len(crops)} images cut from board.png")


def contact(sheet, out_dir):
    """Every crop at 1:1 on grey, in the board's category order, its category/name under it."""
    board, crops = plan(sheet)
    pad, lab = 10, 18
    rows, row = [], []
    for c in crops:
        if row and (row[0]["category"] != c["category"] or len(row) == 8):
            rows.append(row)
            row = []
        row.append(c)
    rows.append(row)
    size = lambda c: tuple(c["canvas"])
    caption = lambda c: f"{c['category'][:4]}/{c['name']} {size(c)[0]}x{size(c)[1]}"
    measure = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    col = lambda c: max(size(c)[0], int(measure.textlength(caption(c))) + 4)
    width = max(sum(col(c) + pad for c in r) for r in rows) + pad
    height = sum(max(size(c)[1] for c in r) + lab + pad for r in rows) + pad
    sheet_im = Image.new("RGB", (width, height), (120, 120, 120))
    d = ImageDraw.Draw(sheet_im)
    y = pad
    for r in rows:
        x = pad
        for c in r:
            sheet_im.paste(crop_image(board, c), (x, y))
            d.text((x, y + size(c)[1] + 3), caption(c), fill=(0, 0, 0))
            x += col(c) + pad
        y += max(size(c)[1] for c in r) + lab + pad
    out = Path(out_dir) / f"{sheet.name}.png"
    sheet_im.save(out)
    print(f"{out}: {len(crops)} crops")


def sheets_named(names):
    if not names:
        return sorted(d for d in SHEETS.iterdir() if d.is_dir())
    out = []
    for n in names:
        d = SHEETS / n
        if not (d / "board.png").is_file():
            raise CutError(f"{n}: no sheets/{n}/board.png")
        out.append(d)
    return out


def main(argv):
    try:
        if argv[:1] == ["cut"]:
            for s in sheets_named(argv[1:]):
                cut(s)
            return 0
        if argv[:1] == ["boxes"]:
            out = {}
            for s in sheets_named(argv[1:]):
                _, crops = plan(s)
                out[s.name] = [{k: v for k, v in c.items() if not k.startswith("_")} for c in crops]
            print(json.dumps(out, indent=1))
            return 0
        if argv[:1] == ["contact"] and len(argv) >= 2:
            Path(argv[1]).mkdir(parents=True, exist_ok=True)
            for s in sheets_named(argv[2:]):
                contact(s, argv[1])
            return 0
    except CutError as e:
        print(f"cut: {e}", file=sys.stderr)
        return 1
    print(f"usage: cut.py cut|boxes [SHEET...] | contact DIR [SHEET...] (given: {' '.join(argv) or 'nothing'})",
          file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
