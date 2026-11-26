"""Missile launch (hole score): advance it, then collect it in the missile saucer.

Advanced by the two inlane rollovers, the "advance hole score" target, and
every 5 spins of the battleship spinner, up to 10. The ten lane lights show
how far. Rolling into the saucer collects it and starts over:

| advanced | points |
|---|---|
| 0 to 3 | 50 |
| 4 to 6 | 500 |
| 7 to 9 | 5,000 |
| 10 | 50,000 |

MPF: the initialize mode's spins and hole_score counters and light_player,
plus the hole_score mode. Multiball's double award isn't migrated.
"""

from vukery import Mode, on

MAX = 10
SPINS_PER_ADVANCE = 5
LANE_COLORS = ["56a20a"] * 3 + ["ff69b4"] * 3 + ["ffff00"] * 3 + ["ff8000"]  # green, pink, yellow, orange


class HoleScore(Mode):
    priority = 125
    start_on = "ball_started"   # the count starts over every ball

    def mode_start(self, **_):
        self.spins = 0
        self.player.hole_score_count = 0
        self.show_lanes()

    def mode_stop(self, **_):
        self.lanes.off()

    @on.switch("s_rollover_advance_hole_1")
    @on.switch("s_rollover_advance_hole_2")
    @on.switch("s_stationary_advance_hole_score")
    def advance(self):
        if self.player.hole_score_count < MAX:
            self.player.hole_score_count += 1
            self.show_lanes()
            self.play_sound("missile_advance_pool")

    @on.switch("s_spinner")
    def spin(self):
        self.spins += 1
        if self.spins == SPINS_PER_ADVANCE:
            self.spins = 0
            self.advance()

    @on.switch("s_kicker_missile")
    def collect(self):
        count = self.player.hole_score_count
        match count:
            case c if c >= MAX:
                points, event = 50_000, "hole_score_redeem_max"
            case c if c > 6:
                points, event = 5_000, "hole_score_redeem"
            case c if c > 3:
                points, event = 500, "hole_score_redeem"
            case _:
                points, event = 50, "hole_score_redeem"
        self.score(points, "s_kicker_missile")
        self.post(event, count=count)
        self.play_sound(event, delay=0.5)   # the callout has the event's name (hole_score_redeem or _max)
        self.player.hole_score_count = 0
        self.show_lanes()

    @property
    def lanes(self):
        return self.machine.light_groups["hole_score_lanes"]   # MPF: tag_hole_score

    def show_lanes(self):
        """Light one lane per advance, in its color."""
        for lane, (light, color) in enumerate(zip(self.lanes, LANE_COLORS, strict=True), start=1):
            if lane <= self.player.hole_score_count:
                light.color(color)
            else:
                light.off()
