"""The bonus's big moments on the playfield."""

from vukery.shows import show, step

FLASH = 0.08


@show
def multiplied():
    """The multiplier light strobes."""
    for _ in range(4):
        yield step(FLASH, lights={"l_bonus_multiplier": "white"})
        yield step(FLASH, lights={"l_bonus_multiplier": "red"})


@show
def paid():
    """The explosion lights burst out white, once."""
    yield step(FLASH * 2, lights={"explosions": "white"})
    yield step(FLASH * 2, lights={"explosions": "off"})
    yield step(FLASH * 2, lights={"explosions": "white"})
    yield step(FLASH * 2, lights={"explosions": "off"})
