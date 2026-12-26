"""What goes over the score while the ball's in play. The score itself is `shared/score.py`."""

from vukery.media.scenes import Scene, Text, scene

from ..shared.progress import progress_slide
from ..shared.score import score
from ..shared.theme import CREAM

BOMBS = ["B", "O", "M", "B", "S"]       # a drop target each


@scene
def shoot_again():
    """The score, with MPF's shoot_again widget over it until the saved ball is back in play."""
    back_in_battle = Text("Torna in battaglia sailor!", y=0.4, size=0.085, color=CREAM)

    return Scene(
        score(),
        back_in_battle.blinks(every=0.5, will_fade=True),   # MPF: pulsate_slow
    )


@scene
def bombs_progress():
    """B.O.M.B.S.: a letter for each drop target down (progress.py)."""
    return progress_slide("base", "B.O.M.B.S.", BOMBS)
