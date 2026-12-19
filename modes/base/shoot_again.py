"""Shoot again: its light, for the ball save and for an extra ball, and their callouts.

The playfield says "SAME PLAYER SHOOTS AGAIN when lit": the ball save flashes the light
while it runs (mode.py), and it stays on while the player has an extra ball to come. A saved ball
gets "Torna in battaglia sailor!". An extra ball's callout and a replay's knock are game_sounds',
as a replay can come with the end-of-ball bonus, once base has stopped.

MPF: the initialize mode's show_player and widget_player on the default ball
save's events, and base's sound_player. The ball save itself is base's
(mode.py).
"""

from vukery import on

from ..shared.score import score
from .scenes import shoot_again

ORANGE = "ffa500"   # as in the ball save's shows


class ShootAgain:
    """Mixed into Base, so these run while the ball does."""

    def light_shoot_again(self):
        """On while there's an extra ball to come. The ball save flashes over it."""
        self.light("l_shoots_again", ORANGE if self.player.extra_balls else None)

    @on.event("player_extra_balls")
    def extra_balls_changed(self):
        self.light_shoot_again()

    @on.event("ball_save_default_saving_ball")
    def ball_saved(self):
        self.play_sound("ball_saved")
        self.show_scene(shoot_again)

    @on.switch("s_shooter_lane", state="inactive")
    @on.event("sw_playfield_active")
    def back_in_play(self):
        self.show_scene(score)
