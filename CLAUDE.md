# Frieren Pixel Art GIF Project

## Overview

将动漫 GIF 转换为风格化像素风 GIF 的 Python 项目。当前专注于两个场景：eating（夜市吃东西）和 sleepy（困困芙莉莲）。

## Project Structure

```
make_best.py          # 主入口 — 专门生成 eating 和 sleepy 的极致版本
pixelize_gif.py       # 旧版通用管线（保留但不再主用）
convert_to_pixel.py   # 单张图片像素化工具（CLI，支持 pyxelate）
do_convert.py         # 批量源图转换（pyxelate + 简单降采样对比）
animate.py            # 静态像素图 → 带动画的 GIF
generate_frieren.py   # 48x48 手绘精灵图 idle 动画
palette.py            # 角色调色板定义
renderer.py           # 底层渲染工具（帧创建、像素绘制、GIF合成）
sprites/frieren.py    # 手绘 48x48 芙莉莲精灵图数据
source_gifs/          # 原始动漫 GIF 素材
source_images/        # 静态图源
output/               # 所有生成产物
```

## Key Design Decisions

- **统一调色板**：所有帧共享同一套 median-cut 量化色板，消除帧间闪烁
- **全帧保留**：不做 sample_rate 丢帧，保持原始帧率
- **场景定制特效**：eating 用暖金色灯笼光粒子，sleepy 用冷蓝梦幻尘埃
- **智能 shimmer**：按像素亮度加权，亮区呼吸更明显

## Dependencies

```
Pillow numpy
```

pyxelate 仅在 convert_to_pixel.py / do_convert.py 中使用（可选）。

## Generate

```bash
python make_best.py
```

输出到 `output/` 目录，每个场景生成 4 个变体（best / hd / soft or lullaby / grid）。

## Conventions

- 输出文件命名：`{scene}_best{_variant}.gif`
- 源 GIF 放 `source_gifs/`，保持原始分辨率
- 不要在 git 中跟踪 `__pycache__/`、`.pyc`、`.DS_Store`
