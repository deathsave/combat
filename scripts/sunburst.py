# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
"""The display's backdrop: the cabinet's sunburst as a 1970s print. Faded orange rays from a sun
low on the horizon over the apron's navy, a halftone screen, paper grain and a darker edge, like
a backglass. Dim, so the score reads over it.

    uv run scripts/sunburst.py

writes assets/images/sunburst.jpg, 1920x720 (the backbox display).
"""

import math
import random
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

WIDTH, HEIGHT = 1920, 720
TOP, BOTTOM = (16, 20, 52), (30, 38, 92)       # faded navy, darker at the top
RAY = (205, 92, 48)                            # the cabinet's orange, as old ink
RAYS = 36                                      # across the half circle
RAY_WIDTH = 0.2                                # of each ray's share of the half circle
RAY_STRENGTH = 0.3                             # how much of the ray shows over the navy
SUN = (WIDTH / 2, HEIGHT * 1.18)               # below the bottom edge: the sun is setting
GLOW = (236, 150, 70)
DOTS = (232, 170, 90)                          # the halftone's ink, over the glow
DOT_SPACING = 14                               # pixels between the halftone's dots
GRAIN = 10                                     # the paper's grain, in levels either way
VIGNETTE = 0.45                                # how dark the edges get

OUT = Path(__file__).parents[1] / "assets" / "images" / "sunburst.jpg"


def navy() -> Image.Image:
    """Top to bottom, darker to lighter."""
    sky = Image.new("RGB", (WIDTH, HEIGHT))
    draw = ImageDraw.Draw(sky)

    for y in range(HEIGHT):
        t = y / (HEIGHT - 1)
        color = tuple(round(a + (b - a) * t) for a, b in zip(TOP, BOTTOM, strict=True))
        draw.line([(0, y), (WIDTH, y)], fill=color)
    return sky


def rays() -> Image.Image:
    """Thin wedges across the half circle, as a mask."""
    mask = Image.new("L", (WIDTH, HEIGHT), 0)
    draw = ImageDraw.Draw(mask)
    reach = math.hypot(WIDTH, HEIGHT) * 1.5
    step = math.pi / RAYS

    for i in range(RAYS):
        middle = math.pi + (i + 0.5) * step
        start, end = middle - step * RAY_WIDTH / 2, middle + step * RAY_WIDTH / 2
        wedge = [
            SUN,
            (SUN[0] + reach * math.cos(start), SUN[1] + reach * math.sin(start)),
            (SUN[0] + reach * math.cos(end), SUN[1] + reach * math.sin(end)),
        ]
        draw.polygon(wedge, fill=round(255 * RAY_STRENGTH))
    return mask.filter(ImageFilter.GaussianBlur(1.5))


def glow() -> Image.Image:
    """The sun's glow along the bottom edge, as a mask."""
    mask = Image.new("L", (WIDTH, HEIGHT), 0)
    draw = ImageDraw.Draw(mask)
    radius = HEIGHT * 0.8
    box = [SUN[0] - radius * 1.7, SUN[1] - radius, SUN[0] + radius * 1.7, SUN[1] + radius]

    draw.ellipse(box, fill=255)
    return mask.filter(ImageFilter.GaussianBlur(110))


def halftone(shade: Image.Image) -> Image.Image:
    """Dots on a grid turned 45 degrees, bigger where ``shade`` is lighter, as a mask."""
    mask = Image.new("L", (WIDTH, HEIGHT), 0)
    draw = ImageDraw.Draw(mask)
    half = DOT_SPACING / 2

    for row in range(-2, HEIGHT // DOT_SPACING + 3):
        for column in range(-2, WIDTH // DOT_SPACING + 3):
            x = column * DOT_SPACING + (half if row % 2 else 0)
            y = row * DOT_SPACING
            if not (0 <= x < WIDTH and 0 <= y < HEIGHT):
                continue
            radius = half * 0.8 * (shade.getpixel((int(x), int(y))) / 255) ** 1.6
            if radius > 0.6:
                draw.ellipse([x - radius, y - radius, x + radius, y + radius], fill=70)
    return mask.filter(ImageFilter.GaussianBlur(0.6))


def grain() -> Image.Image:
    """The paper's grain: noise around middle grey, to add or take away."""
    random.seed(1977)
    noise = Image.new("L", (WIDTH // 2, HEIGHT // 2))
    noise.putdata([128 + random.randint(-GRAIN, GRAIN) for _ in range(noise.width * noise.height)])

    return noise.resize((WIDTH, HEIGHT), Image.Resampling.BILINEAR).convert("RGB")


def vignette() -> Image.Image:
    """White in the middle, darker toward the edges, to multiply by."""
    mask = Image.new("L", (WIDTH, HEIGHT), round(255 * (1 - VIGNETTE)))
    draw = ImageDraw.Draw(mask)
    draw.ellipse([-WIDTH * 0.1, -HEIGHT * 0.35, WIDTH * 1.1, HEIGHT * 1.35], fill=255)

    return mask.filter(ImageFilter.GaussianBlur(160)).convert("RGB")


def main() -> None:
    sun = glow()
    picture = navy()

    picture.paste(Image.new("RGB", picture.size, RAY), mask=rays())
    picture.paste(Image.new("RGB", picture.size, GLOW), mask=sun.point(lambda v: v * 0.22))
    picture.paste(Image.new("RGB", picture.size, DOTS), mask=halftone(sun))
    picture = ImageChops.overlay(picture, grain())
    picture = ImageChops.multiply(picture, vignette())

    OUT.parent.mkdir(parents=True, exist_ok=True)
    picture.save(OUT, quality=90, optimize=True)
    print(OUT)


if __name__ == "__main__":
    main()
