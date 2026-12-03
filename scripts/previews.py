# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 the agent-sheets contributors
"""Write the README's pictures from the sheets.

    python3 scripts/previews.py    # docs/previews/<sheet>.webp and docs/previews/portraits-<sheet>.webp, every sheet

<sheet>.webp is the board at half size; portraits-<sheet>.webp is the sheet's portraits in their order, each
STRIP pixels square, GAP pixels of white between them. WebP at QUALITY: they are pictures for the page, and the
PNGs under sheets/ are the reference.
"""

import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SHEETS = ROOT / "sheets"
OUT = ROOT / "docs" / "previews"
STRIP = 160
GAP = 4
QUALITY = 85


def board_preview(sheet):
    board = Image.open(sheet / "board.png").convert("RGB")
    out = OUT / f"{sheet.name}.webp"
    board.resize((board.width // 2, board.height // 2), Image.Resampling.LANCZOS).save(out, quality=QUALITY, method=6)
    return out


def portrait_strip(sheet):
    files = sorted((sheet / "portraits").glob("*.png"))
    if not files:
        raise FileNotFoundError(f"{sheet.name}: no PNG in portraits/")
    strip = Image.new("RGB", (len(files) * STRIP + (len(files) - 1) * GAP, STRIP), (255, 255, 255))
    for i, f in enumerate(files):
        small = Image.open(f).convert("RGB").resize((STRIP, STRIP), Image.Resampling.LANCZOS)
        strip.paste(small, (i * (STRIP + GAP), 0))
    out = OUT / f"portraits-{sheet.name}.webp"
    strip.save(out, quality=QUALITY, method=6)
    return out


def main(argv):
    if argv:
        print(f"usage: previews.py (it takes no arguments; given: {' '.join(argv)})", file=sys.stderr)
        return 2
    OUT.mkdir(parents=True, exist_ok=True)
    try:
        for sheet in sorted(d for d in SHEETS.iterdir() if d.is_dir()):
            for out in (board_preview(sheet), portrait_strip(sheet)):
                print(out.relative_to(ROOT))
    except FileNotFoundError as e:
        print(f"previews: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
