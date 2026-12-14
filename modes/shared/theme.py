"""COMBAT's look on the backbox display: a 1976 Zaccaria's cabinet and apron, as faded print.

The apron's navy behind everything, with the cabinet's sunburst as a
halftone print (assets/images/sunburst.jpg, from scripts/sunburst.py); old
white, cream, mustard and the cabinet's orange-red for text, and wide,
squared letters like the titles on Zaccaria's apron cards (assets/fonts: Michroma, thickened).
"""

from vukery.media.scenes import Image

NAVY = "1c2350"        # the apron
INK = "16162a"         # the outlines on the playfield's art
WHITE = "f4ecd8"       # an old white
CREAM = "efdcb4"       # the cabinet's paint
GOLD = "e9b23c"        # the playfield's explosions, faded to mustard
ORANGE = "dd6a33"      # the sunburst's rays
RED = "c9402f"         # the cabinet's red
BLUE = "2c4a9e"        # the sea
PINK = "d9688f"        # the playfield's sunset (SPECIAL)
SKY = "93b4d6"         # the playfield's sky
GREEN = "6fae3c"       # the first missile lanes

LAMP_ORANGE = "ff8000"     # for the playfield's lights, which need more than the print

# plates (the badges, the progress slides): lit like the playfield's inserts, or dark
DARK, DIM = "232b5e", "59609a"   # an unlit plate, and its letters


def text_on(color):
    """The letters on a lit plate: old white on the blue and the red, ink on the rest."""
    return WHITE if color in (BLUE, RED) else INK


def backdrop():
    """The sunburst, filling the display: the first actor of a scene, so it's behind."""
    return Image("sunburst", width=1, height=1)
