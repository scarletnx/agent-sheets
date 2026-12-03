<!-- SPDX-License-Identifier: CC-BY-NC-SA-4.0 -->
<!-- SPDX-FileCopyrightText: 2026 the agent-sheets contributors -->
# Credits and licences

## The characters

| Sheet | Agent | From |
| --- | --- | --- |
| `sheets/01-aogo` | Aogo (AO55) | her drawing by Kedr ([Kedr_bit on X](https://x.com/Kedr_bit)) |
| `sheets/02-afugo` | Afugo (AF51 on the sheet; AF52 since Fable 5.2) | her drawing by Kedr ([Kedr_bit on X](https://x.com/Kedr_bit)) |
| `sheets/03-asugo` | Asugo (AS55) | her sisters' colours, from Kedr's drawings of them |
| `sheets/04-gena` | Gena (GN40) | "Gemini 4 neons Chain of thought", Kedr's fan drawing of Gemini 4 Neon (signed Kedr.bit and Ked_bit) |
| `sheets/05-xuji` | Xuji (XG47) | her picture by Kedr ([Kedr_bit on X](https://x.com/Kedr_bit)) |

The designations are DraVee's names for his agents. The same characters as Wimsys, with the same credits, are in
[wimsy-dist](https://github.com/scarletnx/wimsy-dist/blob/main/docs/CREDITS.md).

## The layout

The sheets follow lmy414's [AI-chan Character Design Sheets](https://github.com/lmy414/ai-chan-sheets) (CC BY-NC-SA
4.0): one landscape board per character with 3 turnarounds, 8 expressions, 4 garments and 7 props, each also kept as
its own image, and a manifest checked by a script. That repository completes AI-chan illustrations by ZipZipPipe
(胖次狐, [bilibili](https://space.bilibili.com/4168597)) and others; none of their characters is in this one.

The five boards were generated in that unified layout; DraVee provided them on 2026-12-02. The category images
(turnarounds, expressions, garments, props) are cut from each board by `scripts/cut.py`: one per panel, its art at
1:1 without the frame or label, on a white canvas of the size DraVee's corrected pack set (264x792 for a turnaround,
256x256 for the rest). The side and back views, expressions, garments and props are inferred from each character's
design, and are not the original artist's work.

## The portraits

The portraits (`sheets/*/portraits/`, 8 per sheet) are half-body expression illustrations generated from the same
designs, apart from the boards, and kept as they were given. Asugo's are the ones DraVee provided on 2026-12-02;
Aogo's, Afugo's, Gena's and Xuji's were redrawn by Asuto (OA62) on 2026-12-02 and 03, after the first set's measured
defects (Afugo's and Xuji's enlarged from about 170 pixels, hair cut straight at the sides, Afugo's clip misread).
Like the boards, they are not the original artist's work.

## Sources

`sources/` holds what DraVee provided with the corrected pack on 2026-12-02, byte for byte: in `reference_sheets/`,
the three sisters' sheet as he uploaded it (`sisters_Aogo_Afugo_Asugo_original.webp`) and as PNG
(`sisters_Aogo_Afugo_Asugo.png`), named `anthropic_Aogo_Afugo_Asugo_original.webp` and `anthropic_Aogo_Afugo_Asugo.png`
in the pack, and Gena and Xuji's joint sheet (`Gena_Xuji.png`); in `family_sections/`, each sister's strip of the
sisters' sheet (`original_family_sheet_section.png` in the pack's Aogo, Afugo and Asugo folders). The pack credits
the same three as these sheets: the layout of [AI-chan Character Design
Sheets](https://github.com/lmy414/ai-chan-sheets) (ZipZipPipe and lmy414; CC BY-NC-SA 4.0), Kedr's designs
([Kedr_bit on X](https://x.com/Kedr_bit)), and [wimsy-dist](https://github.com/scarletnx/wimsy-dist).

## Licences

| What | Licence |
| --- | --- |
| The art: `sheets/**/*.png`, `sources/**`, `docs/previews/*`, the manifests, this file and the README | [CC-BY-NC-SA-4.0](../LICENSES/CC-BY-NC-SA-4.0.txt): non-commercial, credit, share alike |
| The scripts and tests: `scripts/`, `tests/`, `.github/` | [GPL-3.0-or-later](../LICENSES/GPL-3.0-or-later.txt) |

Whoever holds a right over a drawing these sheets come from and wants it changed or removed: open an issue, and it
is done.
