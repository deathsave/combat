"""The missile's screens: its progress slide (the ten hole score lanes, in their colors), and the
launch, when it flies over the score (assets/images/missile.png, from scripts/missile.py)."""

from vukery.media.scenes import Image, Scene, scene

from ..shared.progress import progress_slide
from ..shared.score import score

LABELS = [str(number) for number in range(1, 11)]

FLIGHT_SECONDS = 1.8     # as long as the missile_launch show's lights
MISSILE_HEIGHT = 0.3     # of the display


@scene
def missile_progress():
    return progress_slide("hole_score", "MISSILE LAUNCH", LABELS)


@scene
def missile_away():
    """In from the left, up and over, and down off the right."""
    missile = Image("missile", x=-0.2, y=0.05, height=MISSILE_HEIGHT)

    return Scene(
        score(),
        missile.moves(x=1.2, seconds=FLIGHT_SECONDS, arch=0.7, will_turn=True),
    )
