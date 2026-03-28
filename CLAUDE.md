# Frieren Pixel Art GIF Project

## Overview

将动漫 GIF 转换为卡哇伊像素风 GIF 的 Python 项目。只做两个场景：eating（夜市吃东西）和 sleepy（困困芙莉莲）。

## Project Structure

```
make_best.py          # 主入口 — 唯一需要运行的脚本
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
output/               # 生成产物（只有 eating_best.gif 和 sleepy_best.gif）
```

## Key Design Decisions

- **只做两个场景**：eating 和 sleepy，不做其他
- **统一调色板**：所有帧共享同一套 median-cut 量化色板，消除帧间闪烁
- **全帧保留**：不做 sample_rate 丢帧，保持原始帧率
- **场景定制特效**：eating 用暖金色灯笼光粒子，sleepy 用冷蓝梦幻尘埃
- **卡哇伊层**：只用 pastel wash（eating 暖粉 / sleepy 薰衣草）
- **不要叠加粒子装饰**：不要 mini hearts、不要十字星 cross sparkles
- **智能 shimmer**：按像素亮度加权，亮区呼吸更明显
- **每个场景只输出一个文件**：不做多变体

## Important Notes

- 修改 make_best.py 后务必同步更新 README.md 中的效果描述
- output/ 只保留 eating_best.gif 和 sleepy_best.gif，不要生成多余文件

## Dependencies

```
Pillow numpy
```

pyxelate 仅在旧脚本中使用（可选）。

## Generate

```bash
python make_best.py
```

## Conventions

- 输出文件命名：`eating_best.gif` / `sleepy_best.gif`
- 源 GIF 放 `source_gifs/`，保持原始分辨率
- 不要在 git 中跟踪 `__pycache__/`、`.pyc`、`.DS_Store`
