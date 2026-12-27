"""Match, vukery's built-in mode with COMBAT's screen: a number's drawn as the game ends, and a
score that ends in it wins.

Zaccaria's instruction card: "matching last number gives 1 replay". COMBAT is on free play, so it's
a knock and a screen (modes/match_won/). Each player has a 10% chance (MATCH PERCENTAGE in the
maintenance mode). MPF: COMBAT had no match.

It comes after the high scores, and before game over.
"""

from vukery.modes import Match
from vukery.shows import sound

from .scenes import match


class CombatMatch(Match):
    seconds = 5
    look = Match.Look(scene=match, show=sound("gun_explosion_sfx"))
