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

During multiball it pays double, and a big one goes red, like the bumper rings.

MPF: the initialize mode's spins and hole_score counters and light_player,
plus the hole_score mode.
"""

from vukery import BallHold, Mode, on

from ..shared import theme  # the slide's colors (the lanes' are below)
from ..shared.progress import Progress
from .scenes import FLIGHT_SECONDS, missile_away, missile_away_doubled, missile_progress
from .shows import COLORS, IN_MULTIBALL, missile_launch

MAX = 10
SPINS_PER_ADVANCE = 5
HOLDS = 1.0               # seconds the saucer keeps a ball
IN_MULTIBALL_PAYS = 2     # times as much
BIG = 5_000               # a collect this big launches the missile
LANES = [f"l_hole_score_lane_{number}" for number in range(1, MAX + 1)]
GREEN, PINK, YELLOW = "56a20a", "ff69b4", "yellow"
LANE_COLORS = [GREEN] * 3 + [PINK] * 3 + [YELLOW] * 3 + [theme.LAMP_ORANGE]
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

    scenes = (missile_progress, missile_away, missile_away_doubled)

    player_vars = {"hole_score_count": 0}
    saucer = BallHold("bd_missile", balls=1, name="missile_hold")

    def mode_start(self):
        self.spins = 0
        self.player.hole_score_count = 0
        self.show_lanes()

    @on.switch(
        "s_rollover_advance_hole_1",
        "s_rollover_advance_hole_2",
        "s_stationary_advance_hole_score",
    )
    def advance(self):
        if self.player.hole_score_count < MAX:
            self.player.hole_score_count += 1
            self.show_lanes()
            self.play_sound("missile_advance_pool")
            self._show()

            if self.player.hole_score_count == MAX - 1:
                self.post("hole_score_one_to_go", points=self.pays(MAX))   # modes/sonar/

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
        self.delay("kick_out", HOLDS, self.saucer.release_one)

        count = self.player.hole_score_count
        points = self.pays(count)
        event = "hole_score_redeem_max" if count >= MAX else "hole_score_redeem"

        self.score(points, "s_kicker_missile")
        self.post(event, count=count)
        self.fly_the_missile(count, event)

        self.player.hole_score_count = 0
        self.show_lanes()

    def fly_the_missile(self, count, callout):
        """A big one: the missile flies over, with the callout (the event's name) and
        missile_launch, twice for the full 50,000. A small one is just game_sounds'
        missile_collect_sfx: the saucer's hit too often to call each one out."""
        if collect_points(count) >= BIG:
            self.play_sound(callout, delay=0.5)
            self._launch(loops=1 if count >= MAX else 0)

    def pays(self, count):
        """What the saucer pays now for ``count`` advances."""
        doubled = IN_MULTIBALL_PAYS if self.is_running("multiball") else 1
        return collect_points(count) * doubled

    def _launch(self, loops):
        """The rocket climbs the lanes, and the missile flies over the score, instead of the
        progress slide if that's still up. In red during multiball."""
        is_doubled = self.is_running("multiball")
        away = missile_away_doubled if is_doubled else missile_away
        colors = IN_MULTIBALL if is_doubled else COLORS

        self.play_show(missile_launch(colors), priority=10, loops=loops)
        self.remove_scene(missile_progress)
        self.show_scene(away, seconds=FLIGHT_SECONDS)

    def _show(self):
        """The progress slide: the lanes lit so far, and what the saucer pays now."""
        count = self.player.hole_score_count
        colors = [color if lane <= count else None for lane, color in enumerate(SLIDE_COLORS, 1)]
        points = self.pays(count)
        caption = f"MISSILE READY: {points:,}" if count >= MAX else f"COLLECT {points:,}"
        if self.is_running("multiball"):
            caption += " X2"

        self.show_progress(missile_progress, colors, caption)

    def show_lanes(self):
        """Light one lane per advance, in its color."""
        count = self.player.hole_score_count

        self.light(LANES[count:], None)
        for lane, color in zip(LANES[:count], LANE_COLORS, strict=False):
            self.light(lane, color)
