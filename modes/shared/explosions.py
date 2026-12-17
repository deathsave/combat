"""The ten explosion lights, as the explosion bonus lights them: one per advance, the ones behind
white and the newest blue. The bonus esplosione pays POINTS for each, as the ball ends."""

POINTS = 1000      # an advance
LIGHTS = [f"l_explosion_{number}" for number in range(1, 11)]
WHITE, BLUE = "white", "0029de"


def light_explosions(mode, advances, rest=None):
    """Light the first ``advances`` lights for ``mode``; the rest are ``rest`` (None: given back,
    to show what's under them)."""
    mode.light(LIGHTS[advances:], rest)

    if advances > 0:
        *behind, newest = LIGHTS[:advances]
        mode.light(behind, WHITE)
        mode.light(newest, BLUE)
