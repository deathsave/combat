"""The badges along the top of the score: the features running now, lit like the playfield's
inserts.

Each feature has its own place, dark while it's off and lit while it's on. A
badge can flash between two colors and say something else while it's lit:
flash score flashes white and blue, "HIT THE FLASHING POPS".

Each badge is two plates in the same place, the second blinking over the
first; a badge that doesn't flash has the same plate twice. They're published
for the score scene as {base.badge_<feature>_<plate>_label}, _color and _text,
the plates being "steady" and "flash".
"""

from dataclasses import dataclass

from vukery import on

from .theme import BLUE, GOLD, INK, PINK, RED, WHITE

DARK, DIM = "232b5e", "59609a"   # an unlit badge, and its letters


@dataclass(frozen=True)
class Badge:
    label: str
    colors: tuple[str, ...]      # lit: one color, or two to flash between
    lit: str | None = None       # what it says lit, if not its label
    width: float = 1.0           # its share of the row


BADGES = {
    "flash_score": Badge("FLASH SCORE", (WHITE, BLUE), lit="HIT THE FLASHING POPS", width=1.4),
    "laser_bombs": Badge("LASER BOMBS", (RED,)),
    "multiball": Badge("MULTIBALL", (PINK,)),
    "bonus_x10": Badge("BONUS X10", (GOLD,)),
}
# the modes that are features: laser bombs is the bombs_dropped mode
MODES = {"flash_score": "flash_score", "laser_bombs": "bombs_dropped", "multiball": "multiball"}
PLATES = ("steady", "flash")


def text_on(color):
    """The letters on a lit plate: white on the blue, ink on the rest."""
    return WHITE if color == BLUE else INK


class Badges:
    """Mixed into Base, so the badges are kept while the ball is in play."""

    def light_badges(self):
        """Every badge as it is now (a new ball: the multiplier is out, a feature may run on)."""
        self.lit = {
            feature: feature in MODES and self._running(MODES[feature])
            for feature in BADGES
        }
        self._publish_badges()

    @on.event("mode_flash_score_started")
    @on.event("mode_flash_score_stopped")
    @on.event("mode_bombs_dropped_started")
    @on.event("mode_bombs_dropped_stopped")
    @on.event("mode_multiball_started")
    @on.event("mode_multiball_stopped")
    def feature_changed(self, **_):
        for feature, mode in MODES.items():
            self.lit[feature] = self._running(mode)
        self._publish_badges()

    def _running(self, name):
        """Started and not on its way out (it's still active while mode_<name>_stopped is
        posted)."""
        mode = self.machine.modes[name]

        return mode.active and not mode.stopping

    @on.switch("s_kicker_gun")
    def multiplier_lit(self):
        self.lit["bonus_x10"] = True   # explosion_bonus's multiplier, for the rest of the ball
        self._publish_badges()

    def _publish_badges(self):
        values = {}
        for feature, badge in BADGES.items():
            lit = self.lit[feature]
            label = (badge.lit or badge.label) if lit else badge.label
            # a steady badge is the same plate twice
            colors = badge.colors * 2

            for plate, color in zip(PLATES, colors, strict=False):
                values |= {
                    f"badge_{feature}_{plate}_label": label,
                    f"badge_{feature}_{plate}_color": color if lit else DARK,
                    f"badge_{feature}_{plate}_text": text_on(color) if lit else DIM,
                }
        self.publish(**values)
