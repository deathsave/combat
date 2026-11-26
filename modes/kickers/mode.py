"""The gun and missile kickers: kick the ball back out a second after it lands.

MPF: bd_gun and bd_missile ball devices with ball holds. vukery doesn't have
those ball devices yet, so this pulses the kicker's coil once, a second after
its switch closes. It doesn't confirm the eject or retry (MIGRATION.md).
"""

from vukery import Mode, on

EJECT_DELAY = 1.0  # seconds, as MPF's release_one_events: s_kicker_missile_active: 1s


class Kickers(Mode):
    priority = 300
    start_on = "reset_complete"
    game_mode = False           # balls are kicked out whether or not a game is running
    stop_on_ball_end = False

    @on.switch("s_kicker_missile")
    def missile(self):
        self.delay("missile", EJECT_DELAY, self.machine.coils["c_kicker_missile"].pulse)

    @on.switch("s_kicker_gun")
    def gun(self):
        self.delay("gun", EJECT_DELAY, self.machine.coils["c_kicker_gun"].pulse)
