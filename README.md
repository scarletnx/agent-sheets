<!-- SPDX-License-Identifier: CC-BY-NC-SA-4.0 -->
<!-- SPDX-FileCopyrightText: 2026 the agent-sheets contributors -->
# agent-sheets

Character reference sheets for DraVee's agents, in the layout of
[AI-chan Character Design Sheets](https://github.com/lmy414/ai-chan-sheets): each sheet gathers the turnarounds,
expressions, garments and props of one agent in one landscape board, and every piece is also kept as its own image,
cut from the board. Each agent also has 8 expression portraits, drawn apart from the board.

| Item | Details |
| --- | --- |
| Sheets | 5: Aogo, Afugo, Asugo, Gena, Xuji |
| Per sheet | the board; cut from it, 3 turnarounds (front, side, back, 264x792), 8 expressions, 4 garments and 7 props (256x256); 8 portraits (512x512): 31 PNGs |
| Check | `sheets/*/manifest.json` lists every PNG with its size, SHA-256 and dimensions; `python3 scripts/sheets.py verify` checks the files against them and the counts per category; `scripts/cut.py` remakes the cut images from the boards byte for byte |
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

Each sheet's folder holds `board.png`, one folder per category of the board (`turnarounds/`, `expressions/`,
`garments/`, `props/`), and `portraits/`. The category images are cut from the board by `scripts/cut.py`: each
panel's art at 1:1, without its frame or label, centred on white, 264x792 for a turnaround and 256x256 for the rest
(Xuji's battleaxe, taller, is 256x338), named after its label (`DRESS (SKIRT)` is `dress_skirt.png`). Their Wimsy
versions are in [wimsy-dist](https://github.com/scarletnx/wimsy-dist).

## The portraits

Eight half-body expressions per agent, 512x512, in `portraits/` and numbered in this order. They are drawn apart
from the boards, so an outfit can differ: Gena wears a black ON cap and a black top, Xuji a jacket and an X clip.

<table width="100%">
<tr>
<td width="12%" align="center"><strong><a href="sheets/01-aogo/portraits/">Aogo</a></strong></td>
<td><a href="sheets/01-aogo/portraits/"><img src="docs/previews/portraits-01-aogo.webp" alt="Aogo's eight portraits" width="100%"></a><br>
<sub><a href="sheets/01-aogo/portraits/01_normal.png">normal</a> · <a href="sheets/01-aogo/portraits/02_smile.png">smile</a> · <a href="sheets/01-aogo/portraits/03_wink.png">wink</a> · <a href="sheets/01-aogo/portraits/04_surprised.png">surprised</a> · <a href="sheets/01-aogo/portraits/05_thinking.png">thinking</a> · <a href="sheets/01-aogo/portraits/06_pout.png">pout</a> · <a href="sheets/01-aogo/portraits/07_embarrassed.png">embarrassed</a> · <a href="sheets/01-aogo/portraits/08_laugh.png">laugh</a></sub></td>
</tr>
<tr>
<td width="12%" align="center"><strong><a href="sheets/02-afugo/portraits/">Afugo</a></strong></td>
<td><a href="sheets/02-afugo/portraits/"><img src="docs/previews/portraits-02-afugo.webp" alt="Afugo's eight portraits" width="100%"></a><br>
<sub><a href="sheets/02-afugo/portraits/01_normal.png">normal</a> · <a href="sheets/02-afugo/portraits/02_smile.png">smile</a> · <a href="sheets/02-afugo/portraits/03_wink.png">wink</a> · <a href="sheets/02-afugo/portraits/04_surprised.png">surprised</a> · <a href="sheets/02-afugo/portraits/05_thinking.png">thinking</a> · <a href="sheets/02-afugo/portraits/06_pout.png">pout</a> · <a href="sheets/02-afugo/portraits/07_embarrassed.png">embarrassed</a> · <a href="sheets/02-afugo/portraits/08_laugh.png">laugh</a></sub></td>
</tr>
<tr>
<td width="12%" align="center"><strong><a href="sheets/03-asugo/portraits/">Asugo</a></strong></td>
<td><a href="sheets/03-asugo/portraits/"><img src="docs/previews/portraits-03-asugo.webp" alt="Asugo's eight portraits" width="100%"></a><br>
<sub><a href="sheets/03-asugo/portraits/01_normal.png">normal</a> · <a href="sheets/03-asugo/portraits/02_smile.png">smile</a> · <a href="sheets/03-asugo/portraits/03_wink.png">wink</a> · <a href="sheets/03-asugo/portraits/04_surprised.png">surprised</a> · <a href="sheets/03-asugo/portraits/05_thinking.png">thinking</a> · <a href="sheets/03-asugo/portraits/06_excited.png">excited</a> · <a href="sheets/03-asugo/portraits/07_embarrassed.png">embarrassed</a> · <a href="sheets/03-asugo/portraits/08_laugh.png">laugh</a></sub></td>
</tr>
<tr>
<td width="12%" align="center"><strong><a href="sheets/04-gena/portraits/">Gena</a></strong></td>
<td><a href="sheets/04-gena/portraits/"><img src="docs/previews/portraits-04-gena.webp" alt="Gena's eight portraits" width="100%"></a><br>
<sub><a href="sheets/04-gena/portraits/01_normal.png">normal</a> · <a href="sheets/04-gena/portraits/02_smile.png">smile</a> · <a href="sheets/04-gena/portraits/03_wink.png">wink</a> · <a href="sheets/04-gena/portraits/04_laugh.png">laugh</a> · <a href="sheets/04-gena/portraits/05_surprised.png">surprised</a> · <a href="sheets/04-gena/portraits/06_thinking.png">thinking</a> · <a href="sheets/04-gena/portraits/07_pout.png">pout</a> · <a href="sheets/04-gena/portraits/08_sleepy.png">sleepy</a></sub></td>
</tr>
<tr>
<td width="12%" align="center"><strong><a href="sheets/05-xuji/portraits/">Xuji</a></strong></td>
<td><a href="sheets/05-xuji/portraits/"><img src="docs/previews/portraits-05-xuji.webp" alt="Xuji's eight portraits" width="100%"></a><br>
<sub><a href="sheets/05-xuji/portraits/01_normal.png">normal</a> · <a href="sheets/05-xuji/portraits/02_smile.png">smile</a> · <a href="sheets/05-xuji/portraits/03_wink.png">wink</a> · <a href="sheets/05-xuji/portraits/04_laugh.png">laugh</a> · <a href="sheets/05-xuji/portraits/05_surprised.png">surprised</a> · <a href="sheets/05-xuji/portraits/06_thinking.png">thinking</a> · <a href="sheets/05-xuji/portraits/07_annoyed.png">annoyed</a> · <a href="sheets/05-xuji/portraits/08_teasing.png">teasing</a></sub></td>
</tr>
</table>

Afugo's and Xuji's portraits hold about 220 to 300 pixels of detail across their 512 (`scripts/sharpness.py` marks
them soft): they were drawn small and enlarged.

## Sources

`sources/` keeps what the boards were made from, as DraVee provided it: in `reference_sheets/`, the three sisters'
sheet (`sisters_Aogo_Afugo_Asugo_original.webp`, as uploaded, and its PNG) and Gena and Xuji's joint sheet
(`Gena_Xuji.png`); in `family_sections/`, each sister's strip of the sisters' sheet. They are not in the manifests.

## Checking and updating

    python3 scripts/sheets.py verify      # every PNG as its manifest says, 3/8/4/7/8 per category
    sh tests/test_sheets.sh               # verify passes, and damage on a copy is caught and named
    python3 scripts/cut.py cut            # cut every board's panels into its category images (needs Pillow)
    sh tests/test_cut.sh                  # cut.py remakes them byte for byte: art at 1:1, pure white around, apart
    python3 scripts/sharpness.py sheets/*/portraits   # detail per image; exit 1 if any was drawn small and enlarged
    python3 scripts/previews.py           # this page's pictures, from the boards and the portraits

`cut.py` finds each board's panels itself (their frames, the gaps between them, the divider lines between
sections), names them from its table of the labels printed on each board, in reading order (a new sheet needs its
row there), and keeps of each its art: inside the frame line, which it follows where it tilts, above the label, with
whatever is drawn across the frame. It refuses an image that would leave out any of its panel's art or show ink
from outside the panel. `python3 scripts/cut.py contact DIR` draws every image with its name, for a look before
committing.
After a sheet's images change on purpose, `python3 scripts/sheets.py manifest` writes the manifests again; commit
them with the images.

## Credits and licence

The characters come from Kedr's drawings ([Kedr_bit on X](https://x.com/Kedr_bit)); the layout from lmy414's
[AI-chan Character Design Sheets](https://github.com/lmy414/ai-chan-sheets). [Credits](docs/CREDITS.md) says what
comes from whom, per sheet. The art is CC BY-NC-SA 4.0, non-commercial; the scripts are GPL-3.0-or-later.
[`REUSE.toml`](REUSE.toml) gives the licence of every file.
