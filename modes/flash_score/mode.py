"""Flash score hurry up: 15 seconds after the gun or missile kicker, from the last one: the
playfield says a ball leaving either "scores FLASH SCORE on bumpers", so each starts it over.

The pop bumpers and the spinner score 1,000 *instead of* their usual 100,
and the spinner is lit.
"""

from vukery import Mode, Score, on

from ..shared.shows import bumper_chase
from .shows import flash_start

FLASH_SECONDS = 15


class FlashScore(Mode):
    priority = 125              # above base (100), so its scores replace base's
    start_on = ("s_kicker_gun_active", "s_kicker_missile_active")
    stop_after = FLASH_SECONDS  # a hurry up

    scoring = {                 # MPF: score: 1000|block
        "s_bumper_1": Score(1000, does_block=True),
        "s_bumper_2": Score(1000, does_block=True),
        "s_bumper_3": Score(1000, does_block=True),
        "s_spinner": Score(1000, does_block=True),
    }

    def cue(self, cue):
        cue.start_game()
        cue.plunge()
        cue.switch("s_kicker_gun")

    def mode_start(self):
        self.light("l_spinner")

        self.play_show(flash_start, loops=3, priority=10)   # 4 strobes, over…
        self.play_show(bumper_chase)      # …the rings taking turns, until it stops
        self.play_sound("flash_score", delay=1.0)   # the callout

    @on.switch("s_kicker_gun", "s_kicker_missile")
    def start_clock(self):
        self.stop(after=FLASH_SECONDS)    # from the last kicker; it also ends with the ball
