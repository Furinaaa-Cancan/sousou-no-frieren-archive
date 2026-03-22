"""Convert source images to pixel art - with proper alpha handling."""

import os
import sys
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))

try:
    from pyxelate import Pyx
except ImportError:
    print("pip install pyxelate first")
    sys.exit(1)

SOURCE_DIR = os.path.join(os.path.dirname(__file__), "source_images")
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "output")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Background colors to try
BG_COLORS = {
    "lavender": (245, 240, 252),
    "mint": (235, 250, 242),
    "cream": (255, 250, 240),
}


def flatten_alpha(img, bg_color=(245, 240, 252)):
    """Composite RGBA image onto solid background, return RGB + alpha mask."""
    img = img.convert("RGBA")
    bg = Image.new("RGBA", img.size, (*bg_color, 255))
    composite = Image.alpha_composite(bg, img)
    alpha = img.split()[3]
    return composite.convert("RGB"), alpha


def convert_pyxelate(input_path, pixel_height, n_colors, dither, scale,
                     bg_color=(245, 240, 252), bg_name="", keep_alpha=True):
    """Convert with Pyxelate, properly handling transparency."""
    img = Image.open(input_path).convert("RGBA")
    w, h = img.size
    ratio = w / h
    new_h = pixel_height
    new_w = max(1, int(pixel_height * ratio))

    # Flatten onto solid bg before processing
    rgb, alpha = flatten_alpha(img, bg_color)
    rgb_array = np.array(rgb)

    pyx = Pyx(
        height=new_h,
        width=new_w,
        palette=n_colors,
        dither=dither,
        svd=True,
        alpha=0.6,
    )
    pyx.fit(rgb_array)
    result = pyx.transform(rgb_array)
    result_img = Image.fromarray(result.astype(np.uint8))

    if keep_alpha:
        # Downscale alpha mask and re-apply
        alpha_small = alpha.resize(result_img.size, Image.LANCZOS)
        alpha_clean = alpha_small.point(lambda a: 255 if a > 128 else 0)
        result_rgba = result_img.convert("RGBA")
        result_rgba.putalpha(alpha_clean)
        final = result_rgba
    else:
        # Keep the background
        final = result_img.convert("RGBA")

    scaled = final.resize(
        (final.width * scale, final.height * scale), Image.NEAREST
    )

    name = os.path.splitext(os.path.basename(input_path))[0]
    alpha_tag = "" if keep_alpha else f"_bg{bg_name}"
    out_name = f"{name}_pyx_{pixel_height}px_{n_colors}c{alpha_tag}.png"
    out_path = os.path.join(OUTPUT_DIR, out_name)
    scaled.save(out_path)
    print(f"  -> {out_name} ({final.width}x{final.height} -> {scaled.width}x{scaled.height})")
    return final


def simple_pixelate(input_path, pixel_height, scale, bg_color=(245, 240, 252),
                    n_colors=32, keep_alpha=True):
    """Simple high-quality pixelation using Lanczos downscale + color quantize."""
    img = Image.open(input_path).convert("RGBA")
    w, h = img.size
    ratio = w / h
    new_h = pixel_height
    new_w = max(1, int(pixel_height * ratio))

    # Flatten for clean color quantization
    rgb, alpha = flatten_alpha(img, bg_color)

    # Downscale with high quality
    small_rgb = rgb.resize((new_w, new_h), Image.LANCZOS)

    # Quantize colors for pixel art feel
    q = small_rgb.quantize(colors=n_colors, method=Image.Quantize.MEDIANCUT)
    result = q.convert("RGB").convert("RGBA")

    if keep_alpha:
        alpha_small = alpha.resize((new_w, new_h), Image.LANCZOS)
        alpha_clean = alpha_small.point(lambda a: 255 if a > 128 else 0)
        result.putalpha(alpha_clean)

    scaled = result.resize(
        (result.width * scale, result.height * scale), Image.NEAREST
    )

    name = os.path.splitext(os.path.basename(input_path))[0]
    alpha_tag = "" if keep_alpha else "_withbg"
    out_name = f"{name}_simple_{pixel_height}px_{n_colors}c{alpha_tag}.png"
    out_path = os.path.join(OUTPUT_DIR, out_name)
    scaled.save(out_path)
    print(f"  -> {out_name} ({result.width}x{result.height} -> {scaled.width}x{scaled.height})")
    return result


def main():
    images = sorted(
        [os.path.join(SOURCE_DIR, f) for f in os.listdir(SOURCE_DIR)
         if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp"))]
    )
    if not images:
        print("No images in source_images/")
        return

    print(f"Found {len(images)} source images.\n")

    for img_path in images:
        name = os.path.basename(img_path)
        print(f"\n=== {name} ===")

        bg = BG_COLORS["lavender"]

        # --- Pyxelate at higher resolutions ---
        for size in [64, 96, 128]:
            convert_pyxelate(img_path, pixel_height=size, n_colors=24,
                             dither="none", scale=4, bg_color=bg, keep_alpha=True)

        # With background kept (no alpha cutout)
        convert_pyxelate(img_path, pixel_height=96, n_colors=24,
                         dither="none", scale=4, bg_color=bg,
                         bg_name="lavender", keep_alpha=False)

        # --- Simple pixelation (often better for anime) ---
        for size in [64, 96, 128]:
            simple_pixelate(img_path, pixel_height=size, scale=4,
                            bg_color=bg, n_colors=32, keep_alpha=True)

        # With bg
        simple_pixelate(img_path, pixel_height=96, scale=4,
                        bg_color=bg, n_colors=48, keep_alpha=False)

    print("\n\nDone!")


if __name__ == "__main__":
    main()
