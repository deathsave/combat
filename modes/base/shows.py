"""The missile's light, and "same player shoots again" as the ball save runs."""

from vukery.shows import show, step

RED_TO_YELLOW = ("ff0000", "ff1900", "ff3300", "ff4d00", "ff6600", "ff8000", "ff9900", "ffb300")
YELLOW = "ffcc00"


@show
def missile_glow():
    """Red to yellow and back, with a second at the bottom of it."""
    *falling, last = reversed(RED_TO_YELLOW[1:])

    for color in (*RED_TO_YELLOW, YELLOW, *falling):
        yield step(0.15, lights={"l_missile": color})
    yield step(1, lights={"l_missile": last})


@show
def shoot_again_lit():
    yield step(1, lights={"l_shoots_again": "orange"})
    yield step(0.5, lights={"l_shoots_again": "off"})


@show
def shoot_again_hurry():
    """Faster, four times."""
    for _ in range(4):
        yield step(0.25, lights={"l_shoots_again": "orange"})
        yield step(0.25, lights={"l_shoots_again": "off"})
