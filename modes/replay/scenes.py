"""A replay, on the display."""

from vukery.media.scenes import Scene, Text, scene

from ..shared.theme import CREAM, GOLD, backdrop  # the cabinet's colors


@scene
def replay():
    words = Text("Replay!", y=0.6, size=0.4, color=GOLD)
    sailor = Text("Marinaio {replay.player}", y=0.22, size=0.14, color=CREAM)

    return Scene(backdrop(), words.blinks(every=0.25, will_fade=True), sailor)
