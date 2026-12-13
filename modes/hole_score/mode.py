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

from ..base import theme  # the slide's colors (the lanes' are below)
from ..base.progress import Progress
from .scenes import FLIGHT_SECONDS, missile_away, missile_progress

MAX = 10
SPINS_PER_ADVANCE = 5
GREEN, PINK, YELLOW, ORANGE = "56a20a", "ff69b4", "ffff00", "ff8000"
LANE_COLORS = [GREEN] * 3 + [PINK] * 3 + [YELLOW] * 3 + [ORANGE]
SLIDE_COLORS = [theme.GREEN] * 3 + [theme.PINK] * 3 + [theme.GOLD] * 3 + [theme.ORANGE]


def collect_points(count):
    """What the saucer pays for ``count`` advances."""
    match count:
        case c if c >= MAX:
            return 50_000
        case c if c > 6:
            return 5_000
        case c if c > 3:
            return 500
        case _:
            return 50


class HoleScore(Progress, Mode):
    priority = 125
    start_on = "ball_started"   # the count starts over every ball

    scenes = (missile_progress, missile_away)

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
            self._show()

            if self.player.hole_score_count == MAX:
                self.play_sound("hole_score_full")   # the callout: ready to launch
                self.post("hole_score_full")         # lights the bonus ball (modes/bonus_ball/)

    @on.switch("s_spinner")
    def spin(self):
        self.spins += 1

        if self.spins == SPINS_PER_ADVANCE:
            self.spins = 0
            self.advance()

    @on.switch("s_kicker_missile")
    def collect(self):
        count = self.player.hole_score_count
        points = collect_points(count)
        event = "hole_score_redeem_max" if count >= MAX else "hole_score_redeem"

        self.score(points, "s_kicker_missile")
        self.post(event, count=count)

        # a big one (5,000 or 50,000): the missile flies over, with the callout (the event's name)
        # and missile_launch.yaml, twice for the full 50,000. A small one is just game_sounds'
        # missile_collect_sfx: the saucer's hit too often to call each one out.
        if points >= 5_000:
            self.play_sound(event, delay=0.5)
            self.play_show("missile_launch", loops=1 if count >= MAX else 0)
            self._launch()

        self.player.hole_score_count = 0
        self.show_lanes()

    def _launch(self):
        """The missile flies over the score, instead of the progress slide if that's still up."""
        self.remove_scene(missile_progress)
        self.show_scene(missile_away)
        self.delay("missile_away", FLIGHT_SECONDS, lambda: self.remove_scene(missile_away))

    def _show(self):
        """The progress slide: the lanes lit so far, and what the saucer pays now."""
        count = self.player.hole_score_count
        colors = [color if lane <= count else None for lane, color in enumerate(SLIDE_COLORS, 1)]
        points = collect_points(count)
        caption = f"MISSILE READY: {points:,}" if count >= MAX else f"COLLECT {points:,}"

        self.show_progress(missile_progress, colors, caption)

    @property
    def lanes(self):
        return self.machine.light_groups["hole_score_lanes"]   # MPF: tag_hole_score

    def show_lanes(self):
        """Light one lane per advance, in its color."""
        lit = self.player.hole_score_count

        for lane, (light, color) in enumerate(zip(self.lanes, LANE_COLORS, strict=True), start=1):
            if lane <= lit:
                light.color(color)
            else:
                light.off()
