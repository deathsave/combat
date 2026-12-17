# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
"""A high score passed mid-game: the card its initials are on, in three torn pieces, and the
battleship that rams through it, head-on, out of the night.

    uv run scripts/ramming.py

writes assets/images/card_left.png, card_middle.png and card_right.png (each the whole card's size,
see-through but for its piece, so the three are placed alike and fit together), and two videos
(with the ffmpeg command): ramming_approach.mp4, the ship coming on behind the card, its mast above
it, and ramming.mp4, from there, as it rams through. The passing_high_scores mode shows each for as
long as it lasts: change APPROACH and RAM here, change CARD_SECONDS and TORN_SECONDS there.
"""

import math
import random
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).parents[1]
IMAGES, VIDEOS = ROOT / "assets" / "images", ROOT / "assets" / "videos"

# the display's colors (modes/shared/theme.py)
NAVY = (28, 35, 80)
INK = (22, 22, 42)
CREAM = (239, 220, 180)
WHITE = (244, 236, 216)
RED = (201, 64, 47)
BLUE = (44, 74, 158)

# --- the card

CARD = (1344, 396)        # 0.7 of the display wide, 0.55 high
BORDER = 10
TEARS = (1 / 3, 2 / 3)    # across the card: one initial a piece
PAPER = (250, 243, 226)   # the paper inside, where it's torn


def tear(rng, x, height):
    """A ragged line down the card, near ``x``."""
    points, y = [], -10
    while y < height + 10:
        points.append((x + rng.uniform(-14, 14), y))
        y += rng.uniform(8, 22)
    points.append((x + rng.uniform(-14, 14), height + 10))
    return points


def card():
    width, height = CARD
    whole = Image.new("RGBA", CARD, (0, 0, 0, 0))
    draw = ImageDraw.Draw(whole)
    draw.rectangle((0, 0, width - 1, height - 1), fill=CREAM, outline=INK, width=BORDER)
    inset = BORDER * 2.5
    draw.rectangle((inset, inset, width - inset, height - inset), outline=RED, width=4)

    rng = random.Random(1977)
    lines = [tear(rng, width * at, height) for at in TEARS]
    edges = [[(-10, y) for _, y in lines[0]], *lines, [(width + 10, y) for _, y in lines[1]]]

    for name, (left, right) in zip(("left", "middle", "right"), zip(edges, edges[1:])):
        mask = Image.new("L", CARD, 0)
        ImageDraw.Draw(mask).polygon([*left, *reversed(right)], fill=255)
        piece = Image.new("RGBA", CARD, (0, 0, 0, 0))
        piece.paste(whole, mask=mask)

        rim = ImageDraw.Draw(piece)          # the torn edges show the paper inside
        for edge in (left, right):
            if 0 < edge[0][0] < width:
                rim.line(edge, fill=(*PAPER, 255), width=5, joint="curve")
        piece.putalpha(Image.composite(piece.getchannel("A"), mask, mask))

        path = IMAGES / f"card_{name}.png"
        piece.save(path, optimize=True)
        print(path)


# --- the battleship

VIDEO = (960, 360)        # shown at the display's 1920 x 720
FPS = 30
APPROACH, RAM = 1.0, 1.5  # seconds: behind the card, then through it
FAR, BEHIND, NEAR = 0.45, 1.0, 6.0   # how big it is: a hull width of 200 pixels is 1
FILLS = 0.4               # seconds into the ram: the bow fills the display, the card's gone
HORIZON = 0.42            # of the height, from the top
SPRAY = 0.2               # seconds into the ram: it breaks over the bow


def hull_shapes(scale, cx, waterline):
    """The ship head-on, as polygons in pixels: hull, turrets, tower, mast. A unit is 200 pixels
    at scale 1."""
    unit = 200 * scale

    def at(x, y):
        return (cx + x * unit, waterline + y * unit)

    hull = [at(-0.5, -0.38), at(0.5, -0.38), at(0.3, 0.02), at(0, 0.08), at(-0.3, 0.02)]
    stripe = [at(-0.33, -0.02), at(0.33, -0.02), at(0.3, 0.02), at(0, 0.08), at(-0.3, 0.02)]
    turret = [at(-0.17, -0.38), at(0.17, -0.38), at(0.13, -0.5), at(-0.13, -0.5)]
    tower = [at(-0.1, -0.5), at(0.1, -0.5), at(0.07, -0.95), at(-0.07, -0.95)]
    bridge = [at(-0.2, -0.78), at(0.2, -0.78), at(0.2, -0.86), at(-0.2, -0.86)]
    mast = [at(-0.012, -0.95), at(0.012, -0.95), at(0.006, -1.3), at(-0.006, -1.3)]
    guns = [(at(x, -0.44), 0.035 * unit) for x in (-0.07, 0.07)]
    return hull, stripe, [turret, tower, bridge, mast], guns, unit


def scale_at(seconds):
    """Steady behind the card; then it leaps at us."""
    if seconds < APPROACH:
        return FAR + (BEHIND - FAR) * (seconds / APPROACH) ** 2
    ram = (seconds - APPROACH) / FILLS
    return BEHIND * (NEAR / BEHIND) ** (1 - (1 - min(ram, 1)) ** 2)


def frame(seconds):
    width, height = VIDEO
    scale = scale_at(seconds)
    through = seconds / (APPROACH + RAM)

    picture = Image.new("RGB", VIDEO, NAVY)
    draw = ImageDraw.Draw(picture)
    horizon = height * HORIZON
    draw.rectangle((0, horizon, width, height), fill=BLUE)
    for row in range(6):                                 # the swell, in print lines
        y = horizon + (height - horizon) * (row + 1) ** 1.6 / 6**1.6
        draw.line((0, y, width, y), fill=NAVY, width=2)

    shake = 6 * through**3
    rng = random.Random(round(seconds * FPS))     # the same spray every run
    cx = width / 2 + rng.uniform(-shake, shake)
    # nearer, its waterline drops below the horizon: the bow comes at us, not up
    waterline = horizon + 70 * scale + rng.uniform(-shake, shake)
    hull, stripe, upper, guns, unit = hull_shapes(scale, cx, waterline)

    outline = max(2, round(unit * 0.02))
    for shape in upper:
        draw.polygon(shape, fill=(74, 79, 99), outline=INK, width=outline)
    draw.polygon(hull, fill=(58, 62, 82), outline=INK, width=outline)
    draw.polygon(stripe, fill=RED, outline=INK, width=outline)
    for (x, y), radius in guns:
        draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=INK)

    # the bow wave, then the spray breaking over everything
    foam = unit * 0.25
    for side in (-1, 1):
        base = (cx + side * unit * 0.28, waterline + unit * 0.03)
        wide = (base[0] + side * foam * 1.6, base[1] + foam * 0.3)
        draw.polygon([base, wide, (cx, waterline + unit * 0.1)], fill=WHITE)
        draw.polygon(
            [base, (base[0] + side * foam * 0.8, base[1] - foam * 0.25), (cx, waterline)],
            fill=WHITE,
        )
    if seconds > APPROACH + SPRAY:
        burst = (seconds - APPROACH - SPRAY) / (RAM - SPRAY)
        for _ in range(int(260 * burst)):
            angle = rng.uniform(math.pi, 2 * math.pi)
            reach = rng.uniform(0.2, 1.4) * width * burst
            x = width / 2 + math.cos(angle) * reach
            y = height * 0.85 + math.sin(angle) * reach * 0.6
            radius = rng.uniform(4, 18) * (0.5 + burst)
            draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=WHITE)

    return picture


def video(name, start, seconds):
    path = VIDEOS / f"{name}.mp4"
    encoder = subprocess.Popen(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{VIDEO[0]}x{VIDEO[1]}",
            "-r", str(FPS), "-i", "-",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart",
            str(path),
        ],
        stdin=subprocess.PIPE,
    )
    for number in range(round(seconds * FPS)):
        encoder.stdin.write(frame(start + number / FPS).tobytes())
    encoder.stdin.close()
    encoder.wait()
    print(path)


def main():
    IMAGES.mkdir(parents=True, exist_ok=True)
    VIDEOS.mkdir(parents=True, exist_ok=True)
    card()
    video("ramming_approach", 0, APPROACH)
    video("ramming", APPROACH, RAM)


if __name__ == "__main__":
    main()
