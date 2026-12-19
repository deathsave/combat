"""Base: playfield scoring, the B.O.M.B.S. drop target count, and the score display.

MPF: the base mode's variable_player, event_player and bombs counter, plus
the initialize mode's drop target reset at the start of each ball.
"""

from vukery import BallHold, BallSave, Mode, on

from ..shared.progress import Progress  # B.O.M.B.S. as it builds up
from ..shared.score import score
from ..shared.theme import RED
from .badges import Badges  # the features running, along the top of the score
from .scenes import bombs_progress, shoot_again
from .shoot_again import ShootAgain  # its light, and the ball save's screen and callouts
from .shows import missile_glow
from .sounds import BaseSounds  # the music and a sound per target, in a file next to this one

# after the bank's raised, its own switches shake: not bombs (MPF: initialize raised it, and base
# started half a second later)
BANK_SETTLES = 0.5
GUN_HOLDS = 1.0     # seconds the gun keeps a ball
BOMBS = 5  # one switch (s_drop_target) for all five B.O.M.B.S. drop targets


class Base(Badges, Progress, ShootAgain, BaseSounds, Mode):
    priority = 100
    start_on = "ball_started"

    scenes = (score, shoot_again, bombs_progress)

    ball_save = BallSave(
        name="default",
        active_time=10,
        hurry_up_time=2,              # part of active_time
        grace_period=2,               # and this is after it, so 12 seconds in all
        auto_launch=False,
        # the plunge, and not the first switch hit: the drop targets' switch flickers as the bank's
        # raised, before the ball's even out (seen on the machine, 2026-11-28)
        timer_start_events="s_shooter_lane_inactive",
        light="l_shoots_again",       # flashes while it runs, twice as fast for its last 2 seconds
        light_color="ffa500",         # orange
        light_flash=0.5,
    )

    gun = BallHold("bd_gun", balls_to_hold=1, name="gun_hold")   # laser bombs has its own

    player_vars = {"launch_called_out": False}                   # each player's first (sounds.py)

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

    def mode_start(self):
        self.count_again()         # B.O.M.B.S. is all five on one ball
        self.pulse("c_drop_target")   # stand the drop targets up for the new ball

        self.light_badges()
        self.light_shoot_again()   # an extra ball may be left from the last ball
        self.show_scene(score)
        self.play_show(missile_glow)
        self.start_ambience()

    @on.switch("s_drop_target")
    def bomb_dropped(self):
        if self.is_running("bombs_dropped"):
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
    def count_again(self):
        """The bank's just been raised: five to go, once it's still."""
        self.bombs_left = BOMBS
        self.bank_settling = True
        self.delay("bank_settles", BANK_SETTLES, self._bank_settled)

    def _bank_settled(self):
        self.bank_settling = False

    # --- the gun's ball: kicked out a second after it lands, unless laser bombs wants it

    @on.event("ball_hold_gun_hold_full")
    def kick_out(self):
        self.delay("kick_out", GUN_HOLDS, self.gun.release_one)

    @on.event("mode_bombs_dropped_started")
    def leave_gun_to_laser_bombs(self):
        self.gun.disable()

    @on.event("mode_bombs_dropped_stopped")
    def take_gun_back(self):
        self.gun.enable()
