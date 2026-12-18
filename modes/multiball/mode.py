"""Multiball: two balls, once laser bombs' gun lock is full.

MPF: the multiball mode. During laser bombs (bombs_dropped), the gun locks
the ball (its gun_multi ball hold); that starts this mode, and its
multiball serves a second ball to the shooter lane. Once it's plunged and
hits a playfield switch, the gun lets the locked ball go. Laser bombs ends
then, so there's no special during multiball.

- The bumpers and the spinner score 10 times as much, the rest twice (MPF: |block over
  base), and it all counts toward multiball_score, its own high score table.
- Its music replaces base's, the spinner is lit, everything flashes red and
  white as it starts, and the bumper rings turn like alarm beacons until it
  ends (MPF: the rings flashed blue, flash score's bumper_flash).
- It ends when a ball drains: no shoot again in COMBAT.
"""

from vukery import Award, Mode, Multiball, Score, on

from .shows import alarm, multiball_start


def paid(points):
    """MPF: score: points|block, plus multiball_score: points."""
    return (Score(points, block=True), Award(multiball_score=points))


class MultiballMode(Mode):
    name = "multiball"
    priority = 150
    start_on = "ball_hold_gun_multi_full"
    stop_on = "multiball_multi_bombs_ball_lost"

    player_vars = {"multiball_score": 0}                 # its own high score table
    # no shoot again: you can camp in the shooter lane
    multiball = Multiball(ball_count=2, shoot_again=0, name="multi_bombs")

    scoring = {
        "s_bumper_1": paid(1000),            # the bumpers score 10x all day during multiball
        "s_bumper_2": paid(1000),
        "s_bumper_3": paid(1000),
        "s_kicker_gun": paid(10000),
        "s_slingshot_1": paid(20),
        "s_slingshot_2": paid(20),
        "s_spinner": paid(1000),
        "s_rollover_bonus_ball_1": paid(2000),
        "s_rollover_bonus_ball_2": paid(2000),
        "s_rollover_advance_hole_1": paid(2000),
        "s_rollover_advance_hole_2": paid(2000),
        "s_stationary_thousand": paid(2000),
        "s_stationary_special": paid(1000),
        "s_drop_target": paid(2000),
        "s_drop_target_behind": paid(1000),
        "s_stationary_advance_bonus": paid(200),
        "s_stationary_advance_hole_score": paid(200),
    }

    def cue(self, cue):         # the gun locks the ball during laser-guided bombs
        cue.mode("bombs_dropped")
        cue.switch("s_kicker_gun")

    def mode_start(self):
        self.play_sound("multiball_sfx")
        self.play_sound("multiball_bgm")   # base stops its own for it (modes/base/sounds.py)
        self.play_sound("multiball_ready", delay=1.0)   # the callout: the second ball is coming

        self.play_show(multiball_start, loops=9, priority=10)   # 2 s of red and white, over…
        self.play_show(alarm)                                   # …the rings, turning until it ends
        self.light("l_spinner")

    @on.event("ball_hold_gun_multi_balls_released")
    def locked_ball_released(self):
        self.play_sound("multiball_begins")   # the callout: both balls are in play
