"""The missile's light."""

from vukery.shows import show, step

RED_TO_YELLOW = ("red", "ff1900", "ff3300", "ff4d00", "ff6600", "ff8000", "ff9900", "ffb300")
YELLOW = "ffcc00"


@show
def missile_glow():
    """Red to yellow and back, with a second at the bottom of it."""
    *falling, last = reversed(RED_TO_YELLOW[1:])

    for color in (*RED_TO_YELLOW, YELLOW, *falling):
        yield step(0.15, lights={"l_missile": color})
    yield step(1, lights={"l_missile": last})
