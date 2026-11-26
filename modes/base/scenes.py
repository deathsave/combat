"""The score display during a game."""

from vukery.media.scenes import Scene, Text, scene


@scene
def score():
    return Scene(
        Text("{player.score:,}", y=0.6, size=0.42),
        Text("PLAYER {player.number}   BALL {player.ball}", y=0.15, size=0.12, color="aaaaaa"),
    )
