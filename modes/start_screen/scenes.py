"""Between games: the title scrolling by, the scores to beat, and who saved the game, with the last
game's scores still in their corners.

MPF's attract mode had the title, and who saved it.
"""

from vukery.media.scenes import Scene, Text, scene

from ..shared.score import corner_scores
from ..shared.theme import CREAM, GOLD, RED, SKY, backdrop  # the cabinet's colors


def to_beat(label, value, x):
    """A score to beat, under what it is."""
    return (
        Text(label, x=x, y=0.52, size=0.075, color=SKY),
        Text(value, x=x, y=0.375, size=0.155, color=GOLD),
    )


@scene
def title():
    # MPF: the title widget with scroll_right, every 4 seconds. Between the corners' scores and
    # the ones to beat
    name = Text("Zaccaria « Combat »", x=-1.0, y=0.735, size=0.21, color=RED)

    # MPF: the company widget, which pulsates slowly. Between the bottom corners' scores
    company = Scene(
        Text("Saved by Pinball Plaid", y=0.75, size=0.45, color=CREAM),
        Text("& Death Save Pinball Cult", y=0.25, size=0.45, color=CREAM),
    ).placed(y=0.12, height=0.16)

    last_game = [f"{{scoreboard.score{number}}}" for number in (1, 2, 3, 4)]

    return Scene(
        backdrop(),
        name.moves(x=1.44, seconds=4, will_repeat=True),
        *to_beat("REPLAY AT", "{replay.score:,}", x=0.27),
        *to_beat("TODAY'S BEST", "{scoreboard.best}", x=0.73),
        company.blinks(every=0.5, will_fade=True),
        *corner_scores(last_game),
    )
