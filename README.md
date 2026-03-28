# Frieren Golden Land — Manga to Pixel Art

葬送的芙莉莲 黄金乡篇 — 漫画黑白原稿 → AI上色 → 像素风

> Manga B&W pages → AI colorization → pixel art stylization with golden pastel tones.

## Pipeline

```
B&W Manga → AI Colorization → Color Enhancement → Pixel Art
```

1. **AI colorization** — manga-colorization-v2 with FFDNet denoising
2. **Color enhancement** — saturation, contrast, sharpness boost
3. **Lanczos downscale** — to target pixel resolution (80px height)
4. **Median-cut quantization** — 32 color palette
5. **Edge darkening** — neighbor-contrast based depth
6. **Golden pastel wash** — warm golden tint for the Golden Land feel
7. **6x nearest-neighbor upscale** — clean pixel art output

## Generate

```bash
pip install Pillow numpy torch torchvision opencv-python matplotlib

# Set up manga-colorization-v2 model (see CLAUDE.md)
# Put manga pages in golden_land_source/

python colorize_and_pixelize.py
```

## License

Fan art for personal/non-commercial use. Characters belong to Kanehito Yamada and Tsukasa Abe.
