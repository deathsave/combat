"""The badges along the top of the score: the features running now, lit like the playfield's
inserts.

Each feature has its own place, dark while it's off and lit while it's on. A
badge can flash between two colors and say something else while it's lit:
flash score flashes white and blue, "HIT THE POPS".

Each badge is two plates in the same place, the second blinking over the
first; a badge that doesn't flash has the same plate twice. They're published
for the score scene as {base.badge_<feature>_<plate>_label}, _color and _text,
the plates being "steady" and "flash".
"""

from vukery import on

from ..shared.score import BADGES, PLATES
from ..shared.theme import DARK, DIM, text_on

# the modes that are features: laser bombs is the bombs_dropped mode
MODES = {"flash_score": "flash_score", "laser_bombs": "bombs_dropped", "multiball": "multiball"}


class Badges:
    """Mixed into Base, so the badges are kept while the ball is in play."""

    def light_badges(self):
        """Every badge as it is now (a new ball: the multiplier is out, a feature may run on)."""
        self.lit = {
            feature: feature in MODES and self.is_running(MODES[feature])
            for feature in BADGES
        }
        self._publish_badges()

    @on.event(
        "mode_flash_score_started",
        "mode_flash_score_stopped",
        "mode_bombs_dropped_started",
        "mode_bombs_dropped_stopped",
        "mode_multiball_started",
        "mode_multiball_stopped",
    )
    def feature_changed(self):
        for feature, mode in MODES.items():
            self.lit[feature] = self.is_running(mode)
        self._publish_badges()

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
