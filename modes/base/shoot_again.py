"""Shoot again: its light, for the ball save and for an extra ball, and their callouts.

The playfield says "SAME PLAYER SHOOTS AGAIN when lit": the light blinks while the
ball save runs, and stays on while the player has an extra ball to come. A saved ball
gets "Torna in battaglia sailor!". An extra ball's callout and a replay's knock are game_sounds',
as a replay can come with the end-of-ball bonus, once base has stopped.

MPF: the initialize mode's show_player and widget_player on the default ball
save's events, and base's sound_player. The ball save itself is base's
(mode.py).
"""

from vukery import on

from ..shared.score import score
from .scenes import shoot_again
from .shows import shoot_again_hurry, shoot_again_lit

ORANGE = "ffa500"   # as in the ball save's shows


class ShootAgain:
    """Mixed into Base, so these run while the ball does."""

    def light_shoot_again(self):
        """On while there's an extra ball to come. The ball save's shows blink over it."""
        self.light("l_shoots_again", ORANGE if self.player.extra_balls else None)

    @on.event("player_extra_balls")
    def extra_balls_changed(self):
        self.light_shoot_again()

    @on.event("ball_save_default_timer_start")
    def blink(self):
        self.play_show(shoot_again_lit, priority=1)            # over the extra ball's light

    @on.event("ball_save_default_hurry_up")
    def blink_faster(self):
        self.stop_show(shoot_again_lit)
        self.play_show(shoot_again_hurry, priority=1, loops=0)

    @on.event("ball_save_default_disabled")
    def stop_blinking(self):
        self.stop_show(shoot_again_lit)
        self.stop_show(shoot_again_hurry)

    @on.event("ball_save_default_saving_ball")
    def ball_saved(self):
        self.play_sound("ball_saved")
        self.show_scene(shoot_again)

    @on.switch("s_shooter_lane", state="inactive")
    @on.event("sw_playfield_active")
    def back_in_play(self):
        self.show_scene(score)
