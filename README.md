# Frieren Pixel Art GIFs ✨

葬送的芙莉莲 像素风动画 GIF 合集

Cute pixel art animated GIFs of *Frieren: Beyond Journey's End (葬送のフリーレン)*.

> Anime clips → pixel art stylization with enhanced colors, edge darkening, magic sparkles & shimmer effects.

## Gallery

### Frieren in the Forest 🦋
<p align="center">
  <img src="output/frieren_butterfly_pixel.gif" alt="Frieren with butterflies in the forest" width="500">
</p>

### Eating in the Night Market 🍡
<p align="center">
  <img src="output/frieren_eating_pixel.gif" alt="Frieren eating at night" width="480">
</p>

### Sleepy Frieren 😴
<p align="center">
  <img src="output/frieren_sleepy_pixel.gif" alt="Sleepy Frieren with staff" width="480">
</p>

### Goodnight 🌙
<p align="center">
  <img src="output/frieren_goodnight_pixel.gif" alt="Frieren sleeping goodnight" width="360">
</p>

### Magic ✨
<p align="center">
  <img src="output/frieren_magic_pixel.gif" alt="Frieren casting magic" width="480">
</p>

## How It Works

```
Anime GIF/Video → Frame Extraction → Stylization Pipeline → Pixel Art GIF
```

The pipeline does **NOT** just downscale — it applies creative transformations:

- **Color vibrancy boost** — enhanced saturation for a punchy pixel feel
- **Warm/cool tone shifts** — night scenes get warmer, winter scenes cooler
- **Subtle edge darkening** — neighbor-contrast-based, not harsh outlines
- **Floating magic sparkles** — Frieren's signature green magic particles
- **Brightness shimmer** — subtle breathing animation for a "living" feel
- **Smart color quantization** — limited palette via median-cut for pixel art character

## Generate Your Own

```bash
pip install Pillow pyxelate numpy

# 1. Put your anime GIFs in source_gifs/
# 2. Edit configs in pixelize_gif.py
# 3. Run:
python pixelize_gif.py
```

### Custom single image

```bash
python convert_to_pixel.py your_image.png --size 96 --colors 32 --scale 6
```

## Tech

- Python + Pillow + NumPy
- Lanczos downscale with median-cut quantization
- Neighbor-contrast edge detection for subtle outlines
- Per-frame sparkle and shimmer animation overlay

## License

Fan art for personal/non-commercial use. Characters belong to Kanehito Yamada and Tsukasa Abe.
