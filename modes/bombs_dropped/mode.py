"""Laser-guided bombs: after all five B.O.M.B.S. drop targets are down.

- The drop target scores 10,000 instead of 1,000.
- The torpedo (the special target) scores 20,000 and ends it. The first one of
  the game awards a bonus ball (an extra ball), as Zaccaria's instruction card has it.

While it runs, the gun locks the ball for multiball, and still scores base's
5,000. When it ends, the drop targets are reset; after multiball, they have to be hit again.
"""

from vukery import BallHold, Mode, Score, on

from .scenes import SECONDS, bombs_away
from .shows import laser_sweep

LIT = "red"
GUN_CALLOUT = 5.0   # seconds in: special_bombs starts at 2 and lasts 2.9


class BombsDropped(Mode):
    priority = 125
    start_on = "bombs_complete"     # posted by base
    stop_on = (
        "s_stationary_special_active",
        "ball_hold_gun_multi_balls_released",   # multiball's on: MPF has no special during it
        "mode_multiball_stopped",
    )

    scenes = (bombs_away,)

    player_vars = {"special_bonus_ball": False}      # the special's extra ball, once a game
    # locks the ball that starts multiball, until the second one is plunged and hits a switch
    gun = BallHold("bd_gun", balls_to_hold=1, name="gun_multi")

    scoring = {
        "s_stationary_special": Score(20000, block=True),
        "s_drop_target": Score(10000, block=True),
    }

    def cue(self, cue):         # vuk me's mode list, and game.cue in specs
        cue.start_game()
        cue.plunge()
        cue.switch("s_drop_target_reset")      # the bank's reset starts it, as all five down do

    def mode_start(self):
        self.light("l_special", LIT)

        self.show_scene(bombs_away, seconds=SECONDS)     # over the score, until they've fallen
        self.play_show(laser_sweep, priority=10, loops=1)   # twice
        self.play_sound("laser_bombs_sfx")
        self.play_sound("special_bombs", delay=2.0)   # the callout
        self.delay("gun_callout", GUN_CALLOUT, self.call_out_gun)

    def call_out_gun(self):
        """Shoot the gun to start the assault, unless it's loaded already."""
        if not self.is_running("multiball"):
            self.play_sound("bombs_full")

    def mode_stop(self):
        self.machine.coils["c_drop_target"].pulse()   # reset the drop targets

    @on.event("sw_playfield_active")
    def let_locked_ball_go(self):
        self.gun.release_one()

    @on.event("mode_multiball_started", "ball_will_end")
    def lock_no_more(self):
        self.gun.disable()

    @on.switch("s_stationary_special")
    def torpedo(self):
        if not self.player.special_bonus_ball:
            self.player.special_bonus_ball = True
            self.player.extra_balls += 1   # base calls it out (modes/base/shoot_again.py)
