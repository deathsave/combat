"""The bonus ball: fill the missile lane, then a lit outlane is 10,000 and an extra ball.

The playfield: "BONUS BALL 10,000 points when lit". Zaccaria's instruction card: when the left hand
canal's lights are fully advanced, "the bottom left and right red rollovers light alternately and
give a bonus ball when hit".

- Ten missile advances (hole_score's hole_score_full) light one outlane. It stays lit for the rest
  of the ball, the missile collected or not.
- Each slingshot hit moves the light to the other one. (The card doesn't say what did.)
- Hitting the lit one is the bonus ball, once per game. The other scores base's 1,000.

MPF: laser bombs lit both, for the extra ball and base's 1,000.
"""

from vukery import Mode, Score, on

LIGHTS = {"s_rollover_bonus_ball_1": "l_bonus_ball_1", "s_rollover_bonus_ball_2": "l_bonus_ball_2"}
LEFT, RIGHT = LIGHTS
LIT = "ff0000"


def lit_points(outlane):
    """10,000 while the outlane is lit; the modes below score it otherwise."""
    def lit(mode):
        return mode.lit == outlane

    def points(mode):
        return 10000 if lit(mode) else 0

    return Score(points, block=lit)


class BonusBall(Mode):
    priority = 160                  # above multiball (150): lit is 10,000 there too
    start_on = "ball_started"

    scoring = {outlane: lit_points(outlane) for outlane in LIGHTS}

    def mode_start(self, **_):
        self.lit = None             # the switch of the outlane that's lit

    def mode_stop(self, **_):
        self._light(None)

    def _light(self, lit):
        self.lit = lit

        for outlane, name in LIGHTS.items():
            light = self.machine.lights[name]
            if outlane == lit:
                light.color(LIT)
            else:
                light.off()

    @on.event("hole_score_full")
    def light_one(self, **_):
        if self.lit is None and not self.player.get("had_bonus_ball", False):
            self._light(LEFT)

    @on.switch("s_slingshot_1")
    @on.switch("s_slingshot_2")
    def swap(self):
        if self.lit is not None:
            self._light(RIGHT if self.lit == LEFT else LEFT)

    @on.switch("s_rollover_bonus_ball_1")
    def left_outlane(self):
        self._hit(LEFT)

    @on.switch("s_rollover_bonus_ball_2")
    def right_outlane(self):
        self._hit(RIGHT)

    def _hit(self, outlane):
        if outlane != self.lit:
            return

        self._light(None)
        self.player.had_bonus_ball = True
        self.player.extra_balls += 1        # base calls it out (modes/base/shoot_again.py)
