"""Base: playfield scoring, the B.O.M.B.S. drop target count, and the score display.

MPF: the base mode's variable_player, event_player and bombs counter, plus
the initialize mode's drop target reset at the start of each ball.
"""

from vukery import Mode, on
from vukery.media.slides import Slide, Text

BOMBS = 5  # one switch (s_drop_target) for all five B.O.M.B.S. drop targets


class Base(Mode):
    priority = 100
    start_on = "ball_started"

    slides = {
        "score": Slide(
            Text("{player.score:,}", y=0.6, size=0.42),
            Text("PLAYER {player.number}   BALL {player.ball}", y=0.15, size=0.12, color="aaaaaa"),
        ),
    }

    scoring = {                       # MPF: variable_player
        "s_bumper_1": 100,
        "s_bumper_2": 100,
        "s_bumper_3": 100,
        "s_slingshot_1": 10,
        "s_slingshot_2": 10,
        "s_spinner": 100,
        "s_rollover_top_1": 500,
        "s_rollover_top_2": 500,
        "s_rollover_top_3": 500,
        "s_rollover_top_4": 500,
        "s_rollover_top_5": 500,
        "s_rollover_top_6": 500,
        "s_rollover_top_7": 500,
        "s_rollover_bonus_ball_1": 1000,
        "s_rollover_bonus_ball_2": 1000,
        "s_rollover_advance_hole_1": 1000,
        "s_rollover_advance_hole_2": 1000,
        "s_stationary_thousand": 1000,
        "s_stationary_special": 500,
        "s_drop_target": 1000,
        "s_drop_target_behind": 500,
        "s_stationary_advance_bonus": 100,
        "s_stationary_advance_hole_score": 100,
        "s_kicker_gun": 5000,
    }

    def mode_start(self, **_):
        self.bombs_left = BOMBS
        self.machine.coils["c_drop_target"].pulse()  # stand the drop targets back up for the new ball
        self.show_slide("score")

    @on.switch("s_drop_target")
    def bomb_dropped(self):
        if self.machine.modes["bombs_dropped"].active:
            return  # the count pauses while laser-guided bombs run
        self.bombs_left -= 1
        if self.bombs_left == 0:
            self.post("bombs_complete")  # starts bombs_dropped

    @on.switch("s_drop_target_reset")
    def bombs_reset(self):
        self.post("bombs_complete")  # the reset switch starts it too (MPF: event_player)

    @on.event("mode_bombs_dropped_stopped")
    def count_again(self, **_):
        self.bombs_left = BOMBS
