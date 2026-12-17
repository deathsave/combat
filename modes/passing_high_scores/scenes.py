"""A high score passed: its card (assets/images/card_*.png), with the battleship coming on behind it
(assets/videos/ramming_approach.mp4) and then ramming through it (ramming.mp4: all from
scripts/ramming.py), and the entry struck out."""

from vukery.media.scenes import Image, Scene, Text, Video, scene

from ..shared.theme import CREAM, GOLD, INK, RED, SKY, backdrop

PIECES = ("left", "middle", "right")
CARD_Y, CARD_WIDTH, CARD_HEIGHT = 0.47, 0.7, 0.55
FLIES = 0.5          # seconds for the pieces to be gone


def piece(number):
    """A third of the card, with its initial: in its own place on a card-sized scene, so the three
    fit together."""
    side = PIECES[number]
    letter = Text(
        f"{{passing_high_scores.letter{number + 1}}}",
        x=(number + 0.5) / len(PIECES),
        size=0.6,
        color=INK,
    )
    return Scene(Image(f"card_{side}", width=1, height=1), letter).placed(
        y=CARD_Y,
        width=CARD_WIDTH,
        height=CARD_HEIGHT,
    )


@scene
def high_score_card():
    """The entry they're about to pass, on its card, and the ship's mast rising behind it."""
    return Scene(
        Video("ramming_approach", width=1, height=1),
        Text("{passing_high_scores.label}", y=0.89, size=0.09, color=SKY),
        *(piece(number) for number in range(len(PIECES))),
        Text("{passing_high_scores.value}", y=0.08, size=0.09, color=CREAM),
    )


@scene
def high_score_torn():
    """The ship rams through: the middle's punched down, the sides thrown apart."""
    left, middle, right = (piece(number) for number in range(len(PIECES)))

    return Scene(
        Video("ramming", width=1, height=1),
        left.moves(x=-0.4, y=0.75, seconds=FLIES, arch=0.15),
        middle.moves(y=-0.6, seconds=FLIES),
        right.moves(x=1.4, y=0.75, seconds=FLIES, arch=0.15),
    )


@scene
def high_score_passed():
    """The entry, struck out, and who passed it."""
    struck = Scene(background=RED).placed(y=0.55, width=0.62, height=0.03)

    return Scene(
        backdrop(),
        Text("{passing_high_scores.label}", y=0.85, size=0.09, color=SKY),
        Text("{passing_high_scores.entry}", y=0.55, size=0.15, color=CREAM),
        struck,
        Text("SUPERATO DA {passing_high_scores.player}", y=0.2, size=0.1, color=GOLD),
    )
