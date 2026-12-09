"""The explosion bonus: up to 10,000 at the end of each ball, 10 times that with the multiplier.

MPF: the initialize mode's explosion_bonus counter and its
explosion_bonus_advance show, the explosion_bonus mode (which added the
bonus as the ball ended) and the explosion_multiplier mode.

- The bonus advance target and the lit cluster bombs rollovers advance it,
  from 1 up to 11 (MPF's counter starts at 1: 2 is 1,000).
- The explosion lights show it: the ones behind white, the newest blue.
- The gun kicker lights the multiplier (red) for the rest of the ball: the
  bonus is 10 times as much.
- As the ball ends, it adds (count - 1) x 1,000, unless the ball was tilted.
"""

from vukery import Mode, on

from ..base import theme  # the slide's colors (the lights' are below)
from ..base.progress import Progress
from .scenes import explosion_progress

MOST = 11          # MPF: count_complete_value; it stops there
LIGHTS = [f"l_explosion_{number}" for number in range(1, 11)]
WHITE, BLUE, RED = "ffffff", "0029de", "ff0000"


class ExplosionBonus(Progress, Mode):
    priority = 200
    start_on = "ball_started"   # MPF: the counter restarted with base

    scenes = (explosion_progress,)

    def mode_start(self, **_):
        self.count = 1
        self.multiplier = False
        self.called_out = False
        self._light()

    def mode_stop(self, **_):
        for light in (*LIGHTS, "l_bonus_multiplier"):
            self.machine.lights[light].off()

    @on.switch("s_stationary_advance_bonus")
    @on.event("cluster_a_advance_bonus_hit")
    @on.event("cluster_b_advance_bonus_hit")
    def advance(self, **_):
        if self.count >= MOST:
            return

        self.count += 1
        self._light()
        self._show()

        if self.count == MOST:
            self.post("explosion_bonus_complete")
            self._call_out()

    def _light(self):
        """MPF's explosion_bonus_advance show, step by count: the lights behind white, the newest
        blue."""
        for number, light in enumerate(LIGHTS, start=1):
            match self.count - 1 - number:
                case 0:
                    self.machine.lights[light].color(BLUE)
                case behind if behind > 0:
                    self.machine.lights[light].color(WHITE)
                case _:
                    self.machine.lights[light].off()

    @on.switch("s_kicker_gun")
    def light_multiplier(self):
        newly = not self.multiplier
        self.multiplier = True
        self.machine.lights["l_bonus_multiplier"].color(RED)

        if newly:
            self._show()
        self._call_out()

    def _show(self):
        """The progress slide: the lights as on the playfield, and the bonus so far."""
        steps = self.count - 1
        colors = [
            theme.BLUE if number == steps else theme.WHITE if number < steps else None
            for number in range(1, 11)
        ]
        match self.bonus, self.multiplier:
            case 0, True:
                caption = "BONUS X10 LIT"
            case bonus, True:
                caption = f"BONUS {bonus:,}  (X10)"
            case bonus, False:
                caption = f"BONUS {bonus:,}"

        self.show_progress(explosion_progress, colors, caption)

    def _call_out(self):
        """As big as it gets (full, and the multiplier lit), once a ball."""
        if self.count == MOST and self.multiplier and not self.called_out:
            self.called_out = True
            self.play_sound("bonus-max")

    @property
    def bonus(self):
        multiplier = 10 if self.multiplier else 1

        return (self.count - 1) * 1000 * multiplier

    @on.event("ball_will_end")
    def award(self, **_):
        if not self.machine.game.tilted:
            self.player.score += self.bonus   # as MPF's: straight to the score
