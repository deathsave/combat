"""The badges along the top of the score: the features running now, lit like the playfield's
inserts.

Each feature has its own place (FLASH SCORE, LASER BOMBS, MULTIBALL, BONUS X10), dark while
it's off and lit in its color while it's on. They're published for the score scene as
{base.badge_<feature>}, with _color (the badge) and _text (its letters).
"""

from vukery import on

from .theme import GOLD, NAVY, ORANGE, PINK, RED

# feature → its label and its color, lit
BADGES = {
    "flash_score": ("FLASH SCORE", GOLD),
    "laser_bombs": ("LASER BOMBS", RED),
    "multiball": ("MULTIBALL", PINK),
    "bonus_x10": ("BONUS X10", ORANGE),
}
# the modes that are features: laser bombs is the bombs_dropped mode
MODES = {"flash_score": "flash_score", "laser_bombs": "bombs_dropped", "multiball": "multiball"}
DARK, DIM = "1d2675", "5a63a8"   # an unlit badge, and its letters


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
        for feature, (label, color) in BADGES.items():
            lit = self.lit[feature]
            values |= {
                f"badge_{feature}": label,
                f"badge_{feature}_color": color if lit else DARK,
                f"badge_{feature}_text": NAVY if lit else DIM,
            }
        self.publish(**values)
