"""Frieren 极致像素风 GIF — 只做两个，做到最好。

eating: 夜市吃东西 — 暖光、食物质感、灯笼微光、卡哇伊十字星
sleepy: 困困芙莉莲 — 冷色调、柔和呼吸、梦幻尘埃、粉色爱心

核心改进：
- 全帧使用，不丢帧
- 统一调色板（帧间不闪烁）
- 更高分辨率 + 更多色数
- 场景定制特效
- 原始帧率保持
- 卡哇伊层：pastel wash + 十字星闪烁 + 小爱心粒子
"""

import math
import os
import random
from collections import Counter
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import numpy as np

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "output")
SOURCE_DIR = os.path.join(os.path.dirname(__file__), "source_gifs")
os.makedirs(OUTPUT_DIR, exist_ok=True)


# ─── Frame extraction ───────────────────────────────────────

def extract_all_frames(gif_path):
    """Extract ALL frames with their original durations."""
    img = Image.open(gif_path)
    frames = []
    durations = []
    try:
        while True:
            frame = img.convert("RGBA")
            frames.append(frame.copy())
            durations.append(img.info.get("duration", 40))
            img.seek(img.tell() + 1)
    except EOFError:
        pass
    return frames, durations


# ─── Unified palette ────────────────────────────────────────

def build_unified_palette(frames, pixel_h, n_colors):
    """Build a single quantized palette from ALL frames combined.

    This prevents inter-frame color flickering — the #1 artifact
    in naive per-frame quantization.
    """
    w, h = frames[0].size
    ratio = w / h
    new_w = max(1, int(pixel_h * ratio))

    # Sample pixels from all frames into one big array
    all_pixels = []
    for f in frames:
        small = f.convert("RGB").resize((new_w, pixel_h), Image.LANCZOS)
        arr = np.array(small).reshape(-1, 3)
        all_pixels.append(arr)

    combined = np.vstack(all_pixels)

    # Use median-cut on the combined data to get the global palette
    # Create a temporary image from all sampled pixels for quantization
    n_px = combined.shape[0]
    side = int(math.ceil(math.sqrt(n_px)))
    padded = np.zeros((side * side, 3), dtype=np.uint8)
    padded[:n_px] = combined
    tmp_img = Image.fromarray(padded.reshape(side, side, 3))

    quantized = tmp_img.quantize(colors=n_colors, method=Image.Quantize.MEDIANCUT)
    palette_data = quantized.getpalette()[:n_colors * 3]
    palette_colors = [tuple(palette_data[i:i+3]) for i in range(0, len(palette_data), 3)]

    return palette_colors


def apply_palette(img, palette_colors):
    """Map an RGB image to the nearest colors in the given palette."""
    arr = np.array(img).astype(np.float32)  # H x W x 3
    h, w, _ = arr.shape
    pal = np.array(palette_colors, dtype=np.float32)  # N x 3

    # Reshape for broadcasting: (H*W, 1, 3) vs (1, N, 3)
    flat = arr.reshape(-1, 1, 3)
    dists = np.sum((flat - pal[np.newaxis, :, :]) ** 2, axis=2)  # H*W x N
    indices = np.argmin(dists, axis=1)

    result = pal[indices].reshape(h, w, 3).astype(np.uint8)
    return Image.fromarray(result)


# ─── Stylization ────────────────────────────────────────────

def enhance_frame(rgb, saturation=1.4, contrast=1.1, sharpness=1.2, warmth=0):
    """Color enhancement before downscale."""
    rgb = ImageEnhance.Color(rgb).enhance(saturation)
    rgb = ImageEnhance.Contrast(rgb).enhance(contrast)
    rgb = ImageEnhance.Sharpness(rgb).enhance(sharpness)

    if warmth != 0:
        arr = np.array(rgb).astype(np.int16)
        arr[:, :, 0] += warmth
        arr[:, :, 2] -= warmth
        rgb = Image.fromarray(arr.clip(0, 255).astype(np.uint8))

    return rgb


def edge_darken(arr, strength=0.3):
    """Subtle neighbor-contrast edge darkening. Not outlines — just depth."""
    h, w, c = arr.shape
    f = arr.astype(np.float32)
    padded = np.pad(f, ((1, 1), (1, 1), (0, 0)), mode="edge")

    diff = np.zeros((h, w), dtype=np.float32)
    for dy, dx in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        neighbor = padded[1+dy:h+1+dy, 1+dx:w+1+dx]
        diff += np.sum(np.abs(f - neighbor), axis=2)
    diff /= (4 * 3 * 255)

    darken = 1.0 - diff * strength
    darken = darken.clip(1.0 - strength, 1.0)

    for ch in range(3):
        f[:, :, ch] *= darken

    return f.clip(0, 255).astype(np.uint8)


def stylize_frame(frame, pixel_h, palette_colors, saturation=1.4,
                  contrast=1.1, warmth=0, edge_strength=0.25):
    """Full per-frame stylization with unified palette."""
    w, h = frame.size
    ratio = w / h
    new_w = max(1, int(pixel_h * ratio))

    rgb = frame.convert("RGB")
    rgb = enhance_frame(rgb, saturation=saturation, contrast=contrast,
                        sharpness=1.3, warmth=warmth)

    # Downscale
    small = rgb.resize((new_w, pixel_h), Image.LANCZOS)

    # Apply unified palette
    result = apply_palette(small, palette_colors)

    # Edge darken
    arr = edge_darken(np.array(result), strength=edge_strength)
    result = Image.fromarray(arr)

    return result


# ─── Scene-specific effects ─────────────────────────────────

def add_warm_glow_particles(frames, n_particles=10, seed=42):
    """Warm floating light particles for night market scene.

    Orange/golden tones like lantern light, not green magic.
    """
    rng = random.Random(seed)
    w, h = frames[0].size
    total = len(frames)

    colors = [
        (255, 210, 130),  # warm gold
        (255, 190, 100),  # orange gold
        (255, 230, 170),  # pale gold
        (240, 180, 90),   # deep gold
    ]

    particles = []
    for _ in range(n_particles):
        px = rng.randint(1, w - 2)
        py = rng.randint(0, h // 2)  # upper half — light comes from above
        phase = rng.random() * 2 * math.pi
        speed = 0.3 + rng.random() * 0.8
        color = rng.choice(colors)
        particles.append((px, py, phase, speed, color))

    new_frames = []
    for i, frame in enumerate(frames):
        f = frame.copy()
        draw = ImageDraw.Draw(f)
        t = i / total

        for px, py, phase, speed, color in particles:
            cycle = t * speed * 2 * math.pi + phase
            alpha = (math.sin(cycle) + 1) / 2

            if alpha > 0.35:
                x = int(px + math.sin(cycle * 0.5) * 2) % w
                y = int(py + math.cos(cycle * 0.3) * 1.5)
                y = max(0, min(h - 1, y))

                c = tuple(min(255, int(ch * alpha)) for ch in color)
                draw.point((x, y), fill=c)

                if alpha > 0.6:
                    dim = tuple(int(ch * 0.5) for ch in c)
                    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < w and 0 <= ny < h:
                            draw.point((nx, ny), fill=dim)

        new_frames.append(f)
    return new_frames


def add_dream_dust(frames, n_particles=8, seed=77):
    """Soft drifting dust/motes for sleepy/dreamy scene.

    Cool blue-white tones, slow upward drift.
    """
    rng = random.Random(seed)
    w, h = frames[0].size
    total = len(frames)

    colors = [
        (200, 220, 255),  # ice blue
        (230, 240, 255),  # pale blue
        (255, 255, 255),  # white
        (190, 210, 240),  # soft blue
    ]

    particles = []
    for _ in range(n_particles):
        px = rng.randint(1, w - 2)
        py = rng.randint(h // 3, h - 2)
        phase = rng.random() * 2 * math.pi
        speed = 0.2 + rng.random() * 0.5  # slower than warm glow
        color = rng.choice(colors)
        drift_y = rng.uniform(-0.4, -0.1)  # gentle upward
        particles.append((px, py, phase, speed, color, drift_y))

    new_frames = []
    for i, frame in enumerate(frames):
        f = frame.copy()
        draw = ImageDraw.Draw(f)
        t = i / total

        for px, py, phase, speed, color, dy in particles:
            cycle = t * speed * 2 * math.pi + phase
            alpha = (math.sin(cycle) + 1) / 2

            if alpha > 0.3:
                x = int(px + math.sin(cycle * 0.4) * 1.5) % w
                y = int(py + t * dy * h * 0.3)
                y = max(0, min(h - 1, y))

                c = tuple(min(255, int(ch * alpha * 0.8)) for ch in color)
                draw.point((x, y), fill=c)

                # Very faint glow — dreamier
                if alpha > 0.7:
                    faint = tuple(int(ch * 0.3) for ch in c)
                    for dx2, dy2 in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                        nx, ny = x + dx2, y + dy2
                        if 0 <= nx < w and 0 <= ny < h:
                            draw.point((nx, ny), fill=faint)

        new_frames.append(f)
    return new_frames


def pastel_wash(frames, tint=(255, 200, 220), strength=0.08):
    """Overlay a very light pastel tint — gives the kawaii soft feel.

    Not a color replace — just a gentle blend toward the tint color.
    """
    tint_arr = np.array(tint, dtype=np.float32)
    new_frames = []
    for f in frames:
        arr = np.array(f).astype(np.float32)
        arr = arr * (1.0 - strength) + tint_arr * strength
        new_frames.append(Image.fromarray(arr.clip(0, 255).astype(np.uint8)))
    return new_frames


def add_cross_sparkles(frames, n_sparkles=6, seed=33):
    """Pixel-art style cross/star sparkles (✦) that twinkle in and out.

    The classic kawaii sparkle: a center pixel + 4 cross arms that
    grow/shrink with the twinkle cycle.
    """
    rng = random.Random(seed)
    w, h = frames[0].size
    total = len(frames)

    sparkles = []
    for _ in range(n_sparkles):
        sx = rng.randint(2, w - 3)
        sy = rng.randint(1, h - 3)
        phase = rng.random() * 2 * math.pi
        speed = 0.4 + rng.random() * 0.8
        sparkles.append((sx, sy, phase, speed))

    new_frames = []
    for i, frame in enumerate(frames):
        f = frame.copy()
        draw = ImageDraw.Draw(f)
        t = i / total

        for sx, sy, phase, speed in sparkles:
            cycle = t * speed * 2 * math.pi + phase
            alpha = (math.sin(cycle) + 1) / 2  # 0-1

            if alpha < 0.2:
                pass  # invisible
            elif alpha < 0.5:
                # Just center dot
                bright = int(alpha * 2 * 255)
                draw.point((sx, sy), fill=(255, 255, 255))
            elif alpha < 0.75:
                # Center + short cross (1px arms)
                draw.point((sx, sy), fill=(255, 255, 255))
                dim = (255, 250, 240)
                for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    nx, ny = sx + dx, sy + dy
                    if 0 <= nx < w and 0 <= ny < h:
                        draw.point((nx, ny), fill=dim)
            else:
                # Full cross (2px arms) — peak sparkle
                draw.point((sx, sy), fill=(255, 255, 255))
                for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    nx, ny = sx + dx, sy + dy
                    if 0 <= nx < w and 0 <= ny < h:
                        draw.point((nx, ny), fill=(255, 255, 250))
                for dx, dy in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
                    nx, ny = sx + dx, sy + dy
                    if 0 <= nx < w and 0 <= ny < h:
                        draw.point((nx, ny), fill=(255, 240, 235))

        new_frames.append(f)
    return new_frames


def add_mini_hearts(frames, n_hearts=5, seed=55):
    """Tiny floating pixel hearts — 3x3 pixel heart shape.

    Heart shape at pixel level:
      .X.X.
      XXXXX
      .XXX.
      ..X..
    Scaled to 3x3 for minimal size:
      X.X
      XXX
      .X.
    """
    rng = random.Random(seed)
    w, h = frames[0].size
    total = len(frames)

    # 3x3 heart pattern: relative offsets from center
    heart_shape = [
        (-1, -1), (1, -1),        # top bumps
        (-1, 0), (0, 0), (1, 0),  # middle row
        (0, 1),                    # bottom point
    ]

    hearts = []
    for _ in range(n_hearts):
        hx = rng.randint(3, w - 4)
        hy = rng.randint(2, h - 4)
        phase = rng.random() * 2 * math.pi
        speed = 0.3 + rng.random() * 0.6
        drift_y = rng.uniform(-0.5, -0.15)  # float up
        # Pink tones
        color = rng.choice([
            (255, 180, 200),  # soft pink
            (255, 160, 190),  # medium pink
            (255, 200, 210),  # pale pink
            (250, 150, 180),  # rose
        ])
        hearts.append((hx, hy, phase, speed, drift_y, color))

    new_frames = []
    for i, frame in enumerate(frames):
        f = frame.copy()
        draw = ImageDraw.Draw(f)
        t = i / total

        for hx, hy, phase, speed, drift_y, color in hearts:
            cycle = t * speed * 2 * math.pi + phase
            alpha = (math.sin(cycle) + 1) / 2

            if alpha > 0.4:
                # Drift position
                x = int(hx + math.sin(cycle * 0.6) * 2) % w
                y = int(hy + t * drift_y * h * 0.4)
                y = max(1, min(h - 2, y))

                c = tuple(min(255, int(ch * alpha)) for ch in color)

                for dx, dy in heart_shape:
                    px, py = x + dx, y + dy
                    if 0 <= px < w and 0 <= py < h:
                        draw.point((px, py), fill=c)

        new_frames.append(f)
    return new_frames


def add_subtle_shimmer(frames, intensity=4, speed=0.4):
    """Very gentle brightness breathing — not the current jarring version."""
    new_frames = []
    total = len(frames)
    for i, frame in enumerate(frames):
        t = i / total
        shift = math.sin(t * speed * 2 * math.pi) * intensity
        if abs(shift) < 0.5:
            new_frames.append(frame)
            continue
        arr = np.array(frame).astype(np.float32)
        # Apply shift non-uniformly: brighter areas shimmer more
        brightness = arr.mean(axis=2, keepdims=True) / 255.0
        arr += shift * brightness  # bright areas get more shimmer
        new_frames.append(Image.fromarray(arr.clip(0, 255).astype(np.uint8)))
    return new_frames


# ─── Upscale ────────────────────────────────────────────────

def upscale_clean(frames, scale):
    """Pure nearest-neighbor upscale. No grid — let the pixels speak."""
    return [f.resize((f.width * scale, f.height * scale), Image.NEAREST)
            for f in frames]


def upscale_with_subtle_grid(frames, scale, opacity=0.08):
    """Upscale with barely-there grid lines for retro feel."""
    result = []
    for f in frames:
        big = f.resize((f.width * scale, f.height * scale), Image.NEAREST)
        arr = np.array(big).astype(np.float32)
        h, w, _ = arr.shape

        # Create very subtle darkening at pixel borders
        grid_mask = np.ones((h, w), dtype=np.float32)
        for y in range(0, h, scale):
            grid_mask[y, :] = 1.0 - opacity
        for x in range(0, w, scale):
            grid_mask[:, x] = 1.0 - opacity

        for c in range(3):
            arr[:, :, c] *= grid_mask

        result.append(Image.fromarray(arr.clip(0, 255).astype(np.uint8)))
    return result


# ─── GIF output ─────────────────────────────────────────────

def save_gif(frames, output_path, durations):
    """Save with per-frame duration for accurate timing."""
    gif_frames = []
    for f in frames:
        if f.mode == "RGBA":
            bg = Image.new("RGB", f.size, (0, 0, 0))
            bg.paste(f, mask=f.split()[3])
            f = bg
        elif f.mode != "RGB":
            f = f.convert("RGB")
        p_img = f.convert("P", palette=Image.ADAPTIVE, colors=256)
        gif_frames.append(p_img)

    # Use per-frame durations if available
    if isinstance(durations, list):
        dur = durations
    else:
        dur = durations

    gif_frames[0].save(
        output_path,
        save_all=True,
        append_images=gif_frames[1:],
        duration=dur,
        loop=0,
        optimize=True,
    )
    size_kb = os.path.getsize(output_path) / 1024
    n = len(frames)
    w, h = frames[0].size
    print(f"  ✓ {os.path.basename(output_path)}: {w}×{h}, {n}f, {size_kb:.0f}KB")


# ─── Scene pipelines ────────────────────────────────────────

def make_eating():
    """夜市吃东西 — 暖光氛围 + kawaii。"""
    print("\n" + "=" * 60)
    print("  🍡 Frieren Eating — Night Market")
    print("=" * 60)

    path = os.path.join(SOURCE_DIR, "frieren_eating.gif")
    frames, durations = extract_all_frames(path)
    print(f"  Source: {len(frames)} frames, {frames[0].size}")

    # ── Config ──
    pixel_h = 96
    n_colors = 36
    saturation = 1.5
    contrast = 1.15
    warmth = 10
    edge_str = 0.25
    scale = 6

    # Build unified palette
    print("  Building unified palette...")
    w, h = frames[0].size
    ratio = w / h
    new_w = max(1, int(pixel_h * ratio))

    # Pre-enhance frames for palette extraction
    enhanced = [enhance_frame(f.convert("RGB"), saturation=saturation,
                              contrast=contrast, warmth=warmth)
                for f in frames]

    # Build palette from enhanced frames
    all_px = []
    for ef in enhanced:
        small = ef.resize((new_w, pixel_h), Image.LANCZOS)
        all_px.append(np.array(small).reshape(-1, 3))
    combined = np.vstack(all_px)

    n_total = combined.shape[0]
    side = int(math.ceil(math.sqrt(n_total)))
    padded = np.zeros((side * side, 3), dtype=np.uint8)
    padded[:n_total] = combined.clip(0, 255).astype(np.uint8)
    tmp = Image.fromarray(padded.reshape(side, side, 3))
    q = tmp.quantize(colors=n_colors, method=Image.Quantize.MEDIANCUT)
    pal_data = q.getpalette()[:n_colors * 3]
    palette = [tuple(pal_data[i:i+3]) for i in range(0, len(pal_data), 3)]
    print(f"  Palette: {len(palette)} colors")

    # ── Stylize all frames ──
    print("  Stylizing frames...")
    styled = [stylize_frame(f, pixel_h=pixel_h, palette_colors=palette,
                            saturation=saturation, contrast=contrast,
                            warmth=warmth, edge_strength=edge_str)
              for f in frames]

    # ── Effects ──
    styled = add_subtle_shimmer(styled, intensity=3, speed=0.5)
    styled = add_warm_glow_particles(styled, n_particles=8, seed=42)

    # ── Kawaii layer ──
    styled = pastel_wash(styled, tint=(255, 210, 200), strength=0.06)  # warm pink

    # ── Output ──
    big = upscale_clean(styled, scale=scale)
    save_gif(big, os.path.join(OUTPUT_DIR, "eating_best.gif"), durations)


def make_sleepy():
    """困困芙莉莲 — 冷色梦幻 + kawaii。"""
    print("\n" + "=" * 60)
    print("  😴 Frieren Sleepy — Dreamy Winter")
    print("=" * 60)

    path = os.path.join(SOURCE_DIR, "frieren_sleepy.gif")
    frames, durations = extract_all_frames(path)
    print(f"  Source: {len(frames)} frames, {frames[0].size}")

    # ── Config ──
    pixel_h = 96
    n_colors = 32
    saturation = 1.3
    contrast = 1.1
    warmth = -6  # cool tone
    edge_str = 0.2  # softer edges for dreamy feel
    scale = 6

    # Build unified palette
    print("  Building unified palette...")
    w, h = frames[0].size
    ratio = w / h
    new_w = max(1, int(pixel_h * ratio))

    enhanced = [enhance_frame(f.convert("RGB"), saturation=saturation,
                              contrast=contrast, warmth=warmth)
                for f in frames]

    all_px = []
    for ef in enhanced:
        small = ef.resize((new_w, pixel_h), Image.LANCZOS)
        all_px.append(np.array(small).reshape(-1, 3))
    combined = np.vstack(all_px)

    n_total = combined.shape[0]
    side = int(math.ceil(math.sqrt(n_total)))
    padded = np.zeros((side * side, 3), dtype=np.uint8)
    padded[:n_total] = combined.clip(0, 255).astype(np.uint8)
    tmp = Image.fromarray(padded.reshape(side, side, 3))
    q = tmp.quantize(colors=n_colors, method=Image.Quantize.MEDIANCUT)
    pal_data = q.getpalette()[:n_colors * 3]
    palette = [tuple(pal_data[i:i+3]) for i in range(0, len(pal_data), 3)]
    print(f"  Palette: {len(palette)} colors")

    # ── Stylize all frames ──
    print("  Stylizing frames...")
    styled = [stylize_frame(f, pixel_h=pixel_h, palette_colors=palette,
                            saturation=saturation, contrast=contrast,
                            warmth=warmth, edge_strength=edge_str)
              for f in frames]

    # ── Effects ──
    styled = add_subtle_shimmer(styled, intensity=3, speed=0.3)
    styled = add_dream_dust(styled, n_particles=6, seed=77)

    # ── Kawaii layer ──
    styled = pastel_wash(styled, tint=(220, 200, 255), strength=0.07)  # cool lavender

    # ── Output ──
    big = upscale_clean(styled, scale=scale)
    save_gif(big, os.path.join(OUTPUT_DIR, "sleepy_best.gif"), durations)


def make_scene(file, name, label, pixel_h=96, n_colors=28, saturation=1.35,
               contrast=1.1, warmth=0, edge_str=0.2, scale=6,
               shimmer_int=3, shimmer_spd=0.4,
               wash_tint=(240, 230, 245), wash_str=0.05):
    """通用场景管线 — 适合人物特写类GIF。"""
    print("\n" + "=" * 60)
    print(f"  {label}")
    print("=" * 60)

    path = os.path.join(SOURCE_DIR, file)
    frames, durations = extract_all_frames(path)
    print(f"  Source: {len(frames)} frames, {frames[0].size}")

    # Build unified palette
    print("  Building unified palette...")
    w, h = frames[0].size
    ratio = w / h
    new_w = max(1, int(pixel_h * ratio))

    enhanced = [enhance_frame(f.convert("RGB"), saturation=saturation,
                              contrast=contrast, warmth=warmth)
                for f in frames]
    all_px = []
    for ef in enhanced:
        small = ef.resize((new_w, pixel_h), Image.LANCZOS)
        all_px.append(np.array(small).reshape(-1, 3))
    combined = np.vstack(all_px)

    n_total = combined.shape[0]
    side = int(math.ceil(math.sqrt(n_total)))
    padded = np.zeros((side * side, 3), dtype=np.uint8)
    padded[:n_total] = combined.clip(0, 255).astype(np.uint8)
    tmp = Image.fromarray(padded.reshape(side, side, 3))
    q = tmp.quantize(colors=n_colors, method=Image.Quantize.MEDIANCUT)
    pal_data = q.getpalette()[:n_colors * 3]
    palette = [tuple(pal_data[i:i+3]) for i in range(0, len(pal_data), 3)]
    print(f"  Palette: {len(palette)} colors")

    # Stylize
    print("  Stylizing frames...")
    styled = [stylize_frame(f, pixel_h=pixel_h, palette_colors=palette,
                            saturation=saturation, contrast=contrast,
                            warmth=warmth, edge_strength=edge_str)
              for f in frames]

    # Shimmer
    styled = add_subtle_shimmer(styled, intensity=shimmer_int, speed=shimmer_spd)

    # Pastel wash
    styled = pastel_wash(styled, tint=wash_tint, strength=wash_str)

    # Output
    big = upscale_clean(styled, scale=scale)
    save_gif(big, os.path.join(OUTPUT_DIR, f"{name}_best.gif"), durations)


# ─── Main ───────────────────────────────────────────────────

def main():
    make_eating()
    make_sleepy()

    # 22 — 得意smug脸（室内暖色）
    make_scene("frieren_smug.gif", "smug", "😏 Frieren Smug",
               pixel_h=96, n_colors=28, saturation=1.3, contrast=1.1,
               warmth=5, edge_str=0.2, scale=6,
               wash_tint=(255, 230, 220), wash_str=0.05)

    # 41 — 拿法杖叹气（户外冷色）
    make_scene("frieren_sigh.gif", "sigh", "😮‍💨 Frieren Sigh",
               pixel_h=96, n_colors=28, saturation=1.3, contrast=1.1,
               warmth=-3, edge_str=0.2, scale=6,
               wash_tint=(220, 230, 245), wash_str=0.05)

    # 37 — 安静睡觉（暖色柔和）
    make_scene("frieren_peaceful_sleep.gif", "peaceful_sleep",
               "😴 Frieren Peaceful Sleep",
               pixel_h=96, n_colors=24, saturation=1.2, contrast=1.05,
               warmth=3, edge_str=0.15, scale=6,
               shimmer_int=2, shimmer_spd=0.3,
               wash_tint=(245, 235, 225), wash_str=0.06)

    print("\n" + "=" * 60)
    print("  Done! Check output/ for results.")
    print("=" * 60)


if __name__ == "__main__":
    main()
