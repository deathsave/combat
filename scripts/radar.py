# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
"""The radar the sonar mode shows: a green scope in a cream bezel, its sweep going round, and a gold
blip lighting up each time it passes the target, then fading. It ends on the blip, just lit.

    uv run scripts/radar.py

writes assets/videos/radar.mp4 (with the ffmpeg command). The sonar mode shows it for as long as
it lasts: change SECONDS here, change RADAR_SECONDS there.
"""

import math
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

SIZE = 540                     # pixels, square
SCALE = 2                      # drawn big, then shrunk, for smooth edges
FPS = 30
SECONDS = 2.6
TURN = 1.6                     # seconds for the sweep to go round
TARGET = 200                   # degrees clockwise from the top: the blip, lit just as it ends
TRAIL = 70                     # degrees of glow behind the sweep
BLIP_FADES = 1.1               # seconds for the blip to fade to a third

# the display's colors (modes/shared/theme.py), and the scope's
NAVY = (28, 35, 80)
INK = (22, 22, 42)
CREAM = (239, 220, 180)
GOLD = (233, 178, 60)
GLASS = (9, 26, 20)
PHOSPHOR = (111, 230, 120)
DIM = (38, 92, 56)

OUT = Path(__file__).parents[1] / "assets" / "videos" / "radar.mp4"


def at(angle, radius, middle):
    """A point ``radius`` from the middle, ``angle`` degrees clockwise from the top."""
    turn = math.radians(angle)
    return middle + radius * math.sin(turn), middle - radius * math.cos(turn)


def scope(big):
    """What doesn't move: the panel, the bezel, the glass, its rings, cross and bearings."""
    picture = Image.new("RGB", (big, big), NAVY)
    draw = ImageDraw.Draw(picture)
    middle, edge = big / 2, big * 0.46

    draw.rectangle((0, 0, big - 1, big - 1), outline=INK, width=6 * SCALE)
    draw.ellipse(
        (middle - edge, middle - edge, middle + edge, middle + edge),
        fill=CREAM,
        outline=INK,
        width=5 * SCALE,
    )
    glass = edge * 0.88
    draw.ellipse(
        (middle - glass, middle - glass, middle + glass, middle + glass),
        fill=GLASS,
        outline=INK,
        width=4 * SCALE,
    )

    for ring in (0.33, 0.66):
        r = glass * ring
        circle = (middle - r, middle - r, middle + r, middle + r)
        draw.ellipse(circle, outline=DIM, width=SCALE * 2)
    for angle in (0, 90):
        across = (*at(angle, glass, middle), *at(angle + 180, glass, middle))
        draw.line(across, fill=DIM, width=SCALE * 2)
    for angle in range(0, 360, 10):
        long = angle % 30 == 0
        inner = glass * (0.9 if long else 0.95)
        tick = (*at(angle, inner, middle), *at(angle, glass, middle))
        draw.line(tick, fill=DIM, width=SCALE * 2)

    return picture, middle, glass


def since_passed(angle, seconds):
    """How long ago the sweep last passed ``angle`` (None: it hasn't yet)."""
    passes = (seconds - angle / 360 * TURN) / TURN
    return None if passes < 0 else (passes % 1) * TURN


def frame(back, middle, glass, seconds):
    picture = back.copy()
    glow = Image.new("RGBA", back.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(glow)
    sweep = seconds / TURN * 360

    # the trail: thin wedges, fainter the further behind the sweep
    for behind in range(TRAIL):
        alpha = round(150 * (1 - behind / TRAIL) ** 2)
        start = sweep - behind - 1 - 90                       # PIL's 0 is to the right
        box = (middle - glass, middle - glass, middle + glass, middle + glass)
        draw.pieslice(box, start, start + 1.5, fill=(*PHOSPHOR, alpha))
    beam = (middle, middle, *at(sweep, glass, middle))
    draw.line(beam, fill=(*PHOSPHOR, 255), width=SCALE * 3)

    # the blip: bright as the sweep crosses it, fading after
    ago = since_passed(TARGET, seconds)
    if ago is not None:
        strength = math.exp(-ago / BLIP_FADES)
        x, y = at(TARGET, glass * 0.55, middle)
        for radius, alpha in ((22, 70), (13, 150), (7, 255)):
            r = radius * SCALE
            draw.ellipse((x - r, y - r, x + r, y + r), fill=(*GOLD, round(alpha * strength)))

    glow = glow.filter(ImageFilter.GaussianBlur(SCALE))
    picture.paste(glow, mask=glow)
    return picture.resize((SIZE, SIZE), Image.Resampling.LANCZOS)


def main():
    back, middle, glass = scope(SIZE * SCALE)
    OUT.parent.mkdir(parents=True, exist_ok=True)

    encoder = subprocess.Popen(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{SIZE}x{SIZE}", "-r", str(FPS),
            "-i", "-",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart",
            str(OUT),
        ],
        stdin=subprocess.PIPE,
    )
    for number in range(round(SECONDS * FPS)):
        encoder.stdin.write(frame(back, middle, glass, number / FPS).tobytes())
    encoder.stdin.close()
    encoder.wait()
    print(OUT)


if __name__ == "__main__":
    main()
