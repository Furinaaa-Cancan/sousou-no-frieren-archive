# Frieren Golden Land — Manga to Pixel Art

葬送的芙莉莲 黄金乡篇 — 漫画黑白原稿 → AI上色 → 像素风

> B&W manga pages → AI colorization with golden hint → LAB warm correction → Pyxelate pixel art.

## Pipeline

```
B&W Manga → FFDNet Denoise → Golden Hint Injection → AI Colorize (768px)
→ LAB Warm Correction → Pyxelate Pixel Art (24 colors) → Edge Darken → 6x Upscale
```

1. **FFDNet denoising** — clean manga scan noise before colorization
2. **Golden color hint injection** — warm golden bias (RGB 210,180,100 at 15%) via model's hint API
3. **AI colorization** — manga-colorization-v2 at 768px resolution
4. **LAB warm correction** — shift a*+2 b*+5 to counter model's cool/purple tendency
5. **Pyxelate pixel art** — per-page fit, 24-color palette, Sobel edge detection, SVD
6. **Edge darkening** — neighbor-contrast depth at 20%
7. **6x nearest-neighbor upscale** — final pixel art output

## Source Material

153 pages from the Golden Land arc (Ch.81-85, 90, 95, 100), covering Macht, Denken, Gluck, and the golden city of Weise.

## Generate

```bash
pip install Pillow numpy torch torchvision opencv-python matplotlib pyxelate tqdm

# Set up manga-colorization-v2 model weights (see CLAUDE.md)
python colorize_and_pixelize.py
```

## License

Fan art for personal/non-commercial use. Characters belong to Kanehito Yamada and Tsukasa Abe.
