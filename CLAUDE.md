# Frieren Pixel Art GIF Project

## Interaction Protocol

运用第一性原理思考，拒绝经验主义和路径盲从。不要假设用户完全清楚目标，保持审慎，从原始需求和问题出发。若目标模糊请停下讨论，若目标清晰但路径非最优，请直接建议更短、更低成本的办法。

所有回答必须分为两个部分：
1. **直接执行**：按照当前要求和逻辑，直接给出任务结果。
2. **深度交互**：基于底层逻辑对原始需求进行"审慎挑战"。

## Project Goal

将动漫 GIF 转换为卡哇伊像素风 GIF。当前专注两个场景：eating（夜市吃东西）和 sleepy（困困芙莉莲）。

## Project Structure

```
make_best.py       # 主入口 — 唯一需要运行的脚本
source_gifs/       # 原始动漫 GIF 素材
output/            # 生成产物（eating_best.gif / sleepy_best.gif）
```

## Key Rules

- **只做两个场景**：eating 和 sleepy，不做其他
- **不要叠加装饰粒子**：不要 mini hearts、不要十字星 cross sparkles
- **卡哇伊层**：只用 pastel wash（eating 暖粉 / sleepy 薰衣草）
- **统一调色板**：所有帧共享 median-cut 量化色板，消除帧间闪烁
- **全帧保留**：不丢帧，保持原始帧率
- **每个场景只输出一个文件**：不做多变体
- **修改管线后必须同步 README**

## Dependencies

```
Pillow numpy
```

## Generate

```bash
python make_best.py
```
