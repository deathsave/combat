"""Tilt's screens, from MPF's tilt slides (modes/tilt/config/tilt.yaml)."""

from vukery.media.scenes import Scene, Text, scene

RED, BLUE = "ff6242", "99ccff"   # MPF: named_colors


@scene
def pericolo():
    return Scene(Text("Pericolo!", size=0.25, color=RED))


@scene
def attenzione():
    warning = Scene(
        Text("Attenzione,", y=0.7, size=0.4, color=RED),
        Text("pericolo!", y=0.3, size=0.4, color=RED),
    ).placed(height=0.5)

    return Scene(warning.blinks(every=0.25, fade=True))   # MPF: pulsate_fast


@scene
def tilt():
    tilted = Text("TILT", size=0.33, color=BLUE)

    return Scene(tilted.blinks(every=0.5, fade=True))     # MPF: pulsate_slow
