<div align="center">

# Frieren Pixel Art GIFs

**葬送的芙莉莲 像素风动画 GIF**

Anime clips from *Frieren: Beyond Journey's End* transformed into kawaii pixel art

`unified palette` `scene-tuned color` `pastel wash` `6x nearest-neighbor upscale`

<br>

---

## Gallery

<table>
<tr>
<td align="center">
<img src="output/eating_best.gif" width="380"><br>
<b>Eating in the Night Market</b><br>
<sub>96px | 36 colors | 19 frames</sub>
</td>
<td align="center">
<img src="output/smug_best.gif" width="380"><br>
<b>Smug Frieren</b><br>
<sub>96px | 28 colors | 51 frames</sub>
</td>
</tr>
<tr>
<td align="center">
<img src="output/peaceful_sleep_best.gif" width="380"><br>
<b>Peaceful Sleep</b><br>
<sub>96px | 24 colors | 47 frames</sub>
</td>
<td align="center">
<img src="output/serie_smug_best.gif" width="380"><br>
<b>Serie Smug Throne</b><br>
<sub>96px | 28 colors | 13 frames</sub>
</td>
</tr>
</table>

---

## How It Works

```
Anime GIF  -->  Extract All Frames  -->  Unified Palette (median-cut)
    -->  Color Enhance  -->  Lanczos Downscale  -->  Palette Map
    -->  Edge Darken  -->  Pastel Wash  -->  6x Upscale  -->  Pixel Art GIF
```

| Step | Detail |
|:-----|:-------|
| Frame extraction | All frames preserved, original timing kept |
| Unified palette | Median-cut quantization across ALL frames — no inter-frame flicker |
| Color enhancement | Per-scene saturation, contrast, sharpness & warm/cool tone shift |
| Downscale + palette map | Lanczos to 96px height, then snap to shared palette |
| Edge darkening | Neighbor-contrast darkening for pixel depth |
| Pastel wash | Scene-specific kawaii tint layer |
| Upscale | 6x nearest-neighbor — crisp pixel scaling |

---

## Quick Start

```bash
pip install Pillow numpy
python make_best.py
```

Output lands in `output/`.

---

<sub>Fan art for personal/non-commercial use. Characters belong to Kanehito Yamada & Tsukasa Abe.</sub>

</div>
