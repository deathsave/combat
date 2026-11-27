"""The gun and missile kickers: kick the ball back out a second after it lands.

MPF: bd_gun and bd_missile ball devices with ball holds. vukery doesn't have
those ball devices yet, so this pulses the kicker's coil once, a second after
its switch closes. It doesn't confirm the eject or retry (MIGRATION.md).
"""

from vukery import Mode, on

EJECT_DELAY = 1.0  # seconds, as MPF's release_one_events: s_kicker_missile_active: 1s
KICKERS = {"gun": ("s_kicker_gun", "c_kicker_gun", 1),   # MPF: bd_gun's ball_search_order
           "missile": ("s_kicker_missile", "c_kicker_missile", 2)}


class Kickers(Mode):
    priority = 300
    start_on = "reset_complete"
    game_mode = False           # balls are kicked out whether or not a game is running
    stop_on_ball_end = False

    def mode_start(self, **_):
        # Ball search fires the kickers too, as MPF's ball devices: in phase 1 only if empty.
        # (This mode starts once, at power-on, and never stops, so they sign up once.)
        for name, (switch, coil, order) in KICKERS.items():
            self.machine.ball_search.register(order, self._searcher(switch, coil), f"bd_{name}")

    def _searcher(self, switch, coil):
        def search(phase, iteration):
            if phase == 1 and self.machine.switches[switch].state:
                return False                       # a ball's in it: it kicks by itself
            self.machine.coils[coil].pulse()
            return True
        return search

    @on.switch("s_kicker_missile")
    def missile(self):
        self.delay("missile", EJECT_DELAY, self.machine.coils["c_kicker_missile"].pulse)

    @on.switch("s_kicker_gun")
    def gun(self):
        self.delay("gun", EJECT_DELAY, self.machine.coils["c_kicker_gun"].pulse)
