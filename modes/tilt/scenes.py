"""Tilt's screens, from MPF's tilt slides (modes/tilt/config/tilt.yaml)."""

from vukery.media.scenes import Scene, Text, scene

from ..shared.theme import CREAM, RED, backdrop  # the cabinet's colors


@scene
def pericolo():
    return Scene(backdrop(), Text("Pericolo!", size=0.25, color=RED))


@scene
def attenzione():
    warning = Scene(
        Text("Attenzione,", y=0.7, size=0.4, color=RED),
        Text("pericolo!", y=0.3, size=0.4, color=RED),
    ).placed(height=0.5)

    return Scene(backdrop(), warning.blinks(every=0.25, will_fade=True))   # MPF: pulsate_fast


@scene
def tilt():
    tilted = Text("TILT", size=0.33, color=CREAM)

    return Scene(backdrop(), tilted.blinks(every=0.5, will_fade=True))     # MPF: pulsate_slow
