"""Replay, vukery's built-in mode with COMBAT's starting score and screen.

Pass the replay score for an extra ball, once per game. It starts at the 290,000 on Zaccaria's
replay card, then sets itself: every 50 players, up a tenth if more than 10% of them earned one,
down a tenth if fewer did (REPLAY AUTO PERCENTAGE in the maintenance mode; Off keeps it at 290,000).

The knock, the light and the callout are base's (modes/base/shoot_again.py). MPF: the initialize
mode's score levels, an extra ball at 250,000.
"""

from vukery.modes import Replay

from .scenes import replay


class CombatReplay(Replay):
    starting_score = 290_000
    award_seconds = 3
    look = Replay.Look(scene=replay)
