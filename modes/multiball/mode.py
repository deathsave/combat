"""Multiball: two balls, once laser bombs' gun lock is full.

MPF: the multiball mode. During laser bombs (bombs_dropped), the gun locks
the ball (the gun_multi ball hold, config/game.yaml); that starts this
mode, and the multi_bombs multiball serves a second ball to the shooter
lane. Once it's plunged and hits a playfield switch, the gun lets the
locked ball go. Laser bombs ends then, so no extra ball is awarded during
multiball.

- The bumpers and the spinner score 10 times as much, the rest twice (MPF: |block over
  base), and it all counts toward multiball_score, its own high score table.
- Its music replaces base's, the spinner is lit, everything flashes red and
  white as it starts, and the bumper rings turn like alarm beacons until it
  ends (MPF: the rings flashed blue, flash score's bumper_flash).
- It ends when a ball drains: no shoot again in COMBAT.
"""

from vukery import Award, Mode, Score, on


def multiball(points):
    """MPF: score: points|block, plus multiball_score: points."""
    return (Score(points, block=True), Award(multiball_score=points))


class Multiball(Mode):
    priority = 150
    start_on = "ball_hold_gun_multi_full"
    stop_on = "multiball_multi_bombs_ball_lost"

    scoring = {
        "s_bumper_1": multiball(1000),            # the bumpers score 10x all day during multiball
        "s_bumper_2": multiball(1000),
        "s_bumper_3": multiball(1000),
        "s_kicker_gun": multiball(10000),
        "s_slingshot_1": multiball(20),
        "s_slingshot_2": multiball(20),
        "s_spinner": multiball(1000),
        "s_rollover_bonus_ball_1": multiball(2000),
        "s_rollover_bonus_ball_2": multiball(2000),
        "s_rollover_advance_hole_1": multiball(2000),
        "s_rollover_advance_hole_2": multiball(2000),
        "s_stationary_thousand": multiball(2000),
        "s_stationary_special": multiball(1000),
        "s_drop_target": multiball(2000),
        "s_drop_target_behind": multiball(1000),
        "s_stationary_advance_bonus": multiball(200),
        "s_stationary_advance_hole_score": multiball(200),
    }

    def mode_start(self, **_):
        self.play_sound("multiball_sfx")
        self.play_sound("multiball_bgm")   # base stops its own for it (modes/base/sounds.py)
        self.play_sound("multiball_ready", delay=1.0)   # the callout: the second ball is coming

        self.play_show("multiball_start", loops=9, priority=10)   # 2 s of red and white, over…
        self.play_show("multiball_alarm")   # multiball_alarm.yaml: the rings turn, until it ends
        self.machine.lights["l_spinner"].color("ffffff")

    def mode_stop(self, **_):
        self.machine.lights["l_spinner"].off()

    @on.event("ball_hold_gun_multi_balls_released")
    def locked_ball_released(self, **_):
        self.play_sound("multiball_begins")   # the callout: both balls are in play

        # MPF: no extra balls from laser bombs during multiball
        self.machine.modes["bombs_dropped"].stop()
