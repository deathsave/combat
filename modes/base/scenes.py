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
        # MPF: p1_score to p4_score, one per corner; empty until that player is in the game
        Text("{players[1].score:02,}", x=0.05, y=0.9, size=0.1, color=YELLOW, anchor="left"),
        Text("{players[2].score:02,}", x=0.95, y=0.9, size=0.1, color=YELLOW, anchor="right"),
        Text("{players[3].score:02,}", x=0.05, y=0.1, size=0.1, color=YELLOW, anchor="left"),
        Text("{players[4].score:02,}", x=0.95, y=0.1, size=0.1, color=YELLOW, anchor="right"),
    )


@scene
def shoot_again():
    """The score, with MPF's shoot_again widget over it until the saved ball is back in play."""
    return Scene(
        score(),
        Text("Torna in battaglia sailor!", y=0.42, size=0.1, color=RED).blinks(every=0.5, fade=True),  # pulsate_slow
    )
