# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 the agent-sheets contributors
"""Write or check each sheet's manifest.json: every PNG of the sheet with its size, SHA-256 and pixel dimensions.

    python3 scripts/sheets.py manifest   # (re)write sheets/*/manifest.json from the files
    python3 scripts/sheets.py verify     # check the files against the manifests and the counts per category; exit 1
                                         # naming each difference

Standard library only, so a bare runner can check the repo.
"""

import hashlib
import json
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHEETS = ROOT / "sheets"
# The layout of AI-chan Character Design Sheets: 3 turnarounds, 8 expressions, 4 garments, 7 props, cut from the
# board; then the 8 portraits, drawn apart from it.
COUNTS = {"turnarounds": 3, "expressions": 8, "garments": 4, "props": 7, "portraits": 8}
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    if head[:8] != PNG_MAGIC or head[12:16] != b"IHDR":
        raise ValueError(f"{path.relative_to(ROOT)} is not a PNG (its first bytes are {head[:8]!r})")
    return struct.unpack(">II", head[16:24])


def entry(path):
    data = path.read_bytes()
    width, height = png_size(path)
    return {
        "path": path.relative_to(SHEETS).as_posix(),
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "width": width,
        "height": height,
    }


def sheet_dirs():
    return sorted(d for d in SHEETS.iterdir() if d.is_dir())


def scan(sheet):
    """The sheet's files as the manifest lists them: the board, then each category in COUNTS order, by name."""
    files = [sheet / "board.png"]
    for category in COUNTS:
        files += sorted((sheet / category).glob("*.png"))
    return files


def write_manifests():
    for sheet in sheet_dirs():
        manifest = {"sheet": sheet.name, "files": [entry(p) for p in scan(sheet)]}
        (sheet / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
        print(f"{sheet.name}: {len(manifest['files'])} files")


def verify():
    problems = []
    sheets = sheet_dirs()
    if not sheets:
        problems.append(f"no sheet under {SHEETS.relative_to(ROOT)}")
    for sheet in sheets:
        name = sheet.name
        mpath = sheet / "manifest.json"
        if not mpath.exists():
            problems.append(f"{name}: no manifest.json")
            continue
        listed = {e["path"]: e for e in json.loads(mpath.read_text())["files"]}
        present = {p.relative_to(SHEETS).as_posix(): p for p in sheet.rglob("*.png")}
        for path in sorted(set(listed) - set(present)):
            problems.append(f"{path}: in the manifest, missing on disk")
        for path in sorted(set(present) - set(listed)):
            problems.append(f"{path}: on disk, not in the manifest")
        for path in sorted(set(listed) & set(present)):
            try:
                got = entry(present[path])
            except ValueError as e:
                problems.append(str(e))
                continue
            want = listed[path]
            for key in ("bytes", "sha256", "width", "height"):
                if want[key] != got[key]:
                    problems.append(f"{path}: {key} is {got[key]}, the manifest says {want[key]}")
        if f"{name}/board.png" not in present:
            problems.append(f"{name}: no board.png")
        for category, count in COUNTS.items():
            n = len(list((sheet / category).glob("*.png")))
            if n != count:
                problems.append(f"{name}/{category}: {n} images, the layout has {count}")
    for p in problems:
        print(p)
    total = sum(len(list(s.rglob("*.png"))) for s in sheets)
    if problems:
        print(f"verify: {len(problems)} problem(s) in {len(sheets)} sheets")
        return 1
    print(f"verify: {len(sheets)} sheets, {total} images, every one as its manifest says")
    return 0


def main(argv):
    if argv == ["manifest"]:
        write_manifests()
        return 0
    if argv == ["verify"]:
        return verify()
    print(f"usage: sheets.py manifest|verify (given: {' '.join(argv) or 'nothing'})", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
