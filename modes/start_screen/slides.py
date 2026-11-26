"""Between games: the title and "PRESS START" on the backbox display."""

from vukery.media.slides import Slide, Text

SLIDES = {
    "title": Slide(
        Text("COMBAT!", y=0.62, size=0.38, color="ffcc00"),
        Text("PRESS START", y=0.2, size=0.12),
    ),
}
