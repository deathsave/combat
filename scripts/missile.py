# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
"""The missile that flies over as it's launched: white, red and blue like the bomb (bomb.py), with
its engine lit. It points right, as an image that turns has to.

    uv run scripts/missile.py

writes assets/images/missile.png (transparent).
"""

from pathlib import Path

from PIL import Image, ImageDraw

SCALE = 4                                  # drawn big, then shrunk, for smooth edges
WIDTH, HEIGHT = 420, 130
INK = (22, 22, 40)
WHITE = (244, 236, 216)                    # an old white, like the cabinet's
RED = (200, 52, 40)
BLUE = (34, 66, 150)
GOLD = (233, 178, 60)
OUTLINE = 7

TOP, BOTTOM = 41, 89                       # the body's
MIDDLE = (TOP + BOTTOM) / 2

OUT = Path(__file__).parents[1] / "assets" / "images" / "missile.png"


def s(*values: float) -> list[float]:
    return [v * SCALE for v in values]


def mirrored(*points: float) -> list[float]:
    """The same shape on the other side of the body."""
    return [2 * MIDDLE - v if index % 2 else v for index, v in enumerate(points)]


def main() -> None:
    missile = Image.new("RGBA", (WIDTH * SCALE, HEIGHT * SCALE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(missile)
    line = OUTLINE * SCALE

    # the engine's flame: red, with gold and white inside
    flame = s(104, 44, 62, 36, 72, 50, 8, 65, 72, 80, 62, 94, 104, 86)
    draw.polygon(flame, fill=RED, outline=INK, width=line)
    draw.polygon(s(104, 52, 76, 55, 44, 65, 76, 75, 104, 78), fill=GOLD)
    draw.polygon(s(104, 59, 72, 65, 104, 71), fill=WHITE)

    # the fins: a pair at the tail, and a smaller one further up
    tail = (106, TOP + 8, 92, 8, 128, 8, 172, TOP + 8)
    wing = (226, TOP + 8, 222, 20, 242, 20, 276, TOP + 8)
    for fin in (tail, wing):
        draw.polygon(s(*fin), fill=BLUE, outline=INK, width=line)
        draw.polygon(s(*mirrored(*fin)), fill=BLUE, outline=INK, width=line)

    # the nose, then the body over its flat end
    draw.ellipse(s(270, TOP, 412, BOTTOM), fill=RED, outline=INK, width=line)
    draw.rectangle(s(100, TOP, 341, BOTTOM), fill=WHITE, outline=INK, width=line)

    # a nozzle, a red band, and a shine along the top
    draw.rectangle(s(96, TOP - 2, 116, BOTTOM + 2), fill=BLUE, outline=INK, width=line)
    draw.rectangle(s(186, TOP, 210, BOTTOM), fill=RED, outline=INK, width=line)
    draw.line(s(126, TOP + 14, 176, TOP + 14), fill=(255, 255, 255), width=5 * SCALE)
    draw.line(s(220, TOP + 14, 322, TOP + 14), fill=(255, 255, 255), width=5 * SCALE)

    picture = missile.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    picture.save(OUT, optimize=True)
    print(OUT)


if __name__ == "__main__":
    main()
