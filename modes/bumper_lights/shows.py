"""What a pop bumper's ring does when it's hit."""

from vukery.shows import show, step

from ..shared.shows import CHASE, CHASE_EVERY

WHITE = "ffffff"
FLASH_FOR = 0.12


@show
def bumper_hit(lights):
    yield step(FLASH_FOR, lights=dict.fromkeys(lights, WHITE))

    for head in range(len(lights) + len(CHASE) - 1):          # until the tail's gone too
        ring = dict.fromkeys(lights, "off")
        for behind, color in enumerate(CHASE):
            if 0 <= head - behind < len(lights):
                ring[lights[head - behind]] = color
        yield step(CHASE_EVERY, lights=ring)
