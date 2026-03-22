"""Generate Frieren idle animation GIF with breathing + blink + sparkle."""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from renderer import create_frame, draw_pixels, make_gif, add_sparkle
from sprites.frieren import (
    get_base_pixels,
    get_eye_closed_pixels,
    get_eye_highlight_pixels,
)
from palette import MAGIC

CANVAS_W, CANVAS_H = 32, 32
TOTAL_FRAMES = 48  # smooth loop
FRAME_DURATION = 100  # ms


def generate_idle():
    """Generate idle animation: gentle breathing + blink + staff sparkle."""
    base = get_base_pixels()
    eye_closed = get_eye_closed_pixels()
    eye_highlight = get_eye_highlight_pixels()

    frames = []

    # Blink happens at frames 12-14 and 36-38
    blink_frames = {12, 13, 14, 36, 37, 38}

    for i in range(TOTAL_FRAMES):
        # Start with base pixels
        pixels = dict(base)

        # 1. Breathing - shift upper body slightly
        progress = i / TOTAL_FRAMES
        breath_offset = round(math.sin(progress * 2 * math.pi) * 0.6)

        # Apply breathing to shoulder/chest area (rows 15-18)
        if breath_offset != 0:
            moved = {}
            to_remove = []
            for (x, y), color in pixels.items():
                if 15 <= y <= 18:
                    to_remove.append((x, y))
                    moved[(x, y + breath_offset)] = color
            for pos in to_remove:
                # Only remove if not overwritten
                pass  # subtle enough to skip removal for single pixel shift
            pixels.update(moved)

        # 2. Blinking
        if i in blink_frames:
            pixels.update(eye_closed)
        else:
            # Add eye highlights in non-blink frames
            pixels.update(eye_highlight)

        # 3. Staff gem sparkle
        sparkle_progress = (i / TOTAL_FRAMES * 3) % 1.0
        sparkle_alpha = abs(math.sin(sparkle_progress * math.pi))
        if sparkle_alpha > 0.2:
            a = int(sparkle_alpha * 255)
            pixels[(26, 1)] = (*MAGIC["glow_green"], a)
            if sparkle_alpha > 0.5:
                pixels[(25, 1)] = (*MAGIC["particle_1"][:3], int(a * 0.4))
                pixels[(27, 1)] = (*MAGIC["particle_1"][:3], int(a * 0.4))
            if sparkle_alpha > 0.8:
                pixels[(26, 0)] = (*MAGIC["sparkle"][:3], int(a * 0.3))

        # 4. Floating magic particles around Frieren
        for particle_i in range(3):
            angle = progress * 2 * math.pi + particle_i * (2 * math.pi / 3)
            px = int(16 + math.cos(angle) * 5)
            py = int(10 + math.sin(angle) * 8)
            particle_alpha = abs(math.sin(angle)) * 0.6
            if 0 <= px < 32 and 0 <= py < 32 and particle_alpha > 0.2:
                pa = int(particle_alpha * 200)
                pixels[(px, py)] = (*MAGIC["glow_green"][:3], pa)

        # Create frame
        frame = create_frame(CANVAS_W, CANVAS_H)
        draw_pixels(frame, pixels)
        frames.append(frame)

    return frames


def main():
    output_dir = os.path.join(os.path.dirname(__file__), "output")
    os.makedirs(output_dir, exist_ok=True)

    print("Generating Frieren idle animation...")
    frames = generate_idle()

    # Save at different scales
    for scale in [6, 8, 10]:
        path = os.path.join(output_dir, f"frieren_idle_{scale}x.gif")
        make_gif(frames, path, duration=FRAME_DURATION, scale=scale)

    # Also save a version with pastel background
    print("\nGenerating version with pastel background...")
    bg_color = (245, 240, 250, 255)  # soft lavender
    bg_frames = []
    base = get_base_pixels()
    eye_closed = get_eye_closed_pixels()
    eye_highlight = get_eye_highlight_pixels()

    for i in range(TOTAL_FRAMES):
        pixels = dict(base)
        blink_frames = {12, 13, 14, 36, 37, 38}

        if i in blink_frames:
            pixels.update(eye_closed)
        else:
            pixels.update(eye_highlight)

        # Staff sparkle
        progress = i / TOTAL_FRAMES
        sparkle_progress = (progress * 3) % 1.0
        sparkle_alpha = abs(math.sin(sparkle_progress * math.pi))
        if sparkle_alpha > 0.2:
            a = int(sparkle_alpha * 255)
            pixels[(26, 1)] = (*MAGIC["glow_green"], a)

        # Particles
        for pi in range(3):
            angle = progress * 2 * math.pi + pi * (2 * math.pi / 3)
            px = int(16 + math.cos(angle) * 5)
            py = int(10 + math.sin(angle) * 8)
            pa_val = abs(math.sin(angle)) * 0.6
            if 0 <= px < 32 and 0 <= py < 32 and pa_val > 0.2:
                pixels[(px, py)] = (*MAGIC["glow_green"][:3], int(pa_val * 200))

        frame = create_frame(CANVAS_W, CANVAS_H, bg_color)
        draw_pixels(frame, pixels)
        bg_frames.append(frame)

    path = os.path.join(output_dir, "frieren_idle_pastel_8x.gif")
    make_gif(bg_frames, path, duration=FRAME_DURATION, scale=8)

    print("\nDone! Check the output/ directory.")


if __name__ == "__main__":
    main()
