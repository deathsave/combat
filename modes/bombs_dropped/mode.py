"""Laser-guided bombs: after all five B.O.M.B.S. drop targets are down.

- The drop target scores 10,000 instead of 1,000.
- The torpedo (the special target) scores 20,000 and ends it.
- Either outlane awards an extra ball, once per game.

While it runs, the gun locks the ball for multiball (the gun_multi ball
hold, config/game.yaml). When it ends, the drop targets are reset; after
multiball, they have to be hit again.
"""

from vukery import Mode, Score, on

from .scenes import SECONDS, bombs_away

LIT = "ff0000"
GUN_CALLOUT = 5.0   # seconds in: special_bombs starts at 2 and lasts 2.9


class BombsDropped(Mode):
    priority = 125
    start_on = "bombs_complete"     # posted by base
    stop_on = ("s_stationary_special_active", "mode_multiball_stopped")

    scenes = (bombs_away,)

    scoring = {
        "s_stationary_special": Score(20000, block=True),
        "s_drop_target": Score(10000, block=True),
        "s_kicker_gun": Score(0, block=True),   # loading the gun scores nothing here
    }

    def mode_start(self, **_):
        for name in ("l_special", "l_bonus_ball_1", "l_bonus_ball_2"):
            self.machine.lights[name].color(LIT)

        self.show_scene(bombs_away)   # over base's score, until the bombs have fallen
        self.delay("bombs_away", SECONDS, lambda: self.remove_scene(bombs_away))
        self.play_show("laser_bombs", loops=1)   # laser_bombs.yaml: the laser sweeps, twice
        self.play_sound("laser_bombs_sfx")
        self.play_sound("special_bombs", delay=2.0)   # the callout
        self.delay("gun_callout", GUN_CALLOUT, self.call_out_gun)

    def call_out_gun(self):
        """Shoot the gun to start the assault, unless it's loaded already."""
        if not self.machine.modes["multiball"].active:
            self.play_sound("bombs_full")

    def mode_stop(self, **_):
        for name in ("l_special", "l_bonus_ball_1", "l_bonus_ball_2"):
            self.machine.lights[name].off()

        self.machine.coils["c_drop_target"].pulse()   # reset the drop targets

    @on.switch("s_rollover_bonus_ball_1")
    @on.switch("s_rollover_bonus_ball_2")
    def outlane(self):
        self.machine.lights["l_bonus_ball_1"].off()
        self.machine.lights["l_bonus_ball_2"].off()

        if not self.player.get("laser_bombs_extra_ball", False):   # MPF: extra_balls, once per game
            self.player.laser_bombs_extra_ball = True
            self.player.extra_balls += 1
            self.play_sound("missile_advance_3_sfx")   # MPF: on extra_ball_awarded
            self.play_sound("extra_ball")              # the callout
