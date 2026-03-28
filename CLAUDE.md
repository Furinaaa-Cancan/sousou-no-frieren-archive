# Frieren Golden Land — Manga to Pixel Art

## Overview

黄金乡篇漫画黑白原稿 → AI上色 → 像素风转换。

## Project Structure

```
colorize_and_pixelize.py   # 主入口 — 漫画上色+像素化管线
golden_land_source/        # 漫画原稿（Ch.81-100，153页，不入git）
manga-colorization-v2/     # AI上色模型（不入git）
output/golden_land/        # 生成产物
```

## Pipeline

```
B&W manga page → AI colorization (manga-colorization-v2) → color enhancement
→ Lanczos downscale → MEDIANCUT quantization → edge darken → golden pastel wash
→ 6x nearest-neighbor upscale → pixel art PNG
```

## Key Design Decisions

- **AI上色模型**: manga-colorization-v2（PyTorch，含FFDNet去噪）
- **自动判断**: 黑白图先上色再像素化，彩色图直接像素化
- **黄金乡专属**: pastel wash 用金色调 (240,220,180)
- **不要叠加粒子装饰**: 不要 hearts、sparkles 等装饰性覆盖物
- **漫画源文件不入git**: golden_land_source/ 在 .gitignore 中

## Dependencies

```
Pillow numpy torch torchvision opencv-python matplotlib
```

## Generate

```bash
# 把漫画页放到 golden_land_source/
python colorize_and_pixelize.py
# 结果在 output/golden_land/
```

## Available Source Material

- Ch.81 El Dorado（18页）
- Ch.82 Diagoldze（19页）
- Ch.83 Stone Bracelet（18页）
- Ch.84 Daredevil（18页）
- Ch.85（18页）
- Ch.90（18页）
- Ch.95（19页）
- Ch.100（25页）
