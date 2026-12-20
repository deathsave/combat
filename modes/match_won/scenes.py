"""Who matched, on the display."""

from vukery.media.scenes import Scene, Text, scene

from ..shared.theme import CREAM, GOLD, backdrop  # the cabinet's colors


@scene
def match_won():
    won = Text("{match.number}: Hai vinto!", y=0.6, size=0.25, color=GOLD)
    sailors = Text("Marinaio {match_won.players}", y=0.22, size=0.14, color=CREAM)

    return Scene(backdrop(), won.blinks(every=0.25, will_fade=True), sailors)
