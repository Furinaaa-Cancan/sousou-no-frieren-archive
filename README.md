# Frieren Pixel Art GIFs

葬送的芙莉莲 像素风动画 GIF

Cute pixel art animated GIFs of *Frieren: Beyond Journey's End (葬送のフリーレン)*.

> Anime clips → kawaii pixel art with unified palette, scene-specific effects & pastel tint.

## Gallery

### Eating in the Night Market

<p align="center">
  <img src="output/eating_best.gif" alt="Frieren eating at the night market" width="500">
</p>

96px | 36 colors | 19 frames | warm golden glow + pastel pink wash

---

### Sleepy Frieren

<p align="center">
  <img src="output/sleepy_best.gif" alt="Sleepy Frieren" width="500">
</p>

96px | 32 colors | 50 frames | cool dream dust + lavender wash

---

### Smug Frieren

<p align="center">
  <img src="output/smug_best.gif" alt="Smug Frieren" width="480">
</p>

96px | 28 colors | 51 frames | warm tone + pastel peach wash

---

### Frieren Sigh

<p align="center">
  <img src="output/sigh_best.gif" alt="Frieren sighing" width="480">
</p>

96px | 28 colors | 78 frames | cool tone + lavender wash

---

### Peaceful Sleep

<p align="center">
  <img src="output/peaceful_sleep_best.gif" alt="Frieren peaceful sleeping" width="500">
</p>

96px | 24 colors | 47 frames | soft warm tone + cream wash

## How It Works

```
Anime GIF → Full Frame Extraction → Unified Palette → Stylization → Kawaii Layer → Pixel Art GIF
```

### Pipeline

1. **Full frame extraction** — all frames preserved, original timing kept
2. **Unified palette** — median-cut quantization across ALL frames, no inter-frame flicker
3. **Color enhancement** — saturation, contrast, sharpness boost before downscale
4. **Scene tone shift** — warm/cool per scene
5. **Lanczos downscale → palette mapping → subtle edge darkening**
6. **Smart shimmer** — luminance-weighted brightness breathing
7. **Kawaii layer** — pastel color wash per scene
8. **Nearest-neighbor upscale** — clean pixel scaling at 6x

## Generate

```bash
pip install Pillow numpy

python make_best.py
```

## License

Fan art for personal/non-commercial use. Characters belong to Kanehito Yamada and Tsukasa Abe.
