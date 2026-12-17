"""A high score passed: the playfield lights up as the ship rams through."""

from vukery.shows import show, step

from ..shared.shows import EVERYTHING

FLASH = 0.07


@show
def rammed(color, times):
    """Everything flashes ``color``, ``times`` times."""
    for _ in range(times):
        yield step(FLASH, lights=dict.fromkeys(EVERYTHING, color))
        yield step(FLASH, lights=dict.fromkeys(EVERYTHING, "off"))
