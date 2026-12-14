"""What a pop bumper's ring does when it's hit."""

from vukery.shows import show, step

WHITE = "ffffff"
CHASE = ("0029DE", "00145F", "000628")   # flash score's chase: the head, then its fading tail

FLASH_FOR = 0.12
EVERY = 0.04                             # a lap of the 24 lights is about a second, as that one's


@show
def bumper_hit(lights):
    yield step(FLASH_FOR, lights=dict.fromkeys(lights, WHITE))

    for head in range(len(lights) + len(CHASE) - 1):          # until the tail's gone too
        ring = dict.fromkeys(lights, "off")
        for behind, color in enumerate(CHASE):
            if 0 <= head - behind < len(lights):
                ring[lights[head - behind]] = color
        yield step(EVERY, lights=ring)
