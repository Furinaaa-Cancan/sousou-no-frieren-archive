"""Core renderer for pixel art GIF generation."""

from PIL import Image, ImageDraw
import math


def create_frame(width, height, bg_color=(0, 0, 0, 0)):
    """Create a single transparent frame at native pixel resolution."""
    img = Image.new("RGBA", (width, height), bg_color)
    return img


def draw_pixels(img, pixel_data):
    """Draw pixels from a dict of {(x, y): (r, g, b, a)} or {(x, y): (r, g, b)}.

    pixel_data can also be a list of ((x, y), color) tuples for ordering.
    """
    draw = ImageDraw.Draw(img)
    items = pixel_data.items() if isinstance(pixel_data, dict) else pixel_data
    for (x, y), color in items:
        if len(color) == 3:
            color = (*color, 255)
        if color[3] > 0:
            draw.point((x, y), fill=color)
    return img


def scale_image(img, scale=6):
    """Scale up pixel art with nearest-neighbor interpolation."""
    w, h = img.size
    return img.resize((w * scale, h * scale), Image.NEAREST)


def make_gif(frames, output_path, duration=120, scale=6, loop=0):
    """Compile frames into an animated GIF.

    Args:
        frames: list of PIL Image objects at native resolution
        output_path: where to save the GIF
        duration: ms per frame
        scale: upscale factor
        loop: 0 = infinite loop
    """
    scaled = []
    for f in frames:
        s = scale_image(f, scale)
        # Convert RGBA to palette mode for GIF
        # Use a clean background color for transparency
        bg = Image.new("RGBA", s.size, (0, 0, 0, 0))
        composite = Image.alpha_composite(bg, s)
        # Convert to P mode with transparency
        rgba = composite
        alpha = rgba.split()[3]
        p_img = rgba.convert("RGB").convert("P", palette=Image.ADAPTIVE, colors=255)
        # Set transparency for pixels where alpha is 0
        mask = Image.eval(alpha, lambda a: 255 if a <= 128 else 0)
        p_img.paste(255, mask)
        p_img.info["transparency"] = 255
        scaled.append(p_img)

    scaled[0].save(
        output_path,
        save_all=True,
        append_images=scaled[1:],
        duration=duration,
        loop=loop,
        disposal=2,  # restore to background
        transparency=255,
    )
    print(f"Saved: {output_path} ({len(frames)} frames, {scale}x scale, {duration}ms/frame)")


def apply_breathing(pixels, frame_index, total_frames, affected_rows, shift_amount=1):
    """Apply subtle vertical breathing animation to specific rows.

    Returns a new pixel dict with affected rows shifted up/down.
    """
    # Sine wave for smooth breathing
    progress = frame_index / total_frames
    offset = round(math.sin(progress * 2 * math.pi) * shift_amount)

    new_pixels = {}
    for (x, y), color in pixels.items():
        if y in affected_rows:
            new_pixels[(x, y + offset)] = color
        else:
            new_pixels[(x, y)] = color
    return new_pixels


def apply_blink(pixels, frame_index, blink_frames, eye_pixels, closed_eye_pixels):
    """Replace eye pixels with closed eye pixels during blink frames."""
    if frame_index in blink_frames:
        new_pixels = dict(pixels)
        # Remove open eye pixels
        for pos in eye_pixels:
            if pos in new_pixels:
                del new_pixels[pos]
        # Add closed eye pixels
        new_pixels.update(closed_eye_pixels)
        return new_pixels
    return pixels


def add_sparkle(pixels, x, y, frame_index, total_frames, color=(255, 255, 255)):
    """Add a twinkling sparkle effect at position."""
    progress = (frame_index / total_frames) % 1.0
    alpha_cycle = abs(math.sin(progress * math.pi))

    if alpha_cycle > 0.3:
        a = int(alpha_cycle * 255)
        c = (*color, a)
        new_pixels = dict(pixels)
        new_pixels[(x, y)] = c
        # Cross pattern for sparkle
        if alpha_cycle > 0.6:
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                new_pixels[(x + dx, y + dy)] = (*color, int(a * 0.5))
        return new_pixels
    return pixels
