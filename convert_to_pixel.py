"""Convert images to pixel art style and generate animated GIFs.

Usage:
    # Single image to pixel art
    python convert_to_pixel.py input.png

    # Multiple images as animation frames
    python convert_to_pixel.py frame1.png frame2.png frame3.png

    # All images in a folder
    python convert_to_pixel.py --folder ./frames

    # Custom settings
    python convert_to_pixel.py input.png --size 48 --colors 16 --scale 6
"""

import argparse
import glob
import os
import sys

from PIL import Image
import numpy as np
from pyxelate import Pyx, Pal

sys.path.insert(0, os.path.dirname(__file__))
from renderer import make_gif


def convert_image(input_path, pixel_size=48, n_colors=24, dither="none",
                  palette=None, upscale=6):
    """Convert a single image to pixel art.

    Args:
        input_path: path to source image
        pixel_size: target pixel art resolution (e.g. 48 means 48px tall)
        n_colors: number of colors in palette
        dither: dithering mode ("none", "naive", "bayer", "floyd", "atkinson")
        palette: optional custom palette as numpy array of RGB values
        upscale: how much to scale up the output

    Returns:
        PIL Image of the pixel art (at native low resolution)
    """
    img = Image.open(input_path).convert("RGBA")

    # Calculate dimensions maintaining aspect ratio
    w, h = img.size
    ratio = w / h
    new_h = pixel_size
    new_w = int(pixel_size * ratio)

    # Setup Pyxelate
    pyx = Pyx(
        height=new_h,
        width=new_w,
        color=n_colors,
        dither=dither,
        svd=2,         # sharper edges
        alpha=0.6,     # transparency threshold
    )

    # Convert to numpy array
    img_rgb = img.convert("RGB")
    img_array = np.array(img_rgb)

    # Fit and transform
    pyx.fit(img_array)
    result = pyx.transform(img_array)

    # Convert back to PIL
    result_img = Image.fromarray(result.astype(np.uint8))

    return result_img


def convert_with_transparency(input_path, pixel_size=48, n_colors=24, dither="none"):
    """Convert image to pixel art while preserving transparency."""
    img = Image.open(input_path).convert("RGBA")
    w, h = img.size
    ratio = w / h
    new_h = pixel_size
    new_w = int(pixel_size * ratio)

    # Extract alpha channel
    alpha = img.split()[3]

    # Convert RGB part
    img_rgb = img.convert("RGB")
    img_array = np.array(img_rgb)

    pyx = Pyx(
        height=new_h,
        width=new_w,
        color=n_colors,
        dither=dither,
        svd=2,
        alpha=0.6,
    )
    pyx.fit(img_array)
    result = pyx.transform(img_array)
    result_img = Image.fromarray(result.astype(np.uint8))

    # Resize alpha to match pixel art size
    alpha_small = alpha.resize(result_img.size, Image.NEAREST)

    # Threshold alpha for clean pixel edges
    alpha_clean = alpha_small.point(lambda a: 255 if a > 128 else 0)

    # Combine
    result_rgba = result_img.convert("RGBA")
    result_rgba.putalpha(alpha_clean)

    return result_rgba


def batch_convert_to_gif(input_paths, output_path, pixel_size=48, n_colors=24,
                         dither="none", scale=6, duration=120):
    """Convert multiple images to pixel art frames and create a GIF."""
    frames = []
    # Fit Pyxelate on first image to get consistent palette
    first_img = np.array(Image.open(input_paths[0]).convert("RGB"))

    w, h = Image.open(input_paths[0]).size
    ratio = w / h
    new_h = pixel_size
    new_w = int(pixel_size * ratio)

    pyx = Pyx(
        height=new_h,
        width=new_w,
        color=n_colors,
        dither=dither,
        svd=2,
        alpha=0.6,
    )
    pyx.fit(first_img)

    print(f"Converting {len(input_paths)} frames to {new_w}x{new_h} pixel art...")

    for i, path in enumerate(input_paths):
        img = np.array(Image.open(path).convert("RGB"))
        result = pyx.transform(img)
        frame = Image.fromarray(result.astype(np.uint8)).convert("RGBA")
        frames.append(frame)
        if (i + 1) % 5 == 0:
            print(f"  Frame {i + 1}/{len(input_paths)}")

    make_gif(frames, output_path, duration=duration, scale=scale)
    print(f"Saved: {output_path}")


def simple_pixelate(input_path, pixel_size=48, scale=6):
    """Simple pixelation using resize down then up - fastest, often looks great."""
    img = Image.open(input_path).convert("RGBA")
    w, h = img.size
    ratio = w / h
    new_h = pixel_size
    new_w = int(pixel_size * ratio)

    # Resize down with LANCZOS for quality
    small = img.resize((new_w, new_h), Image.LANCZOS)

    # Quantize colors for pixel art feel
    rgb = small.convert("RGB")
    quantized = rgb.quantize(colors=32, method=Image.Quantize.MEDIANCUT)
    result = quantized.convert("RGB")

    # Re-apply alpha
    alpha_small = img.resize((new_w, new_h), Image.LANCZOS).split()[3]
    alpha_clean = alpha_small.point(lambda a: 255 if a > 128 else 0)
    result_rgba = result.convert("RGBA")
    result_rgba.putalpha(alpha_clean)

    return result_rgba


def main():
    parser = argparse.ArgumentParser(description="Convert images to pixel art GIFs")
    parser.add_argument("inputs", nargs="*", help="Input image path(s)")
    parser.add_argument("--folder", help="Input folder containing images")
    parser.add_argument("--size", type=int, default=48, help="Pixel art height (default: 48)")
    parser.add_argument("--colors", type=int, default=24, help="Number of colors (default: 24)")
    parser.add_argument("--scale", type=int, default=6, help="Output scale (default: 6)")
    parser.add_argument("--duration", type=int, default=120, help="Frame duration in ms (default: 120)")
    parser.add_argument("--dither", default="none", help="Dithering: none, naive, bayer, floyd, atkinson")
    parser.add_argument("--output", "-o", help="Output path")
    parser.add_argument("--simple", action="store_true", help="Use simple pixelation (faster)")
    parser.add_argument("--compare", action="store_true", help="Generate comparison of different settings")

    args = parser.parse_args()

    output_dir = os.path.join(os.path.dirname(__file__), "output")
    os.makedirs(output_dir, exist_ok=True)

    # Gather input files
    inputs = list(args.inputs) if args.inputs else []
    if args.folder:
        for ext in ["*.png", "*.jpg", "*.jpeg", "*.webp"]:
            inputs.extend(sorted(glob.glob(os.path.join(args.folder, ext))))

    if not inputs:
        print("No input files! Usage: python convert_to_pixel.py image.png")
        print("  or: python convert_to_pixel.py --folder ./frames")
        sys.exit(1)

    if args.compare and len(inputs) == 1:
        # Generate comparison with different settings
        input_path = inputs[0]
        name = os.path.splitext(os.path.basename(input_path))[0]
        print(f"Generating comparison for {name}...")

        settings = [
            {"size": 32, "colors": 16, "label": "32px_16c"},
            {"size": 48, "colors": 24, "label": "48px_24c"},
            {"size": 64, "colors": 32, "label": "64px_32c"},
            {"size": 48, "colors": 24, "dither": "bayer", "label": "48px_bayer"},
            {"size": 48, "colors": 16, "label": "48px_16c"},
        ]

        for s in settings:
            label = s.pop("label")
            dither = s.pop("dither", "none")
            result = convert_image(input_path, dither=dither, **s)
            out = os.path.join(output_dir, f"{name}_pixel_{label}.png")
            scaled = result.resize(
                (result.width * args.scale, result.height * args.scale),
                Image.NEAREST,
            )
            scaled.save(out)
            print(f"  Saved: {out}")

        # Also do simple pixelation
        for sz in [32, 48, 64]:
            result = simple_pixelate(input_path, pixel_size=sz)
            out = os.path.join(output_dir, f"{name}_simple_{sz}px.png")
            scaled = result.resize(
                (result.width * args.scale, result.height * args.scale),
                Image.NEAREST,
            )
            scaled.save(out)
            print(f"  Saved: {out}")

        print("Done! Compare results in output/")
        return

    if len(inputs) == 1:
        # Single image
        input_path = inputs[0]
        name = os.path.splitext(os.path.basename(input_path))[0]

        if args.simple:
            result = simple_pixelate(input_path, pixel_size=args.size)
        else:
            result = convert_with_transparency(input_path, pixel_size=args.size,
                                               n_colors=args.colors, dither=args.dither)

        out_path = args.output or os.path.join(output_dir, f"{name}_pixel_{args.size}px.png")
        scaled = result.resize(
            (result.width * args.scale, result.height * args.scale),
            Image.NEAREST,
        )
        scaled.save(out_path)
        print(f"Saved: {out_path} ({result.width}x{result.height} -> {scaled.width}x{scaled.height})")

    else:
        # Multiple images -> animated GIF
        out_path = args.output or os.path.join(output_dir, "pixel_animation.gif")
        batch_convert_to_gif(
            inputs, out_path,
            pixel_size=args.size,
            n_colors=args.colors,
            dither=args.dither,
            scale=args.scale,
            duration=args.duration,
        )


if __name__ == "__main__":
    main()
