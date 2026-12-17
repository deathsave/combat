"""The pop bumper rings: 24 lights each, numbered round; and everything on the playfield at once,
for the biggest moments."""

from vukery.shows import show, step

BUMPERS = (1, 2, 3)
RING = range(1, 25)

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

# flash score's blue: a chase's head, and its fading tail
CHASE = ("0029de", "00145f", "000628")
CHASE_EVERY = 0.04            # a lap of a ring is about a second
BLINK_ROWS = 4                # on for this many steps, then off


def ring_light(bumper, number):
    return f"l_bumper{bumper}_{number}"


@show
def bumper_chase():
    """They take turns: one chases round while the other two blink."""
    for chasing in BUMPERS:
        others = [f"bumper{bumper}_ring" for bumper in BUMPERS if bumper != chasing]

        for row, head in enumerate(RING):
            lights = dict.fromkeys((ring_light(chasing, number) for number in RING), "off")
            for behind, color in enumerate(CHASE):
                if head - behind in RING:
                    lights[ring_light(chasing, head - behind)] = color

            blink = CHASE[0] if row // BLINK_ROWS % 2 == 0 else "off"
            yield step(CHASE_EVERY, lights=lights | dict.fromkeys(others, blink))
