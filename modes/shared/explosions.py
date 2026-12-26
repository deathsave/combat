"""The ten explosion lights: one per advance, the ones behind white and the newest blue (the
explosion bonus's ladder, and the bonus esplosione as it counts them out, paying POINTS each)."""

POINTS = 1000      # an advance
LIGHTS = [f"l_explosion_{number}" for number in range(1, 11)]
WHITE, BLUE = "white", "0029de"


def light_explosions(mode, advances, rest=None):
    """Light the first ``advances`` lights for ``mode``; the rest are ``rest`` (None: given back,
    to show what's under them)."""
    mode.light(LIGHTS, WHITE, first=advances, rest=rest)

    if advances > 0:
        mode.light(LIGHTS[advances - 1], BLUE)     # the newest
