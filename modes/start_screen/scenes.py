"""Between games: the title and "PRESS START" on the backbox display."""

from vukery.media.scenes import Scene, Text, scene


@scene
def title():
    return Scene(
        Text("COMBAT!", y=0.62, size=0.38, color="ffcc00"),
        Text("PRESS START", y=0.2, size=0.12),
    )
