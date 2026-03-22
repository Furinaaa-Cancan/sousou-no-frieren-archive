"""Create animated GIFs from static pixel art images.

Adds subtle idle animations: gentle bob, magic sparkles, color shimmer.
"""

import math
import os
import sys
import random

from PIL import Image, ImageDraw, ImageFilter
import numpy as np

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "output")


def add_bob_animation(img, total_frames=36, bob_amount=2):
    """Gentle up-down bobbing animation."""
    frames = []
    w, h = img.size
    for i in range(total_frames):
        progress = i / total_frames
        offset_y = round(math.sin(progress * 2 * math.pi) * bob_amount)

        frame = Image.new("RGBA", (w, h + bob_amount * 2 + 2), (0, 0, 0, 0))
        frame.paste(img, (0, bob_amount + 1 + offset_y), img)
        frames.append(frame)
    return frames


def add_sparkles(frames, n_sparkles=6, color=(180, 255, 220, 200), seed=42):
    """Add twinkling magic sparkle particles."""
    rng = random.Random(seed)
    w, h = frames[0].size
    total = len(frames)

    # Pre-generate sparkle positions
    sparkles = []
    for _ in range(n_sparkles):
        sx = rng.randint(int(w * 0.1), int(w * 0.9))
        sy = rng.randint(int(h * 0.1), int(h * 0.7))
        phase = rng.random() * 2 * math.pi
        speed = 0.8 + rng.random() * 1.2
        drift_x = rng.uniform(-0.3, 0.3)
        drift_y = rng.uniform(-0.8, -0.2)  # float upward
        sparkles.append((sx, sy, phase, speed, drift_x, drift_y))

    new_frames = []
    for i, frame in enumerate(frames):
        f = frame.copy()
        draw = ImageDraw.Draw(f)
        progress = i / total

        for sx, sy, phase, speed, dx, dy in sparkles:
            t = progress * speed * 2 * math.pi + phase
            alpha = (math.sin(t) + 1) / 2  # 0-1 pulsing

            if alpha > 0.25:
                # Position drifts over time
                px = int(sx + math.sin(t * 0.7) * 8 + progress * dx * w * 0.3)
                py = int(sy + progress * dy * h * 0.5)
                px = px % w
                py = max(0, min(h - 1, py))

                a = int(alpha * color[3])
                c = (color[0], color[1], color[2], a)

                # Center dot
                draw.point((px, py), fill=c)

                # Cross arms when bright
                if alpha > 0.5:
                    a2 = int(a * 0.5)
                    c2 = (color[0], color[1], color[2], a2)
                    for ddx, ddy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                        x2, y2 = px + ddx, py + ddy
                        if 0 <= x2 < w and 0 <= y2 < h:
                            draw.point((x2, y2), fill=c2)

                if alpha > 0.8:
                    a3 = int(a * 0.25)
                    c3 = (color[0], color[1], color[2], a3)
                    for ddx, ddy in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
                        x3, y3 = px + ddx, py + ddy
                        if 0 <= x3 < w and 0 <= y3 < h:
                            draw.point((x3, y3), fill=c3)

        new_frames.append(f)
    return new_frames


def frames_to_gif(frames, output_path, duration=100):
    """Save frames as animated GIF with transparency."""
    gif_frames = []
    for f in frames:
        bg = Image.new("RGBA", f.size, (0, 0, 0, 0))
        composite = Image.alpha_composite(bg, f)
        rgba = composite
        alpha = rgba.split()[3]
        p_img = rgba.convert("RGB").convert("P", palette=Image.ADAPTIVE, colors=255)
        mask = Image.eval(alpha, lambda a: 255 if a <= 128 else 0)
        p_img.paste(255, mask)
        p_img.info["transparency"] = 255
        gif_frames.append(p_img)

    gif_frames[0].save(
        output_path,
        save_all=True,
        append_images=gif_frames[1:],
        duration=duration,
        loop=0,
        disposal=2,
        transparency=255,
    )
    print(f"Saved GIF: {output_path} ({len(frames)} frames, {duration}ms)")


def frames_to_gif_with_bg(frames, output_path, duration=100, bg_color=(248, 243, 252)):
    """Save frames as GIF with solid background (better quality, no transparency issues)."""
    gif_frames = []
    for f in frames:
        bg = Image.new("RGBA", f.size, (*bg_color, 255))
        composite = Image.alpha_composite(bg, f)
        p_img = composite.convert("RGB").convert("P", palette=Image.ADAPTIVE, colors=256)
        gif_frames.append(p_img)

    gif_frames[0].save(
        output_path,
        save_all=True,
        append_images=gif_frames[1:],
        duration=duration,
        loop=0,
    )
    print(f"Saved GIF: {output_path} ({len(frames)} frames, {duration}ms, with bg)")


def animate_image(input_path, name_prefix, scale=1, total_frames=36, duration=100):
    """Full animation pipeline for a single image."""
    img = Image.open(input_path).convert("RGBA")

    if scale != 1:
        img = img.resize((img.width * scale, img.height * scale), Image.NEAREST)

    # 1. Bob animation
    frames = add_bob_animation(img, total_frames=total_frames, bob_amount=2)

    # 2. Add sparkles (green magic particles - Frieren's signature)
    frames = add_sparkles(
        frames, n_sparkles=8,
        color=(160, 245, 210, 180),  # green magic
    )

    # Save transparent version
    out_transparent = os.path.join(OUTPUT_DIR, f"{name_prefix}_animated.gif")
    frames_to_gif(frames, out_transparent, duration=duration)

    # Save with pastel background
    out_bg = os.path.join(OUTPUT_DIR, f"{name_prefix}_animated_bg.gif")
    frames_to_gif_with_bg(frames, out_bg, duration=duration, bg_color=(248, 243, 252))

    return out_transparent, out_bg


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Best results from conversion step - use simple pixelation outputs
    targets = [
        # (input_path_in_output, name_prefix, extra_scale)
        ("frieren_2_simple_128px_32c.png", "frieren_stand", 1),
        ("frieren_1_simple_96px_32c.png", "frieren_action", 1),
        ("frieren_smug_simple_96px_32c.png", "frieren_smug", 1),
    ]

    for filename, prefix, scale in targets:
        path = os.path.join(OUTPUT_DIR, filename)
        if os.path.exists(path):
            print(f"\n--- Animating {filename} ---")
            animate_image(path, prefix, scale=scale, total_frames=36, duration=110)
        else:
            print(f"Skipping {filename} (not found)")

    print("\nDone!")


if __name__ == "__main__":
    main()
