"""The bonus on the display: what's being paid, the points climbing, and how they add up."""

from vukery.media.scenes import Scene, Text, scene

from ..shared.theme import CREAM, GOLD, SKY, backdrop


@scene
def bonus_tally():
    return Scene(
        backdrop(),
        Text("{bonus_tally.title}", y=0.8, size=0.15, color=GOLD),
        Text("{bonus_tally.points}", y=0.47, size=0.3, color=CREAM),
        Text("{bonus_tally.sum}", y=0.15, size=0.1, color=SKY),
    )
