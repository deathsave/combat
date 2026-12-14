"""Multiball's lights: everything as it starts, then the bumper rings until it ends."""

from vukery.shows import show, step

from ..shared.shows import BUMPERS, RING, ring_light

RED, WHITE = "ff0000", "ffffff"
EVERYTHING = (
    "bumper1_ring",
    "bumper2_ring",
    "bumper3_ring",
    "hole_score_lanes",
    "explosions",
    "rollover_tops",
    "l_missile",
    "l_special",
)

BEAM = ("ff0000", "ff0000", "800000", "800000", "200000", "200000")     # bright at the front
APART = len(RING) // len(BUMPERS)


@show
def multiball_start():
    """Red and white."""
    yield step(0.1, lights=dict.fromkeys(EVERYTHING, RED))
    yield step(0.1, lights=dict.fromkeys(EVERYTHING, WHITE))


@show
def alarm():
    """Each ring turns like a red alarm beacon, a third of a turn apart."""
    for turn in range(len(RING)):
        lights = {}
        for bumper in BUMPERS:
            front = turn + APART * (bumper - 1)
            for behind in range(len(RING)):
                number = (front - behind) % len(RING) + 1
                color = BEAM[behind] if behind < len(BEAM) else "off"
                lights[ring_light(bumper, number)] = color
        yield step(0.04, lights=lights)
