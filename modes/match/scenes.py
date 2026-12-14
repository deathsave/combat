"""The match, on the display: the number, then each player's last two digits."""

from vukery.media.scenes import Scene, Text, scene

from ..shared.theme import CREAM, GOLD, SKY, backdrop  # the cabinet's colors


@scene
def match():
    return Scene(
        backdrop(),
        Text("Numero fortunato", y=0.85, size=0.14, color=SKY),
        Text("{match.number}", y=0.5, size=0.42, color=GOLD),
        Text("{match.numbers}", y=0.13, size=0.14, color=CREAM),
    )
