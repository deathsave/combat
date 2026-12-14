"""Laser-guided bombs' screen: a stick of five bombs (B.O.M.B.S.) falls across the score as it
starts (assets/images/bomb.png, from scripts/bomb.py)."""

from vukery.media.scenes import Image, Scene, scene

from ..shared.score import score

FALL_SECONDS = 1.2       # top to bottom, for each bomb
BOMB_HEIGHT = 0.4        # of the display
DROPPED = 1.6            # how far each one falls: in from above, out below
STICK = (                # x, and how far above the top it starts: one after another, left to right
    (0.14, 0.0),
    (0.32, 0.22),
    (0.5, 0.44),
    (0.68, 0.66),
    (0.86, 0.88),
)
SECONDS = FALL_SECONDS * (DROPPED + STICK[-1][1]) / DROPPED   # until the last one is gone


@scene
def bombs_away():
    bombs = []
    for x, above in STICK:
        start = 1 + BOMB_HEIGHT / 2 + above   # just out of sight above, and then some
        distance = DROPPED + above               # to just out of sight below, all at one speed
        bomb = Image("bomb", x=x, y=start, height=BOMB_HEIGHT)

        bombs.append(bomb.moves(y=start - distance, seconds=FALL_SECONDS * distance / DROPPED))

    return Scene(score(), *bombs)
