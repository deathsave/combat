"""Between games, as MPF's attract mode showed it: the title scrolling by, and who saved the game.

MPF placed these widgets in pixels on the 1920x720 display; here they're
fractions of it (x=-1.0 is one display's width left of center).
"""

from vukery.media.scenes import Scene, Text, scene

RED, YELLOW, BLUE = "ff6242", "f9ed32", "99ccff"   # MPF: named_colors


@scene
def title():
    return Scene(
        # MPF: the title widget with scroll_right, from x -1920 to 2768 every 4 seconds
        Text("Zaccaria “Combat”", x=-1.0, y=0.835, size=0.25, color=RED).moves(x=1.44, seconds=4, repeat=True),
        Text("Saved by:", y=0.477, size=0.167, color=YELLOW),
        # MPF: the company widget, two lines that pulsate_slow together, so one scene that blinks
        Scene(
            Text("Pinball Plaid and the", y=0.75, size=0.5, color=BLUE),
            Text("Death Save Pinball Cult", y=0.25, size=0.5, color=BLUE),
        ).placed(y=0.16, height=0.28).blinks(every=0.5, fade=True),
    )
