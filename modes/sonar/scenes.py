"""The radar, for a moment: the scope sweeping round to a blip (assets/videos/radar.mp4, from
scripts/radar.py), and what the missile pays with one more."""

from vukery.media.scenes import Scene, Text, Video, scene

from ..shared.theme import CREAM, GOLD, backdrop

RADAR_X = 0.18       # its middle: it's a third of the display wide
WORDS_X = 0.38       # where the words start, clear of it
LEFT = "left"


@scene
def radar():
    return Scene(
        backdrop(),
        Video("radar", x=RADAR_X, height=0.86),
        Text("TARGET IN RANGE", x=WORDS_X, y=0.6, size=0.11, color=GOLD, anchor=LEFT),
        Text("ONE MORE FOR {sonar.points}", x=WORDS_X, y=0.38, size=0.08, color=CREAM, anchor=LEFT),
    )
