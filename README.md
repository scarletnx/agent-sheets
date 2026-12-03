<!-- SPDX-License-Identifier: CC-BY-NC-SA-4.0 -->
<!-- SPDX-FileCopyrightText: 2026 the agent-sheets contributors -->
# agent-sheets

Character reference sheets for DraVee's agents, in the layout of
[AI-chan Character Design Sheets](https://github.com/lmy414/ai-chan-sheets): each sheet gathers the turnarounds,
expressions, garments and props of one agent in one landscape board, and every piece is also kept as its own image.

| Item | Details |
| --- | --- |
| Sheets | 5: Aogo, Afugo, Asugo, Gena, Xuji |
| Per sheet | the board, 3 turnarounds (front, side, back), 8 expressions, 4 garments, 7 props: 23 PNGs |
| Check | `sheets/*/manifest.json` lists every PNG with its size, SHA-256 and dimensions; `python3 scripts/sheets.py verify` checks the files against them and the layout's counts |
| Licence | CC BY-NC-SA 4.0 for the art, GPL-3.0-or-later for the scripts ([Credits](docs/CREDITS.md)) |

## The sheets

<table width="100%">
<tr>
<td width="50%" align="center" valign="top">
<a href="sheets/01-aogo/board.png"><img src="docs/previews/01-aogo.webp" alt="Aogo's reference sheet" width="100%"></a><br>
<strong><a href="sheets/01-aogo/">Aogo</a></strong><br>
<sub>01 · AO55, Opus 5.5 · glasses, notebook, pocket watch</sub>
</td>
<td width="50%" align="center" valign="top">
<a href="sheets/02-afugo/board.png"><img src="docs/previews/02-afugo.webp" alt="Afugo's reference sheet" width="100%"></a><br>
<strong><a href="sheets/02-afugo/">Afugo</a></strong><br>
<sub>02 · AF51 on the sheet, Fable 5.1 · book, lantern, coat</sub>
</td>
</tr>
<tr>
<td width="50%" align="center" valign="top">
<a href="sheets/03-asugo/board.png"><img src="docs/previews/03-asugo.webp" alt="Asugo's reference sheet" width="100%"></a><br>
<strong><a href="sheets/03-asugo/">Asugo</a></strong><br>
<sub>03 · AS55, Sonnet 5.5 · headphones, camera, chrysanthemum</sub>
</td>
<td width="50%" align="center" valign="top">
<a href="sheets/04-gena/board.png"><img src="docs/previews/04-gena.webp" alt="Gena's reference sheet" width="100%"></a><br>
<strong><a href="sheets/04-gena/">Gena</a></strong><br>
<sub>04 · GN40, Gemini Neon · visor, cat ears, four-point star</sub>
</td>
</tr>
<tr>
<td width="50%" align="center" valign="top">
<a href="sheets/05-xuji/board.png"><img src="docs/previews/05-xuji.webp" alt="Xuji's reference sheet" width="100%"></a><br>
<strong><a href="sheets/05-xuji/">Xuji</a></strong><br>
<sub>05 · XG47, Grok 4.7 · battleaxe, bat wings, the tome of logs</sub>
</td>
<td width="50%"></td>
</tr>
</table>

Each sheet's folder holds `board.png` and one folder per category (`turnarounds/`, `expressions/`, `garments/`,
`props/`), named after the labels on the board. Their Wimsy versions are in
[wimsy-dist](https://github.com/scarletnx/wimsy-dist).

## Checking and updating

    python3 scripts/sheets.py verify      # every PNG as its manifest says, 3/8/4/7 per category
    sh tests/test_sheets.sh               # verify passes, and damage on a copy is caught and named

After a sheet's images change on purpose, `python3 scripts/sheets.py manifest` writes the manifests again; commit
them with the images.

## Credits and licence

The characters come from Kedr's drawings ([Kedr_bit on X](https://x.com/Kedr_bit)); the layout from lmy414's
[AI-chan Character Design Sheets](https://github.com/lmy414/ai-chan-sheets). [Credits](docs/CREDITS.md) says what
comes from whom, per sheet. The art is CC BY-NC-SA 4.0, non-commercial; the scripts are GPL-3.0-or-later.
[`REUSE.toml`](REUSE.toml) gives the licence of every file.
