"""The display during a game, as MPF's initialize mode set it up (widgets.yaml), in the
cabinet's colors (theme.py), with the features running along the top. Other
modes' scenes go over it, so it's shared."""

from dataclasses import dataclass

from vukery.media.scenes import Scene, Text, scene

from .theme import BLUE, CREAM, GOLD, ORANGE, PINK, RED, SKY, WHITE, backdrop


@dataclass(frozen=True)
class Badge:
    label: str
    colors: tuple[str, ...]      # lit: one color, or two to flash between
    lit: str | None = None       # what it says lit, if not its label
    width: float = 1.0           # its share of the row


BADGES = {
    "flash_score": Badge("FLASH SCORE", (WHITE, BLUE), lit="HIT THE POPS", width=1.2),
    "laser_bombs": Badge("LASER BOMBS", (RED,), width=1.25),
    "multiball": Badge("MULTIBALL", (PINK,)),
    "bonus_x10": Badge("BONUS X10", (GOLD,), width=1.1),
}
PLATES = ("steady", "flash")

# the badges' row, between the top corners' scores
BADGES_LEFT, BADGES_RIGHT, BADGES_Y = 0.21, 0.79, 0.9


# a corner for each player: x, y, and the side its text starts from
CORNERS = ((0.03, 0.9, "left"), (0.97, 0.9, "right"), (0.03, 0.1, "left"), (0.97, 0.1, "right"))
# MPF: p1_score to p4_score; empty until that player is in the game
PLAYING = [f"{{players[{number}].score:02,}}" for number in (1, 2, 3, 4)]


def corner_scores(scores=PLAYING):
    """Each player's score in their corner: this game's, or the last one's (start_screen)."""
    return tuple(
        Text(score, x=x, y=y, size=0.07, color=CREAM, anchor=side)
        for score, (x, y, side) in zip(scores, CORNERS, strict=True)
    )


def badges():
    """A badge for each feature, in its place: lit while it runs, and some flash (badges.py).

    Two plates each, the flash plate blinking over the steady one."""
    row = BADGES_RIGHT - BADGES_LEFT
    unit = row / sum(badge.width for badge in BADGES.values())
    placed = []
    left = BADGES_LEFT

    for feature, badge in BADGES.items():
        width = unit * badge.width
        steady, flash = (
            plate.placed(x=left + width / 2, y=BADGES_Y, width=width * 0.95, height=0.11)
            for plate in _plates(feature)
        )

        placed += [steady, flash.blinks(every=0.25)]
        left += width
    return tuple(placed)


def _plates(feature):
    """A badge's steady plate and its flash plate, each its label on its color."""
    plates = []
    for plate in PLATES:
        value = f"base.badge_{feature}_{plate}"
        label = Text(f"{{{value}_label}}", y=0.5, size=0.33, color=f"{{{value}_text}}")
        plates.append(Scene(label, background=f"{{{value}_color}}"))
    return plates


@scene
def score():
    current = Text("{player.score:02,}", y=0.62, size=0.28, color=GOLD)   # MPF: current_score
    player_up = Text(
        "Marinaio {player.number} Avanti",
        x=0.03,
        y=0.25,
        size=0.085,
        color=SKY,
        anchor="left",
    )
    ball_count = Text(
        "Boccia: {player.ball}",
        x=0.97,
        y=0.25,
        size=0.085,
        color=ORANGE,
        anchor="right",
    )

    return Scene(
        backdrop(),
        current.blinks(every=0.25, will_fade=True),   # MPF: pulsate_fast
        player_up,
        ball_count,
        *badges(),
        *corner_scores(),
    )
