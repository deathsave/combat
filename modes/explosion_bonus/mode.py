"""The explosion bonus: advance it in play, and it's paid as the ball ends, 10 times over with the
multiplier: the bonus esplosione (modes/bonus/).

MPF: the initialize mode's explosion_bonus counter and its
explosion_bonus_advance show, the explosion_bonus mode (which added the
bonus as the ball ended) and the explosion_multiplier mode.

- The bonus advance target and the lit cluster bombs rollovers advance it, up to 10 times: 1,000
  each.
- The explosion lights show it: the ones behind white, the newest blue.
- The gun kicker lights the multiplier (red) for the rest of the ball: the
  bonus is 10 times as much.
- It starts over every ball.
"""

from vukery import Ladder, Mode, on

from ..shared import theme  # the slide's colors (the lights' are in shared/explosions.py)
from ..shared.explosions import BLUE, LIGHTS, POINTS, WHITE
from ..shared.progress import Progress
from .scenes import explosion_progress

MOST = len(LIGHTS)  # advances: it stops there
MULTIPLIER = 10
RED = "red"


class ExplosionLights(Ladder):
    """A light an advance: the ones behind white, the newest blue."""

    def color_of(self, step, name, ladder):
        return BLUE if step == ladder.step else WHITE


class ExplosionBonus(Progress, Mode):
    priority = 120              # its lights go under the other features' shows
    slide_priority = 81         # but its slide over theirs
    start_on = "ball_started"   # MPF: the counter restarted with base

    scenes = (explosion_progress,)

    # what the bonus pays: bonus_multiplier is the bonus mode's (vukery's built-in)
    player_vars = {"explosion_bonus": 0}
    explosions = ExplosionLights(LIGHTS, name="explosion_bonus")    # player.explosion_bonus

    def mode_start(self):
        self.explosions.reset()
        self.player.bonus_multiplier = 1    # a tilted ball's bonus never got to put it back
        self.called_out = False

    @property
    def advances(self):
        return self.explosions.step

    @property
    def multiplied(self):
        return self.player.bonus_multiplier == MULTIPLIER

    @on.switch("s_stationary_advance_bonus")
    @on.event("cluster_a_advance_bonus_hit", "cluster_b_advance_bonus_hit")
    def advance(self):
        if self.explosions.is_complete:
            return

        self.explosions.advance()       # explosion_bonus_complete with the last
        self._show()
        self._call_out()

    @on.switch("s_kicker_gun")
    def light_multiplier(self):
        newly = not self.multiplied
        self.player.bonus_multiplier = MULTIPLIER
        self.light("l_bonus_multiplier", RED)

        if newly:
            self._show()
        self._call_out()

    def _show(self):
        """The progress slide: the lights as on the playfield, and the bonus so far."""
        steps = self.advances
        colors = [
            theme.BLUE if number == steps else theme.WHITE if number < steps else None
            for number in range(1, MOST + 1)
        ]
        match self.bonus, self.multiplied:
            case 0, True:
                caption = f"BONUS X{MULTIPLIER} LIT"
            case bonus, True:
                caption = f"BONUS {bonus:,}  (X{MULTIPLIER})"
            case bonus, False:
                caption = f"BONUS {bonus:,}"

        self.show_progress(explosion_progress, colors, caption)

    def _call_out(self):
        """As big as it gets (full, and the multiplier lit), once a ball."""
        if self.advances == MOST and self.multiplied and not self.called_out:
            self.called_out = True
            self.play_sound("bonus-max")

    @property
    def bonus(self):
        return self.advances * POINTS * self.player.bonus_multiplier
