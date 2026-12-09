# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
"""The display's backdrop: the cabinet's sunburst, rays of orange from a sun low on the
horizon, over the apron's navy. Dim, so the score reads over it.

    uv run scripts/sunburst.py

writes assets/images/sunburst.png, 1920x720 (the backbox display).
"""

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

WIDTH, HEIGHT = 1920, 720
TOP, BOTTOM = (10, 14, 58), (22, 30, 112)      # navy, darker at the top
RAY = (226, 72, 42)                            # the cabinet's orange-red
RAYS = 36                                      # across the half circle
RAY_WIDTH = 0.18                               # of each ray's share of the half circle
RAY_STRENGTH = 0.25                            # how much of the ray shows over the navy
SUN = (WIDTH / 2, HEIGHT * 1.18)               # below the bottom edge: the sun is setting
GLOW = (255, 120, 40)

OUT = Path(__file__).parents[1] / "assets" / "images" / "sunburst.png"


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
    return mask.filter(ImageFilter.GaussianBlur(1))


def glow() -> Image.Image:
    """The sun's glow along the bottom edge, as a mask."""
    mask = Image.new("L", (WIDTH, HEIGHT), 0)
    draw = ImageDraw.Draw(mask)
    radius = HEIGHT * 0.75
    box = [SUN[0] - radius * 1.6, SUN[1] - radius, SUN[0] + radius * 1.6, SUN[1] + radius]
    draw.ellipse(box, fill=45)
    return mask.filter(ImageFilter.GaussianBlur(90))


def main() -> None:
    picture = navy()
    picture.paste(Image.new("RGB", picture.size, RAY), mask=rays())
    picture.paste(Image.new("RGB", picture.size, GLOW), mask=glow())

    OUT.parent.mkdir(parents=True, exist_ok=True)
    picture.save(OUT, optimize=True)
    print(OUT)


if __name__ == "__main__":
    main()
