"""The missile's screens: its progress slide (the ten hole score lanes, in their colors), and the
launch, when it flies over the score (assets/images/missile.png, from scripts/missile.py): in
multiball, over red flashes, paying double."""

from vukery.media.scenes import Image, Scene, Text, scene

from ..shared.progress import progress_slide
from ..shared.score import score
from ..shared.theme import INK, RED, WHITE

LABELS = [str(number) for number in range(1, 11)]

FLIGHT_SECONDS = 1.8     # as long as the missile_launch show's lights
MISSILE_HEIGHT = 0.3     # of the display
RED_FLASH = RED + "80"   # half see-through, over the score
FLASHES_EVERY = 0.15
OUTLINE = 5              # pixels of ink around X2, to read over the flashes


@scene
def missile_progress():
    return progress_slide("hole_score", "MISSILE LAUNCH", LABELS)


def flight():
    """In from the left, up and over, and down off the right."""
    missile = Image("missile", x=-0.2, y=0.05, height=MISSILE_HEIGHT)
    return missile.moves(x=1.2, seconds=FLIGHT_SECONDS, arch=0.7, will_turn=True)


@scene
def missile_away():
    return Scene(score(), flight())


@scene
def missile_away_doubled():
    """Multiball's red and white: the score flashes red under it, and X2 says it paid double."""
    red = Scene(background=RED_FLASH).placed().blinks(every=FLASHES_EVERY)
    doubled = Text("X2", y=0.3, size=0.3, color=WHITE, outline_color=INK, outline_width=OUTLINE)

    return Scene(score(), red, doubled.blinks(every=FLASHES_EVERY * 2), flight())
