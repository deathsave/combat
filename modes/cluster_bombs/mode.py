"""Cluster bombs: the top rollovers light up in two clusters, taking turns every 8 seconds.

MPF: the cluster_bombs_a and cluster_bombs_b modes, which handed over to each
other on their 8-second timers all ball long. Here they're one mode.

- Cluster A is rollovers 1, 4 and 7; cluster B is 2, 3, 5 and 6. The lit
  cluster is orange.
- A lit rollover scores 5,000 instead of base's 500, and advances the
  explosion bonus (MPF: the cluster_a_advance_bonus and cluster_b_advance_bonus
  shots, whose _hit events the bonus counts).
- The other cluster's rollovers fire a near gunshot.
"""

from vukery import Mode, Score, on

from ..shared.theme import LAMP_ORANGE

CLUSTERS = {
    "a": ("s_rollover_top_1", "s_rollover_top_4", "s_rollover_top_7"),
    "b": ("s_rollover_top_2", "s_rollover_top_3", "s_rollover_top_5", "s_rollover_top_6"),
}
SECONDS = 8          # MPF: timers counting up from 0 to 8


def lit_points(switch):
    """5,000 instead of base's 500 while the switch's cluster is lit; base's 500 otherwise."""
    def lit(mode):
        return switch in CLUSTERS[mode.cluster]

    def points(mode):
        return 5000 if lit(mode) else 0

    return Score(points, does_block=lit)


class ClusterBombs(Mode):
    priority = 125
    start_on = "ball_started"   # MPF: ball_starting; it ends with the ball

    scoring = {
        switch: lit_points(switch)
        for cluster in CLUSTERS.values()
        for switch in cluster
    }

    def mode_start(self):
        self.cluster = "a"      # MPF: cluster A starts each ball
        self._light()
        self.every("turn", SECONDS, self._next)

    def _next(self):
        self.cluster = "b" if self.cluster == "a" else "a"
        self._light()

    def _light(self):
        for name, cluster in CLUSTERS.items():
            lights = [switch.replace("s_", "l_", 1) for switch in cluster]
            self.light(lights, LAMP_ORANGE if name == self.cluster else None)

    @on.switch(*CLUSTERS["a"], *CLUSTERS["b"])
    def rollover(self, switch):
        if switch in CLUSTERS[self.cluster]:
            # the explosion bonus counts these
            self.post(f"cluster_{self.cluster}_advance_bonus_hit")
        else:
            self.play_sound("gun_shot_near_sfx")
