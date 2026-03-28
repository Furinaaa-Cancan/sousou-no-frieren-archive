"""黄金乡篇：漫画黑白原稿 → AI上色 → 像素风

使用方法：
  1. 把漫画黑白页面放到 golden_land_source/ 目录（jpg/png）
  2. python colorize_and_pixelize.py

输出到 output/golden_land/
  - *_colorized.png  — AI上色结果
  - *_pixel.png      — 像素风（低分辨率原图）
  - *_pixel_6x.png   — 像素风（6倍放大）
"""

import os
import sys
import math
import numpy as np
from PIL import Image, ImageEnhance
import matplotlib.pyplot as plt

# ─── Paths ──────────────────────────────────────────────────

BASE_DIR = os.path.dirname(__file__)
SOURCE_DIR = os.path.join(BASE_DIR, "golden_land_source")
OUTPUT_DIR = os.path.join(BASE_DIR, "output", "golden_land")
COLORIZER_DIR = os.path.join(BASE_DIR, "manga-colorization-v2")

os.makedirs(OUTPUT_DIR, exist_ok=True)

# ─── Step 1: AI Colorization ───────────────────────────────

def setup_colorizer():
    """Load the manga-colorization-v2 model."""
    # Must run from the colorizer directory so relative paths work
    original_cwd = os.getcwd()
    os.chdir(COLORIZER_DIR)
    sys.path.insert(0, COLORIZER_DIR)
    from colorizator import MangaColorizator

    device = "cpu"
    gen_path = os.path.join(COLORIZER_DIR, "networks", "generator.zip")
    colorizer = MangaColorizator(device, generator_path=gen_path)
    os.chdir(original_cwd)
    return colorizer


def colorize_image(colorizer, image_path, size=576, denoise=True, sigma=25):
    """Colorize a single B&W manga page."""
    image = plt.imread(image_path)
    colorizer.set_image(image, size=size, apply_denoise=denoise,
                        denoise_sigma=sigma)
    return colorizer.colorize()


# ─── Step 2: Pixel Art Conversion ──────────────────────────

def to_pixel_art(img, pixel_h=80, n_colors=32, saturation=1.3,
                 contrast=1.1, edge_strength=0.2):
    """Convert a color image to pixel art style."""
    if isinstance(img, np.ndarray):
        if img.max() <= 1.0:
            img = (img * 255).clip(0, 255).astype(np.uint8)
        img = Image.fromarray(img)

    img = img.convert("RGB")
    w, h = img.size
    ratio = w / h
    new_w = max(1, int(pixel_h * ratio))

    # Enhance
    img = ImageEnhance.Color(img).enhance(saturation)
    img = ImageEnhance.Contrast(img).enhance(contrast)
    img = ImageEnhance.Sharpness(img).enhance(1.3)

    # Downscale
    small = img.resize((new_w, pixel_h), Image.LANCZOS)

    # Quantize
    quantized = small.quantize(colors=n_colors, method=Image.Quantize.MEDIANCUT)
    result = quantized.convert("RGB")

    # Edge darken
    arr = np.array(result).astype(np.float32)
    ph, pw, _ = arr.shape
    padded = np.pad(arr, ((1, 1), (1, 1), (0, 0)), mode="edge")
    diff = np.zeros((ph, pw), dtype=np.float32)
    for dy, dx in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        neighbor = padded[1+dy:ph+1+dy, 1+dx:pw+1+dx]
        diff += np.sum(np.abs(arr - neighbor), axis=2)
    diff /= (4 * 3 * 255)
    darken = (1.0 - diff * edge_strength).clip(1.0 - edge_strength, 1.0)
    for c in range(3):
        arr[:, :, c] *= darken
    result = Image.fromarray(arr.clip(0, 255).astype(np.uint8))

    return result


def pastel_wash(img, tint=(230, 210, 190), strength=0.06):
    """Light golden pastel tint for the Golden Land feel."""
    arr = np.array(img).astype(np.float32)
    tint_arr = np.array(tint, dtype=np.float32)
    arr = arr * (1.0 - strength) + tint_arr * strength
    return Image.fromarray(arr.clip(0, 255).astype(np.uint8))


# ─── Main Pipeline ─────────────────────────────────────────

def main():
    # Find source images
    exts = ('.jpg', '.jpeg', '.png', '.webp')
    sources = sorted([
        f for f in os.listdir(SOURCE_DIR)
        if f.lower().endswith(exts) and 'colorized' not in f.lower()
        and 'grayscale' not in f.lower()
    ])

    if not sources:
        print("No source images found in golden_land_source/")
        print("Put your manga B&W pages there (jpg/png) and run again.")
        return

    print(f"Found {len(sources)} source images.\n")

    # Load colorizer
    print("Loading AI colorization model...")
    colorizer = setup_colorizer()
    print("Model loaded.\n")

    for fname in sources:
        src_path = os.path.join(SOURCE_DIR, fname)
        name = os.path.splitext(fname)[0]
        print(f"{'='*50}")
        print(f"  {fname}")
        print(f"{'='*50}")

        # Check if already color or B&W
        img_check = Image.open(src_path)
        is_grayscale = (img_check.mode == 'L' or
                        (img_check.mode == 'RGB' and
                         np.std(np.array(img_check).astype(float), axis=2).mean() < 10))

        if is_grayscale:
            # Step 1: Colorize
            print("  [1/3] AI colorizing...")
            colorized = colorize_image(colorizer, src_path, size=576,
                                       denoise=True, sigma=25)

            color_path = os.path.join(OUTPUT_DIR, f"{name}_colorized.png")
            plt.imsave(color_path, colorized)
            print(f"  -> {os.path.basename(color_path)}")
            color_img = colorized
        else:
            print("  [1/3] Already color, skipping colorization.")
            color_img = np.array(img_check.convert("RGB")).astype(np.float32) / 255.0

        # Step 2: Pixel art
        print("  [2/3] Converting to pixel art...")
        pixel = to_pixel_art(color_img, pixel_h=80, n_colors=32,
                             saturation=1.3, contrast=1.1, edge_strength=0.2)

        # Golden land pastel wash
        pixel = pastel_wash(pixel, tint=(240, 220, 180), strength=0.05)

        pixel_path = os.path.join(OUTPUT_DIR, f"{name}_pixel.png")
        pixel.save(pixel_path)
        print(f"  -> {os.path.basename(pixel_path)} ({pixel.size[0]}x{pixel.size[1]})")

        # Step 3: Upscale
        print("  [3/3] Upscaling 6x...")
        scale = 6
        big = pixel.resize((pixel.width * scale, pixel.height * scale),
                           Image.NEAREST)
        big_path = os.path.join(OUTPUT_DIR, f"{name}_pixel_6x.png")
        big.save(big_path)
        print(f"  -> {os.path.basename(big_path)} ({big.size[0]}x{big.size[1]})")

    print(f"\nDone! Results in output/golden_land/")


if __name__ == "__main__":
    main()
