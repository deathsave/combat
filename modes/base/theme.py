"""COMBAT's look on the backbox display: the cabinet's and the apron's colors.

The apron's navy behind everything, with the cabinet's sunburst
(assets/images/sunburst.png, from scripts/sunburst.py); cream, gold and the
cabinet's orange-red for text, as on the side art and the playfield.
"""

from vukery.media.scenes import Image

NAVY = "141c6e"        # the apron
CREAM = "f6e3c4"       # the cabinet's paint
GOLD = "ffc928"        # the playfield's explosions
ORANGE = "ff6a2b"      # the sunburst's rays
RED = "e8332a"         # the cabinet's red
PINK = "ff5fa2"        # the playfield's sunset (SPECIAL)
SKY = "8fc4ff"         # the playfield's sky


def backdrop():
    """The sunburst, filling the display: the first actor of a scene, so it's behind."""
    return Image("sunburst", width=1, height=1)
