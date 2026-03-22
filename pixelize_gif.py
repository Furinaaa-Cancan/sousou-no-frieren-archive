"""Convert anime GIFs to stylized pixel art GIFs.

Creative pixel art pipeline - NOT a dead copy:
1. Smart downscale → color quantization with curated palette
2. Subtle edge darkening (not blotchy outlines)
3. Color vibrancy boost + warm/cool tone shift
4. Animated magic sparkles & floating particles
5. Optional pixel-grid overlay for retro feel
6. Smooth palette breathing for "living" pixel art
"""

import math
import os
import sys
import random
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import numpy as np

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "output")
os.makedirs(OUTPUT_DIR, exist_ok=True)


def extract_frames(gif_path, max_frames=None, sample_rate=1):
    """Extract frames from GIF, sampling every Nth frame."""
    img = Image.open(gif_path)
    frames = []
    durations = []
    try:
        i = 0
        while True:
            if i % sample_rate == 0:
                frame = img.convert("RGBA")
                frames.append(frame.copy())
                durations.append(img.info.get("duration", 100))
                if max_frames and len(frames) >= max_frames:
                    break
            i += 1
            img.seek(img.tell() + 1)
    except EOFError:
        pass
    avg_dur = sum(durations) // len(durations) if durations else 100
    return frames, avg_dur * sample_rate


def stylize_frame(frame, pixel_h=64, n_colors=20, saturation=1.4,
                  contrast=1.15, warmth=0):
    """Convert a single frame to stylized pixel art."""
    w, h = frame.size
    ratio = w / h
    new_h = pixel_h
    new_w = max(1, int(pixel_h * ratio))

    rgb = frame.convert("RGB")

    # --- Enhance colors BEFORE downscale (more data = better result) ---
    # Saturation boost
    rgb = ImageEnhance.Color(rgb).enhance(saturation)
    # Contrast
    rgb = ImageEnhance.Contrast(rgb).enhance(contrast)
    # Slight sharpening helps edges survive downscale
    rgb = ImageEnhance.Sharpness(rgb).enhance(1.3)

    # --- Warmth shift (adds character) ---
    if warmth != 0:
        arr = np.array(rgb).astype(np.int16)
        arr[:, :, 0] = arr[:, :, 0] + warmth  # red
        arr[:, :, 2] = arr[:, :, 2] - warmth   # blue
        arr = arr.clip(0, 255).astype(np.uint8)
        rgb = Image.fromarray(arr)

    # --- Smart downscale ---
    small = rgb.resize((new_w, new_h), Image.LANCZOS)

    # --- Color quantization ---
    quantized = small.quantize(colors=n_colors, method=Image.Quantize.MEDIANCUT)
    result = quantized.convert("RGB")

    # --- Subtle edge darkening (NOT heavy outlines) ---
    # Use Sobel-like approach: darken pixels where neighbors differ a lot
    arr = np.array(result).astype(np.float32)
    # Calculate local contrast
    padded = np.pad(arr, ((1, 1), (1, 1), (0, 0)), mode="edge")
    diff = np.zeros((new_h, new_w), dtype=np.float32)
    for dy, dx in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        neighbor = padded[1+dy:new_h+1+dy, 1+dx:new_w+1+dx]
        diff += np.sum(np.abs(arr - neighbor), axis=2)
    diff = diff / (4 * 3 * 255)  # normalize to 0-1

    # Gently darken high-contrast edges
    edge_darken = 1.0 - diff * 0.35  # at most 35% darker at strongest edges
    edge_darken = edge_darken.clip(0.65, 1.0)
    for c in range(3):
        arr[:, :, c] = (arr[:, :, c] * edge_darken).clip(0, 255)

    result = Image.fromarray(arr.astype(np.uint8))
    return result


def add_magic_particles(frames, n_particles=8, color=(160, 245, 210),
                        seed=42):
    """Floating green magic particles - Frieren's signature."""
    rng = random.Random(seed)
    w, h = frames[0].size
    total = len(frames)

    particles = []
    for _ in range(n_particles):
        px = rng.randint(1, w - 2)
        py = rng.randint(1, h - 2)
        phase = rng.random() * 2 * math.pi
        speed = 0.5 + rng.random() * 1.5
        float_dx = rng.uniform(-0.5, 0.5)
        float_dy = rng.uniform(-1.0, -0.2)
        particles.append((px, py, phase, speed, float_dx, float_dy))

    new_frames = []
    for i, frame in enumerate(frames):
        f = frame.copy()
        draw = ImageDraw.Draw(f)
        t = i / total

        for px, py, phase, speed, fdx, fdy in particles:
            cycle = t * speed * 2 * math.pi + phase
            alpha = (math.sin(cycle) + 1) / 2

            if alpha > 0.3:
                # Drift position
                x = int(px + math.sin(cycle * 0.7) * 3 + t * fdx * w * 0.2) % w
                y = int(py + t * fdy * h * 0.3 + math.cos(cycle * 0.5) * 2)
                y = max(0, min(h - 1, y))

                bright = int(alpha * 255)
                c = tuple(min(255, int(ch * alpha + (255 - ch) * alpha * 0.3))
                          for ch in color)

                draw.point((x, y), fill=c)

                if alpha > 0.65:
                    dim = tuple(int(ch * 0.6) for ch in c)
                    for ddx, ddy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                        nx, ny = x + ddx, y + ddy
                        if 0 <= nx < w and 0 <= ny < h:
                            draw.point((nx, ny), fill=dim)

        new_frames.append(f)
    return new_frames


def add_shimmer(frames, intensity=6, speed=0.6):
    """Subtle brightness shimmer for living feel."""
    new_frames = []
    total = len(frames)
    for i, frame in enumerate(frames):
        t = i / total
        shift = int(math.sin(t * speed * 2 * math.pi) * intensity)
        if shift == 0:
            new_frames.append(frame)
            continue
        arr = np.array(frame).astype(np.int16) + shift
        arr = arr.clip(0, 255).astype(np.uint8)
        new_frames.append(Image.fromarray(arr))
    return new_frames


def add_pixel_grid(frames, grid_alpha=25):
    """Optional subtle pixel grid overlay for retro CRT feel."""
    if grid_alpha <= 0:
        return frames
    new_frames = []
    w, h = frames[0].size
    # Create grid mask once
    grid = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(grid)
    for x in range(0, w):
        for y in range(0, h):
            # Darken edges of each "pixel" slightly
            if x % 1 == 0 and y % 1 == 0:
                pass  # at native res, each pixel IS one pixel
    # At native res pixel grid doesn't make sense - apply after upscale
    return frames


def upscale_with_grid(frames, scale=5, grid_alpha=20):
    """Nearest-neighbor upscale with optional pixel grid overlay."""
    result = []
    for f in frames:
        big = f.resize((f.width * scale, f.height * scale), Image.NEAREST)

        if grid_alpha > 0:
            # Add subtle grid lines between pixels
            draw = ImageDraw.Draw(big)
            w, h = big.size
            ga = grid_alpha
            line_color = (0, 0, 0, ga)

            # Horizontal lines every `scale` pixels
            for y in range(0, h, scale):
                draw.line([(0, y), (w, y)], fill=(0, 0, 0), width=1)
            # Vertical lines
            for x in range(0, w, scale):
                draw.line([(x, 0), (x, h)], fill=(0, 0, 0), width=1)

            # Blend: darken grid lines slightly
            # Since we drew on RGB directly, use alpha approach
            arr = np.array(big).astype(np.int16)
            # The grid lines are now black - blend them back partially
            # Actually let's just make them slightly darker, not full black
            grid_mask = np.zeros((h, w), dtype=bool)
            for y in range(0, h, scale):
                grid_mask[y, :] = True
            for x in range(0, w, scale):
                grid_mask[:, x] = True

            blend = 1.0 - (grid_alpha / 255.0)
            for c in range(min(3, arr.shape[2])):
                channel = arr[:, :, c].astype(float)
                channel[grid_mask] *= blend
                arr[:, :, c] = channel.clip(0, 255).astype(np.int16)

            big = Image.fromarray(arr.clip(0, 255).astype(np.uint8))

        result.append(big)
    return result


def save_gif(frames, output_path, duration=100):
    """Save RGB frames as optimized GIF."""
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

    gif_frames[0].save(
        output_path,
        save_all=True,
        append_images=gif_frames[1:],
        duration=duration,
        loop=0,
        optimize=True,
    )
    size_kb = os.path.getsize(output_path) / 1024
    print(f"  -> {os.path.basename(output_path)} ({len(frames)}f, {duration}ms, {size_kb:.0f}KB)")


def process_gif(input_path, name, pixel_h=64, n_colors=22, sample_rate=2,
                scale=5, saturation=1.4, contrast=1.15, warmth=0,
                sparkles=True, grid=0, shimmer=5, duration_override=None):
    """Full pipeline: anime GIF → stylized pixel art GIF."""
    print(f"\n{'='*50}")
    print(f"  {name}")
    print(f"  {pixel_h}px | {n_colors} colors | 1/{sample_rate} sample | {scale}x")
    print(f"{'='*50}")

    # Extract
    frames, src_duration = extract_frames(input_path, sample_rate=sample_rate)
    duration = duration_override or max(80, min(200, src_duration))
    print(f"  {len(frames)} frames, {duration}ms/frame")

    # Stylize
    styled = [stylize_frame(f, pixel_h=pixel_h, n_colors=n_colors,
                            saturation=saturation, contrast=contrast,
                            warmth=warmth)
              for f in frames]

    # Shimmer
    if shimmer > 0:
        styled = add_shimmer(styled, intensity=shimmer, speed=0.6)

    # Sparkles
    if sparkles:
        styled = add_magic_particles(styled, n_particles=6,
                                     color=(160, 245, 210))

    # Upscale + optional grid
    big = upscale_with_grid(styled, scale=scale, grid_alpha=grid)

    # Save with sparkles
    save_gif(big, os.path.join(OUTPUT_DIR, f"{name}_pixel.gif"), duration)

    # Save "no grid" version if grid was on
    if grid > 0:
        big_nogrid = upscale_with_grid(styled, scale=scale, grid_alpha=0)
        save_gif(big_nogrid, os.path.join(OUTPUT_DIR, f"{name}_pixel_nogrid.gif"), duration)

    # Save extra version: more colors, softer style
    styled_soft = [stylize_frame(f, pixel_h=pixel_h + 16, n_colors=n_colors + 10,
                                 saturation=1.2, contrast=1.05, warmth=warmth)
                   for f in frames]
    styled_soft = add_shimmer(styled_soft, intensity=3, speed=0.4)
    if sparkles:
        styled_soft = add_magic_particles(styled_soft, n_particles=4,
                                          color=(180, 230, 255), seed=99)
    big_soft = upscale_with_grid(styled_soft, scale=scale, grid_alpha=0)
    save_gif(big_soft, os.path.join(OUTPUT_DIR, f"{name}_pixel_soft.gif"), duration)


def main():
    source_dir = os.path.join(os.path.dirname(__file__), "source_gifs")

    configs = [
        {
            "file": "frieren_butterfly.gif",
            "name": "frieren_butterfly",
            "pixel_h": 72,
            "n_colors": 24,
            "sample_rate": 2,
            "scale": 4,
            "saturation": 1.5,
            "warmth": 5,
            "grid": 12,
            "shimmer": 4,
            "duration_override": 110,
        },
        {
            "file": "frieren_eating.gif",
            "name": "frieren_eating",
            "pixel_h": 64,
            "n_colors": 24,
            "sample_rate": 2,
            "scale": 5,
            "saturation": 1.5,
            "warmth": 8,       # warm night scene
            "grid": 15,
            "shimmer": 5,
            "duration_override": 100,
        },
        {
            "file": "frieren_sleepy.gif",
            "name": "frieren_sleepy",
            "pixel_h": 64,
            "n_colors": 20,
            "sample_rate": 2,
            "scale": 5,
            "saturation": 1.3,
            "warmth": -5,      # cool winter tone
            "grid": 12,
            "shimmer": 4,
            "duration_override": 120,
        },
        {
            "file": "frieren_gn.gif",
            "name": "frieren_goodnight",
            "pixel_h": 56,
            "n_colors": 16,
            "sample_rate": 2,
            "scale": 5,
            "saturation": 1.2,
            "warmth": -3,
            "grid": 10,
            "shimmer": 6,
            "duration_override": 130,
        },
        {
            "file": "frieren_magic.gif",
            "name": "frieren_magic",
            "pixel_h": 56,
            "n_colors": 20,
            "sample_rate": 3,
            "scale": 5,
            "saturation": 1.6,
            "warmth": 0,
            "grid": 10,
            "shimmer": 6,
            "duration_override": 120,
        },
    ]

    for cfg in configs:
        filepath = cfg.pop("file")
        path = os.path.join(source_dir, filepath)
        if os.path.exists(path):
            process_gif(path, **cfg)
        else:
            print(f"  Skipping {filepath} (not found)")

    print("\n\nAll done!")


if __name__ == "__main__":
    main()
