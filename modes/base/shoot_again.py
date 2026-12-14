"""Shoot again: its light, for the ball save and for an extra ball, and their callouts.

The playfield says "SAME PLAYER SHOOTS AGAIN when lit": the light blinks while the
ball save runs, and stays on while the player has an extra ball to come. A saved ball
gets "Torna in battaglia sailor!"; an extra ball, its own callout, whoever awarded it
(a replay, the bonus ball, or laser bombs' special). A replay knocks, too.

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
    def extra_balls_changed(self, change):
        self.light_shoot_again()

        if change > 0:
            self.play_sound("missile_advance_3_sfx")   # MPF: on extra_ball_awarded
            self.play_sound("extra_ball")              # the callout

    @on.event("replay_awarded")
    def knock(self):
        self.machine.coils["c_knocker"].pulse()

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
