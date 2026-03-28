"""黄金乡篇：漫画黑白原稿 → AI上色(+金色hint) → Pyxelate像素风

使用方法：
  1. 把漫画黑白页面放到 golden_land_source/ 目录（jpg/png）
  2. python colorize_and_pixelize.py

管线：
  B&W manga → FFDNet denoise → golden hint injection → colorize (768px)
  → LAB warm correction → Pyxelate pixel art (20-color golden palette)
  → 6x NEAREST upscale → PNG

输出到 output/golden_land/
  - *_colorized.png  — AI上色结果
  - *_pixel.png      — 像素风（低分辨率）
  - *_pixel_6x.png   — 像素风（6倍放大）
"""

import os
import sys
import numpy as np
from PIL import Image
import matplotlib.pyplot as plt
import cv2
from tqdm import tqdm
from pyxelate import Pyx

# ─── Paths ──────────────────────────────────────────────────

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SOURCE_DIR = os.path.join(BASE_DIR, "golden_land_source")
OUTPUT_DIR = os.path.join(BASE_DIR, "output", "golden_land")
COLORIZER_DIR = os.path.join(BASE_DIR, "manga-colorization-v2")
REFERENCE_IMG = os.path.join(SOURCE_DIR, "macht_teaser.jpg")

os.makedirs(OUTPUT_DIR, exist_ok=True)

# ─── Golden Land Palette (20 colors) ────────────────────────

GOLDEN_LAND_PALETTE = np.array([
    # Gold family (8)
    [20, 15, 10],       # near black
    [51, 41, 26],       # dark brown
    [89, 69, 41],       # brown
    [140, 110, 61],     # golden brown
    [181, 150, 79],     # gold
    [209, 186, 110],    # light gold
    [240, 219, 171],    # cream
    [255, 250, 230],    # near white
    # Purple (Frieren/Macht, 3)
    [61, 51, 69],       # dark purple
    [99, 79, 120],      # purple
    [140, 120, 161],    # light purple
    # Green (foliage, 3)
    [41, 61, 51],       # dark green
    [79, 110, 69],      # green
    [120, 150, 99],     # light green
    # Blue (sky/shadow, 1)
    [51, 61, 79],       # dark blue
    # Warm neutrals (4)
    [181, 161, 140],    # warm gray
    [115, 89, 51],      # amber
    [161, 140, 89],     # tan/skin
    [219, 199, 140],    # wheat
    [89, 89, 89],       # neutral gray
], dtype=np.uint8)


# ─── Step 1: AI Colorization ───────────────────────────────

def setup_colorizer():
    """Load manga-colorization-v2 model."""
    original_cwd = os.getcwd()
    os.chdir(COLORIZER_DIR)
    sys.path.insert(0, COLORIZER_DIR)
    from colorizator import MangaColorizator

    gen_path = os.path.join(COLORIZER_DIR, "networks", "generator.zip")
    colorizer = MangaColorizator("cpu", generator_path=gen_path)
    os.chdir(original_cwd)
    return colorizer


def colorize_image(colorizer, image_path, size=768, denoise=True, sigma=25,
                   hint_color=(210, 180, 100), hint_strength=0.15):
    """Colorize a B&W manga page with golden hint injection."""
    image = plt.imread(image_path)
    colorizer.set_image(image, size=size, apply_denoise=denoise,
                        denoise_sigma=sigma)

    # Inject golden color hint
    h, w = colorizer.current_image.shape[2], colorizer.current_image.shape[3]
    hint = np.full((h, w, 3), hint_color, dtype=np.uint8)
    mask = np.ones((h, w), dtype=np.float32) * hint_strength
    colorizer.update_hint(hint, mask)

    return colorizer.colorize()


# ─── Step 2: LAB Warm Correction ────────────────────────────

def warm_correction(img_rgb, a_shift=2, b_shift=5):
    """Shift colors toward warm/golden in LAB space."""
    if img_rgb.max() <= 1.0:
        img_rgb = (img_rgb * 255).clip(0, 255).astype(np.uint8)

    lab = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2LAB).astype(np.float32)
    lab[:, :, 1] += a_shift   # toward warm/red
    lab[:, :, 2] += b_shift   # toward yellow
    lab = lab.clip(0, 255).astype(np.uint8)
    return cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)


# ─── Step 3: Pixel Art Conversion ───────────────────────────

def to_pixel_art(img_rgb, pixel_h=80, n_colors=24, edge_strength=0.2):
    """Convert color image to pixel art with Pyxelate per-image fit."""
    if img_rgb.max() <= 1.0:
        img_rgb = (img_rgb * 255).clip(0, 255).astype(np.uint8)

    h, w = img_rgb.shape[:2]
    ratio = w / h
    is_landscape = w > h

    if is_landscape:
        pyx_w = pixel_h * 2  # 160 for double-page
        pyx_h = max(1, int(pyx_w / ratio))
    else:
        pyx_h = pixel_h
        pyx_w = max(1, int(pyx_h * ratio))

    pyx = Pyx(
        height=pyx_h,
        width=pyx_w,
        depth=1,
        palette=n_colors,
        dither="none",
        sobel=3,
        svd=True,
    )
    pyx.fit(img_rgb)
    result = pyx.transform(img_rgb)

    # Edge darken for depth
    arr = result.astype(np.float32)
    rh, rw, _ = arr.shape
    padded = np.pad(arr, ((1, 1), (1, 1), (0, 0)), mode="edge")
    diff = np.zeros((rh, rw), dtype=np.float32)
    for dy, dx in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        neighbor = padded[1+dy:rh+1+dy, 1+dx:rw+1+dx]
        diff += np.sum(np.abs(arr - neighbor), axis=2)
    diff /= (4 * 3 * 255)
    darken = (1.0 - diff * edge_strength).clip(1.0 - edge_strength, 1.0)
    for c in range(3):
        arr[:, :, c] *= darken

    return Image.fromarray(arr.clip(0, 255).astype(np.uint8))


# ─── Main Pipeline ─────────────────────────────────────────

def main():
    # Find source images (only manga pages, skip reference/promo images)
    exts = ('.jpg', '.jpeg', '.png', '.webp')
    sources = sorted([
        f for f in os.listdir(SOURCE_DIR)
        if f.lower().endswith(exts)
        and f.startswith('ch')  # only chapter pages
    ])

    if not sources:
        print("No manga pages found in golden_land_source/")
        print("Expected files like ch81_p1.jpg, ch82_p1.jpg, etc.")
        return

    print(f"Found {len(sources)} manga pages.\n")

    # Load colorizer
    print("Loading AI colorization model...")
    colorizer = setup_colorizer()
    print("Model loaded.")

    print()

    # Process pages
    skipped = 0
    errors = []

    for fname in tqdm(sources, desc="Processing"):
        src_path = os.path.join(SOURCE_DIR, fname)
        name = os.path.splitext(fname)[0]

        # Skip if already processed (resume support)
        pixel_6x_path = os.path.join(OUTPUT_DIR, f"{name}_pixel_6x.png")
        if os.path.exists(pixel_6x_path):
            skipped += 1
            continue

        try:
            # Check if grayscale
            img_check = Image.open(src_path)
            is_grayscale = (img_check.mode == 'L' or
                            (img_check.mode == 'RGB' and
                             np.std(np.array(img_check).astype(float), axis=2).mean() < 10))

            # Step 1: Colorize
            if is_grayscale:
                colorized = colorize_image(colorizer, src_path, size=768)
                color_path = os.path.join(OUTPUT_DIR, f"{name}_colorized.png")
                plt.imsave(color_path, colorized)
                color_rgb = (colorized * 255).clip(0, 255).astype(np.uint8)
            else:
                color_rgb = np.array(img_check.convert("RGB"))

            # Step 2: LAB warm correction
            color_rgb = warm_correction(color_rgb, a_shift=2, b_shift=5)

            # Step 3: Pixel art (Pyxelate fit per page)
            pixel = to_pixel_art(color_rgb, pixel_h=80, n_colors=24)
            pixel_path = os.path.join(OUTPUT_DIR, f"{name}_pixel.png")
            pixel.save(pixel_path)

            # Step 4: Upscale 6x
            scale = 6
            big = pixel.resize((pixel.width * scale, pixel.height * scale),
                               Image.NEAREST)
            big.save(pixel_6x_path)

        except Exception as e:
            errors.append((fname, str(e)))
            tqdm.write(f"  ERROR: {fname} — {e}")

    # Summary
    processed = len(sources) - skipped - len(errors)
    print(f"\nDone! {processed} processed, {skipped} skipped, {len(errors)} errors.")
    if errors:
        print("Errors:")
        for f, e in errors:
            print(f"  {f}: {e}")
    print(f"Results in output/golden_land/")


if __name__ == "__main__":
    main()
