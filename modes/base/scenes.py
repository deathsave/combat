"""The display during a game, as MPF's initialize mode set it up (widgets.yaml)."""

from vukery.media.scenes import Scene, Text, scene

RED, YELLOW, BLUE = "ff6242", "f9ed32", "99ccff"   # MPF: named_colors


@scene
def score():
    return Scene(
        # MPF: current_score, at least two digits, with pulsate_fast
        Text("{player.score:02,}", y=0.65, size=0.25, color=YELLOW).blinks(every=0.25, fade=True),
        Text("Marinaio {player.number} Avanti", x=0.05, y=0.28, size=0.1, color=BLUE, anchor="left"),  # player_up
        Text("Boccia: {player.ball}", x=0.95, y=0.28, size=0.1, color=RED, anchor="right"),            # ball_count
    )
