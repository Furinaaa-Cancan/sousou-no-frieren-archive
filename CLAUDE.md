# Frieren Golden Land — Manga to Pixel Art

## Interaction Protocol

运用第一性原理思考，拒绝经验主义和路径盲从。不要假设用户完全清楚目标，保持审慎，从原始需求和问题出发。若目标模糊请停下讨论，若目标清晰但路径非最优，请直接建议更短、更低成本的办法。

所有回答必须分为两个部分：
1. **直接执行**：按照当前要求和逻辑，直接给出任务结果。
2. **深度交互**：基于底层逻辑对原始需求进行"审慎挑战"。包括但不限于：质疑动机是否偏离目标（XY 问题）、分析当前路径的弊端、并给出更优雅的替代方案。

## Project Goal

黄金乡篇漫画黑白原稿 → AI上色 → 像素风。核心目的：把没有动画化的黄金乡篇做成像素风艺术作品。

## Project Structure

```
colorize_and_pixelize.py   # 主入口 — 唯一需要运行的脚本
golden_land_source/        # 漫画原稿（Ch.81-100，153页，不入git）
manga-colorization-v2/     # AI上色模型（不入git）
output/golden_land/        # 生成产物
```

## Pipeline

```
B&W manga → AI colorization (manga-colorization-v2 + FFDNet denoise)
→ color enhance → Lanczos downscale → MEDIANCUT 32-color quantization
→ edge darken → golden pastel wash (240,220,180) → 6x upscale → PNG
```

## Key Rules

- **不要叠加装饰**: 不要 hearts、sparkles、十字星等任何覆盖粒子
- **修改管线后必须同步 README**
- **漫画源文件和模型不入 git**: golden_land_source/ 和 manga-colorization-v2/ 在 .gitignore 中
- **自动判断色彩**: 黑白图先 AI 上色再像素化，彩色图跳过上色直接像素化

## Available Source Material

- Ch.81 El Dorado（18页）
- Ch.82 Diagoldze — 万物黄金炼成魔法（19页）
- Ch.83 Stone Bracelet of Servitude（18页）
- Ch.84 Daredevil（18页）
- Ch.85（18页）
- Ch.90（18页）
- Ch.95（19页）
- Ch.100（25页）

## Dependencies

```
Pillow numpy torch torchvision opencv-python matplotlib
```

## Generate

```bash
python colorize_and_pixelize.py
```
