# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
"""The falling bomb for laser-guided bombs: red, white and blue, nose down, outlined in ink like
the playfield's art.

    uv run scripts/bomb.py

writes assets/images/bomb.png (transparent).
"""

from pathlib import Path

from PIL import Image, ImageDraw

SCALE = 4                                  # drawn big, then shrunk, for smooth edges
WIDTH, HEIGHT = 120, 300
INK = (22, 22, 40)
WHITE = (244, 236, 216)                    # an old white, like the cabinet's
RED = (200, 52, 40)
BLUE = (34, 66, 150)
OUTLINE = 7

OUT = Path(__file__).parents[1] / "assets" / "images" / "bomb.png"


def s(*values: float) -> list[float]:
    return [v * SCALE for v in values]


def main() -> None:
    bomb = Image.new("RGBA", (WIDTH * SCALE, HEIGHT * SCALE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(bomb)
    line = OUTLINE * SCALE

    # the tail fins (at the top: it falls nose down), with the box fin across them
    fins = s(20, 8, 100, 8, 84, 88, 36, 88)
    draw.polygon(fins, fill=BLUE, outline=INK, width=line)
    draw.rectangle(s(26, 14, 94, 40), fill=BLUE, outline=INK, width=line)
    draw.line(s(60, 8, 60, 96), fill=INK, width=line)

    # the body, and its nose
    body = s(24, 70, 96, 230)
    draw.rounded_rectangle(body, radius=36 * SCALE, fill=WHITE, outline=INK, width=line)
    draw.ellipse(s(24, 180, 96, 292), fill=RED, outline=INK, width=line)
    draw.rectangle(s(28 + OUTLINE / 2, 170, 92 - OUTLINE / 2, 236), fill=WHITE)
    draw.line(s(26, 236, 94, 236), fill=INK, width=line)

    # a red band, and a shine down one side
    draw.rectangle(s(24, 120, 96, 140), fill=RED, outline=INK, width=line)
    draw.line(s(40, 90, 40, 112), fill=(255, 255, 255), width=5 * SCALE)
    draw.line(s(40, 150, 40, 210), fill=(255, 255, 255), width=5 * SCALE)

    picture = bomb.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    picture.save(OUT, optimize=True)
    print(OUT)


if __name__ == "__main__":
    main()
