# Frieren Pixel Art GIFs ✨

葬送的芙莉莲 像素风动画 GIF 合集

Cute pixel art animated GIFs of characters from *Frieren: Beyond Journey's End (葬送のフリーレン)*.

## Preview

### Standing Idle
<p align="center">
  <img src="output/frieren_stand_animated_bg.gif" alt="Frieren standing idle" width="280">
</p>

### Action Pose
<p align="center">
  <img src="output/frieren_action_animated_bg.gif" alt="Frieren action pose" width="280">
</p>

### Smug Face
<p align="center">
  <img src="output/frieren_smug_animated_bg.gif" alt="Frieren smug face" width="400">
</p>

## Static Pixel Art

| 96px | 128px |
|:----:|:-----:|
| <img src="output/frieren_2_simple_96px_32c.png" width="120"> | <img src="output/frieren_2_simple_128px_32c.png" width="160"> |
| <img src="output/frieren_1_simple_96px_32c.png" width="120"> | <img src="output/frieren_1_simple_128px_32c.png" width="160"> |

## How to Use

### Convert your own images to pixel art

```bash
pip install Pillow pyxelate

# Put images in source_images/ then:
python do_convert.py

# Animate the results:
python animate.py
```

### Custom conversion

```bash
python convert_to_pixel.py your_image.png --size 96 --colors 32 --scale 6
```

## Tech Stack

- **Python + Pillow** — image processing & GIF generation
- **Pyxelate** — advanced image-to-pixel-art conversion
- Simple pixelation (Lanczos downscale + color quantization) — cleanest results for anime art
- Animations: gentle bobbing + floating magic sparkles

## Output Files

| File | Description |
|------|-------------|
| `*_animated_bg.gif` | Animated GIF with pastel background |
| `*_animated.gif` | Animated GIF with transparent background |
| `*_simple_*px_*c.png` | Static pixel art (size × colors) |

## License

Fan art for personal/non-commercial use. Characters belong to Kanehito Yamada & Tsukasa Abe.
