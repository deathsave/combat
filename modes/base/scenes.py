"""The display during a game, as MPF's initialize mode set it up (widgets.yaml), in the
cabinet's colors (theme.py), with the features running along the top (badges.py)."""

from vukery.media.scenes import Scene, Text, scene

from .badges import BADGES
from .theme import CREAM, GOLD, ORANGE, SKY, backdrop

# the badges' row, between the top corners' scores
BADGES_LEFT, BADGES_RIGHT, BADGES_Y = 0.22, 0.78, 0.9


def corner_scores():
    """MPF: p1_score to p4_score, one per corner; empty until that player is in the game."""
    return (
        Text("{players[1].score:02,}", x=0.03, y=0.9, size=0.08, color=CREAM, anchor="left"),
        Text("{players[2].score:02,}", x=0.97, y=0.9, size=0.08, color=CREAM, anchor="right"),
        Text("{players[3].score:02,}", x=0.03, y=0.1, size=0.08, color=CREAM, anchor="left"),
        Text("{players[4].score:02,}", x=0.97, y=0.1, size=0.08, color=CREAM, anchor="right"),
    )


def badges():
    """A badge for each feature, in its place: lit while it runs (badges.py)."""
    step = (BADGES_RIGHT - BADGES_LEFT) / len(BADGES)

    def badge(i, feature):
        value = f"base.badge_{feature}"
        label = Text(f"{{{value}}}", size=0.36, color=f"{{{value}_text}}")
        plate = Scene(label, background=f"{{{value}_color}}")

        return plate.placed(
            x=BADGES_LEFT + step * (i + 0.5),
            y=BADGES_Y,
            width=step * 0.95,
            height=0.11,
        )

    return tuple(badge(i, feature) for i, feature in enumerate(BADGES))


@scene
def score():
    current = Text("{player.score:02,}", y=0.62, size=0.28, color=GOLD)   # MPF: current_score
    player_up = Text(
        "Marinaio {player.number} Avanti",
        x=0.03,
        y=0.25,
        size=0.1,
        color=SKY,
        anchor="left",
    )
    ball_count = Text(
        "Boccia: {player.ball}",
        x=0.97,
        y=0.25,
        size=0.1,
        color=ORANGE,
        anchor="right",
    )

    return Scene(
        backdrop(),
        current.blinks(every=0.25, fade=True),   # MPF: pulsate_fast
        player_up,
        ball_count,
        *badges(),
        *corner_scores(),
    )


@scene
def shoot_again():
    """The score, with MPF's shoot_again widget over it until the saved ball is back in play."""
    back_in_battle = Text("Torna in battaglia sailor!", y=0.4, size=0.1, color=CREAM)

    return Scene(
        score(),
        back_in_battle.blinks(every=0.5, fade=True),   # MPF: pulsate_slow
    )
