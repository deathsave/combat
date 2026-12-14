"""Base: playfield scoring, the B.O.M.B.S. drop target count, and the score display.

MPF: the base mode's variable_player, event_player and bombs counter, plus
the initialize mode's drop target reset at the start of each ball.
"""

from vukery import Mode, on

from .badges import Badges  # the features running, along the top of the score
from .progress import Progress  # B.O.M.B.S. as it builds up
from .scenes import bombs_progress, score, shoot_again
from .shoot_again import ShootAgain  # its light, and the ball save's screen and callouts
from .sounds import BaseSounds  # the music and a sound per target, in a file next to this one
from .theme import RED

# after the bank's raised, its own switches shake: not bombs (MPF: initialize raised it, and base
# started half a second later)
BANK_SETTLES = 0.5
BOMBS = 5  # one switch (s_drop_target) for all five B.O.M.B.S. drop targets


class Base(Badges, Progress, ShootAgain, BaseSounds, Mode):
    priority = 100
    start_on = "ball_started"

    scenes = (score, shoot_again, bombs_progress)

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
        "s_drop_target": lambda mode: 0 if mode.bank_settling else 1000,
        "s_drop_target_behind": 500,
        "s_stationary_advance_bonus": 100,
        "s_stationary_advance_hole_score": 100,
        "s_kicker_gun": 5000,
    }

    def mode_start(self, **_):
        self.count_again()         # B.O.M.B.S. is all five on one ball
        self.machine.coils["c_drop_target"].pulse()   # stand the drop targets up for the new ball

        self.light_badges()
        self.light_shoot_again()   # an extra ball may be left from the last ball
        self.show_scene(score)
        # the missile light pulses red to yellow (hole_score_collect.yaml)
        self.play_show("hole_score_collect")
        self.start_music()

    def mode_stop(self, **_):
        self.machine.lights["l_shoots_again"].off()

    @on.switch("s_drop_target")
    def bomb_dropped(self):
        if self.machine.modes["bombs_dropped"].active:
            return  # the count pauses while laser-guided bombs run
        if self.bank_settling:
            return

        self.bombs_left -= 1
        self._show_bombs()
        if self.bombs_left == 0:
            self.post("bombs_complete")  # starts bombs_dropped

    def _show_bombs(self):
        """The progress slide: a red letter for each target down."""
        down = BOMBS - self.bombs_left
        colors = [RED if letter <= down else None for letter in range(1, BOMBS + 1)]
        caption = "LASER-GUIDED BOMBS!" if self.bombs_left == 0 else f"{self.bombs_left} TO GO"

        self.show_progress(bombs_progress, colors, caption)

    @on.switch("s_drop_target_reset")
    def bombs_reset(self):
        if self.bank_settling:
            return
        self.post("bombs_complete")  # the reset switch starts it too (MPF: event_player)

    @on.event("mode_bombs_dropped_stopped")
    def count_again(self, **_):
        """The bank's just been raised: five to go, once it's still."""
        self.bombs_left = BOMBS
        self.bank_settling = True
        self.delay("bank_settles", BANK_SETTLES, self._bank_settled)

    def _bank_settled(self):
        self.bank_settling = False
