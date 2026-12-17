"""The end-of-ball bonus, vukery's built-in mode: the bonus esplosione, the one bonus on Zaccaria's
instruction card ("ADVANCE THE BONUS", "INCREASES THE BONUS SCORE X10").

As each ball ends, unless it was tilted or nothing was earned: 1,000 for each explosion bonus
advance (modes/explosion_bonus/), then 10 times that if the gun lit the multiplier. Both flipper
buttons hurry it along. MPF: the explosion_bonus mode added it straight to the score.

What it looks like and sounds like is modes/bonus_tally/'s: a built-in mode doesn't draw more than
one scene.
"""

from vukery.modes import Bonus, Entry

from ..shared.explosions import POINTS


class CombatBonus(Bonus):
    entries = (
        Entry(
            "bonus_esplosione",
            POINTS,
            player_variable="explosion_bonus",
            label="BONUS ESPLOSIONE",
        ),
    )
    display_seconds = 1.2
    skip_if_zero = True                   # no advances: straight on to the next ball
    look = Bonus.Look(scene=None)
