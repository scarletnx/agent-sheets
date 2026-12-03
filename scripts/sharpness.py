# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 the agent-sheets contributors
"""How much detail each image holds, to catch a small picture blown up to a bigger size.

    python3 scripts/sharpness.py PATH...    # an image or a folder of PNGs; one line per image, exit 1 if any is soft

Two numbers per image, on its luminance (0-255):
- detail: the smallest size S (in steps of STEP, along the longer side) such that shrinking the image to S and
  enlarging it back, both with Lanczos, changes it by an RMS of at most RMS_MAX. A picture drawn at 170 pixels and
  enlarged to 512 comes back almost unchanged from about 200 to 300; one drawn at 512 needs 470 or more.
- laplacian: the variance of the 4-neighbour Laplacian (up + down + left + right - 4 x centre). It falls when edges
  are soft, but it also depends on the drawing (flat colour gives less), so it is shown and not judged.
An image is soft when its detail is under SOFT_BELOW of its longer side.
"""

import math
import sys
from pathlib import Path

from PIL import Image, ImageChops

STEP = 8
RMS_MAX = 2.0
SOFT_BELOW = 0.75


def laplacian_variance(gray):
    w, h = gray.size
    a = gray.tobytes()
    s = s2 = n = 0
    for y in range(1, h - 1):
        up, row, down = a[(y - 1) * w:y * w], a[y * w:(y + 1) * w], a[(y + 1) * w:(y + 2) * w]
        for x in range(1, w - 1):
            v = up[x] + down[x] + row[x - 1] + row[x + 1] - 4 * row[x]
            s += v
            s2 += v * v
            n += 1
    mean = s / n
    return s2 / n - mean * mean


def detail(gray):
    w, h = gray.size
    side = max(w, h)
    for s in range(min(32, side), side + 1, STEP):
        small = (max(1, round(w * s / side)), max(1, round(h * s / side)))
        back = gray.resize(small, Image.Resampling.LANCZOS).resize((w, h), Image.Resampling.LANCZOS)
        hist = ImageChops.difference(gray, back).histogram()
        if math.sqrt(sum(d * d * k for d, k in enumerate(hist)) / (w * h)) <= RMS_MAX:
            return s
    return side


def measure(path):
    gray = Image.open(path).convert("L")
    side = max(gray.size)
    d = detail(gray)
    verdict = "soft" if d < SOFT_BELOW * side else "sharp"
    return verdict, (f"{path}: detail {d} of {side} px ({100 * d // side}%), laplacian variance "
                     f"{laplacian_variance(gray):.0f}: {verdict}")


def images(args):
    out = []
    for a in args:
        p = Path(a)
        if p.is_dir():
            found = sorted(p.rglob("*.png"))
            if not found:
                raise FileNotFoundError(f"{a}: a folder with no PNG in it")
            out += found
        elif p.is_file():
            out.append(p)
        else:
            raise FileNotFoundError(f"{a}: no such file or folder")
    return out


def main(argv):
    if not argv or any(a.startswith("-") for a in argv):
        print(f"usage: sharpness.py PATH... (given: {' '.join(argv) or 'nothing'})", file=sys.stderr)
        return 2
    try:
        paths = images(argv)
    except FileNotFoundError as e:
        print(f"sharpness: {e}", file=sys.stderr)
        return 2
    soft = 0
    for p in paths:
        verdict, line = measure(p)
        soft += verdict == "soft"
        print(line)
    print(f"sharpness: {len(paths)} images, {soft} soft (detail under {int(100 * SOFT_BELOW)}% of the longer side)")
    return 1 if soft else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
