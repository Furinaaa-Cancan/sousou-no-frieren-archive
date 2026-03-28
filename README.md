# Frieren Pixel Art GIFs

葬送的芙莉莲 像素风动画 GIF

Cute pixel art animated GIFs of *Frieren: Beyond Journey's End (葬送のフリーレン)*.

> Anime clips → pixel art stylization with unified palette, scene-specific effects, and full-frame animation.

## Gallery

### Eating in the Night Market

<p align="center">
  <img src="output/eating_best.gif" alt="Frieren eating at the night market" width="500">
</p>

96px | 36 colors | 19 frames | warm golden lantern glow particles

<details>
<summary>More variants</summary>

#### HD (128px, 48 colors)
<p align="center">
  <img src="output/eating_best_hd.gif" alt="Frieren eating HD" width="500">
</p>

#### Soft
<p align="center">
  <img src="output/eating_best_soft.gif" alt="Frieren eating soft" width="500">
</p>

#### Pixel Grid
<p align="center">
  <img src="output/eating_best_grid.gif" alt="Frieren eating with grid" width="500">
</p>

</details>

---

### Sleepy Frieren

<p align="center">
  <img src="output/sleepy_best.gif" alt="Sleepy Frieren" width="500">
</p>

96px | 32 colors | 50 frames | cool blue dream dust particles

<details>
<summary>More variants</summary>

#### HD (128px, 44 colors)
<p align="center">
  <img src="output/sleepy_best_hd.gif" alt="Sleepy Frieren HD" width="500">
</p>

#### Lullaby (ultra-soft)
<p align="center">
  <img src="output/sleepy_best_lullaby.gif" alt="Sleepy Frieren lullaby" width="500">
</p>

#### Pixel Grid
<p align="center">
  <img src="output/sleepy_best_grid.gif" alt="Sleepy Frieren with grid" width="500">
</p>

</details>

## How It Works

```
Anime GIF → Full Frame Extraction → Unified Palette → Stylization → Scene Effects → Pixel Art GIF
```

### Pipeline

1. **Full frame extraction** — all frames preserved, original timing kept
2. **Unified palette** — median-cut quantization across ALL frames combined, eliminating inter-frame color flicker
3. **Color enhancement** — saturation, contrast, sharpness boost before downscale
4. **Scene-specific tone shift** — night market gets warm (+10), sleepy gets cool (-6)
5. **Lanczos downscale** — high-quality resampling to target pixel resolution
6. **Palette mapping** — nearest-color match to the unified palette
7. **Subtle edge darkening** — neighbor-contrast based, adds depth without harsh outlines
8. **Smart shimmer** — brightness breathing weighted by luminance (bright areas shimmer more)
9. **Scene-specific particles** — warm golden glow for night scenes, cool blue dust for dreamy scenes
10. **Nearest-neighbor upscale** — clean pixel scaling, optional ultra-subtle grid overlay

### Key differences from naive pixel art conversion

| Naive approach | This pipeline |
|----------------|---------------|
| Per-frame quantization → color flicker | Unified palette across all frames |
| Drop frames to reduce size | All frames preserved |
| Fixed frame duration | Original per-frame timing |
| Generic green sparkles everywhere | Scene-matched particle effects |
| Uniform brightness shift | Luminance-weighted shimmer |
| Heavy black grid lines | No grid or barely-visible grid |

## Generate

```bash
pip install Pillow numpy

python make_best.py
```

## Tech

- Python + Pillow + NumPy
- Lanczos downscale with cross-frame median-cut quantization
- Neighbor-contrast edge detection
- Per-scene particle systems (warm glow / dream dust)
- Luminance-weighted shimmer animation

## License

Fan art for personal/non-commercial use. Characters belong to Kanehito Yamada and Tsukasa Abe.
