"""Flash score starts."""

from vukery.shows import show, step

LIGHTS = ("bumper1_ring", "bumper2_ring", "bumper3_ring", "l_spinner")


@show
def flash_start():
    """A white strobe."""
    yield step(0.07, lights=dict.fromkeys(LIGHTS, "ffffff"))
    yield step(0.07, lights=dict.fromkeys(LIGHTS, "off"))
