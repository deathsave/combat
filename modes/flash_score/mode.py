"""Flash score hurry up: 15 seconds after the gun or missile kicker, from the last one: the
playfield says a ball leaving either "scores FLASH SCORE on bumpers", so each starts it over.

The pop bumpers and the spinner score 1,000 *instead of* their usual 100,
and the spinner is lit.
"""

from vukery import Mode, Score, on

FLASH_SECONDS = 15


class FlashScore(Mode):
    priority = 125              # above base (100), so its scores replace base's
    start_on = ("s_kicker_gun_active", "s_kicker_missile_active")

    scoring = {                 # MPF: score: 1000|block
        "s_bumper_1": Score(1000, block=True),
        "s_bumper_2": Score(1000, block=True),
        "s_bumper_3": Score(1000, block=True),
        "s_spinner": Score(1000, block=True),
    }

    def mode_start(self, **_):
        self.start_clock()
        self.machine.lights["l_spinner"].color("ffffff")

        self.play_show("flash_start", loops=3, priority=10)   # flash_start.yaml: 4 strobes, over…
        self.play_show("bumper_chase")   # bumper_chase.yaml: the rings take turns, until it stops
        self.play_sound("flash_score", delay=1.0)   # the callout

    @on.switch("s_kicker_gun")
    @on.switch("s_kicker_missile")
    def start_clock(self):
        self.delay("over", FLASH_SECONDS, self.stop)   # it also ends with the ball

    def mode_stop(self, **_):
        self.machine.lights["l_spinner"].off()
