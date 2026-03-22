"""Generate Frieren idle animation GIF - 48x48 official design."""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from renderer import create_frame, draw_pixels, make_gif
from sprites.frieren import (
    get_base_pixels,
    get_eye_closed_pixels,
    get_eye_highlight_pixels,
)
from palette import MAGIC

CANVAS_W, CANVAS_H = 48, 48
TOTAL_FRAMES = 48
FRAME_DURATION = 100  # ms


def generate_idle():
    """Generate idle animation: breathing + blink + staff orb glow + magic particles."""
    base = get_base_pixels()
    eye_closed = get_eye_closed_pixels()
    eye_highlight = get_eye_highlight_pixels()

    frames = []
    blink_frames = {14, 15, 16, 38, 39, 40}

    for i in range(TOTAL_FRAMES):
        pixels = dict(base)
        progress = i / TOTAL_FRAMES

        # 1. Breathing - subtle shift on upper body rows 22-28
        breath_offset = round(math.sin(progress * 2 * math.pi) * 0.5)
        if breath_offset != 0:
            moved = {}
            for (x, y), color in list(pixels.items()):
                if 22 <= y <= 27:
                    moved[(x, y + breath_offset)] = color
            pixels.update(moved)

        # 2. Blinking
        if i in blink_frames:
            pixels.update(eye_closed)
        else:
            pixels.update(eye_highlight)

        # 3. Staff orb glow
        orb_pulse = (math.sin(progress * 4 * math.pi) + 1) / 2  # 0-1 pulsing
        if orb_pulse > 0.3:
            a = int(orb_pulse * 180)
            glow = MAGIC["orb_red_glow"]
            pixels[(37, 3)] = (*glow[:3], a)
            pixels[(38, 3)] = (*glow[:3], int(a * 0.5))
            pixels[(36, 4)] = (*glow[:3], int(a * 0.3))
            pixels[(39, 4)] = (*glow[:3], int(a * 0.3))

        # 4. Floating green magic particles (Frieren's signature magic)
        for pi in range(4):
            angle = progress * 2 * math.pi + pi * (math.pi / 2)
            radius = 8 + math.sin(progress * 3 * math.pi + pi) * 2
            px = int(20 + math.cos(angle) * radius)
            py = int(18 + math.sin(angle) * 10)
            pa_val = (math.sin(angle + progress * math.pi) + 1) / 2 * 0.7
            if 0 <= px < 48 and 0 <= py < 48 and pa_val > 0.15:
                pa = int(pa_val * 200)
                pixels[(px, py)] = (*MAGIC["glow_green"][:3], pa)
                # Smaller secondary particle
                if pa_val > 0.4:
                    px2 = px + (1 if pi % 2 == 0 else -1)
                    py2 = py + (1 if pi < 2 else -1)
                    if 0 <= px2 < 48 and 0 <= py2 < 48:
                        pixels[(px2, py2)] = (*MAGIC["particle_2"][:3], int(pa * 0.4))

        # 5. Hair sway - subtle pigtail movement
        sway = round(math.sin(progress * 2 * math.pi) * 0.8)
        if sway != 0:
            hair_moved = {}
            for (x, y), color in list(pixels.items()):
                # Left pigtail area
                if 9 <= x <= 14 and 1 <= y <= 5:
                    hair_moved[(x + sway, y)] = color
                # Right pigtail area
                if 24 <= x <= 29 and 1 <= y <= 5:
                    hair_moved[(x - sway, y)] = color
            pixels.update(hair_moved)

        frame = create_frame(CANVAS_W, CANVAS_H)
        draw_pixels(frame, pixels)
        frames.append(frame)

    return frames


def main():
    output_dir = os.path.join(os.path.dirname(__file__), "output")
    os.makedirs(output_dir, exist_ok=True)

    print("Generating Frieren idle animation (48x48, official design)...")
    frames = generate_idle()

    # Transparent background versions
    for scale in [6, 8]:
        path = os.path.join(output_dir, f"frieren_idle_{scale}x.gif")
        make_gif(frames, path, duration=FRAME_DURATION, scale=scale)

    # Pastel background version
    print("Generating pastel background version...")
    bg_color = (248, 243, 252, 255)  # soft lavender
    bg_frames = []
    base = get_base_pixels()
    eye_closed = get_eye_closed_pixels()
    eye_highlight = get_eye_highlight_pixels()

    for i in range(TOTAL_FRAMES):
        pixels = dict(base)
        progress = i / TOTAL_FRAMES
        blink_frames = {14, 15, 16, 38, 39, 40}

        if i in blink_frames:
            pixels.update(eye_closed)
        else:
            pixels.update(eye_highlight)

        # Staff orb glow
        orb_pulse = (math.sin(progress * 4 * math.pi) + 1) / 2
        if orb_pulse > 0.3:
            a = int(orb_pulse * 180)
            glow = MAGIC["orb_red_glow"]
            pixels[(37, 3)] = (*glow[:3], a)

        # Magic particles
        for pi in range(4):
            angle = progress * 2 * math.pi + pi * (math.pi / 2)
            radius = 8 + math.sin(progress * 3 * math.pi + pi) * 2
            px = int(20 + math.cos(angle) * radius)
            py = int(18 + math.sin(angle) * 10)
            pa_val = (math.sin(angle + progress * math.pi) + 1) / 2 * 0.7
            if 0 <= px < 48 and 0 <= py < 48 and pa_val > 0.15:
                pixels[(px, py)] = (*MAGIC["glow_green"][:3], int(pa_val * 200))

        frame = create_frame(CANVAS_W, CANVAS_H, bg_color)
        draw_pixels(frame, pixels)
        bg_frames.append(frame)

    path = os.path.join(output_dir, "frieren_idle_pastel_8x.gif")
    make_gif(bg_frames, path, duration=FRAME_DURATION, scale=8)

    print("\nDone! Check output/ directory.")


if __name__ == "__main__":
    main()
