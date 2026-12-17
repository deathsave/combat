"""The sonar's sweep on the playfield: up the missile lane, insert by insert, to the saucer."""

from vukery.shows import show, step

LANES = [f"l_hole_score_lane_{number}" for number in range(1, 10)]   # the nine lit, bottom up
SAUCER = "l_missile"
HEAD = 0.24         # seconds an insert stays lit as the sweep passes: a short tail
RINGS = 0.9         # seconds the saucer takes to fade, as the ping rings

# lime green, as a sonar screen's: it shows on every insert's color (white didn't on the yellow
# ones), the first three's olive too
SONAR, DEEP = "32cd32", "001a00"


@show
def passing(light):
    """One insert, lime green for a moment, then back to what it was."""
    yield step(HEAD, lights={light: SONAR})


@show
def ping_at_the_saucer():
    """The saucer flares lime green, fading into the deep as the ping rings; then it glows."""
    yield step(0.05, lights={SAUCER: SONAR})
    yield step(RINGS, lights={SAUCER: DEEP}, fade=RINGS)
