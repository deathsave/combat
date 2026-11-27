"""The ball save's look: the shoot again light, "Torna in battaglia sailor!", and the callout.

MPF: the initialize mode's show_player and widget_player on the default ball
save's events, and base's sound_player. The ball save itself is the
ball_saves: device in config/machine.yaml.
"""

from vukery import on

from .scenes import score, shoot_again


class ShootAgain:
    """Mixed into Base, so these run while the ball does."""

    @on.event("ball_save_default_timer_start")
    def shoot_again_lit(self, **_):
        self.play_show("shoot_again_normal")                  # shoot_again_normal.yaml: blinks until stopped

    @on.event("ball_save_default_hurry_up")
    def shoot_again_hurry(self, **_):
        self.stop_show("shoot_again_normal")
        self.play_show("shoot_again_hurry", loops=0)          # faster, once through

    @on.event("ball_save_default_disabled")
    def shoot_again_over(self, **_):
        self.stop_show("shoot_again_normal")
        self.stop_show("shoot_again_hurry")

    @on.event("ball_save_default_saving_ball")
    def ball_saved(self, **_):
        self.play_sound("ball_saved")
        self.show_scene(shoot_again)

    @on.switch("s_shooter_lane", state="inactive")
    @on.event("sw_playfield_active")
    def back_in_play(self, **_):
        self.show_scene(score)
