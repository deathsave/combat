"""The score display during a game."""

from vukery.media.slides import Slide, Text

SLIDES = {
    "score": Slide(
        Text("{player.score:,}", y=0.6, size=0.42),
        Text("PLAYER {player.number}   BALL {player.ball}", y=0.15, size=0.12, color="aaaaaa"),
    ),
}
