"""Sonar: one advance short of the full missile, a ping every 10 seconds until it's full.

- Each ping is a sweep up the missile lane: the nine lit inserts flash lime green one after another,
  bottom up, and it pings as it gets to the saucer, which flares.
- With the first sweep, and every third one after, the display shows the radar for a moment: a
  sweep round to a blip, and what the missile pays with one more advance.
- It stops once the missile's full (its own callout takes over), collected, or the ball's over.

New: COMBAT never had it, and it changes no scores.
"""

from functools import partial

from vukery import Mode

from .scenes import radar
from .shows import LANES, passing, ping_at_the_saucer

PING_EVERY = 10.0     # seconds
STEP = 0.12           # seconds from one insert to the next, up the lane
RADAR_SECONDS = 2.6   # as long as assets/videos/radar.mp4
RADAR_EVERY = 3       # sweeps
CUE_ADVANCES = 9      # one short of the full missile, in its cue


class Sonar(Mode):
    priority = 130    # its lights over hole_score's (125), its radar over the missile's slide
    start_on = "hole_score_one_to_go"
    stop_on = ("hole_score_full", "hole_score_redeem")

    scenes = (radar,)

    def cue(self, cue):
        cue.start_game()
        cue.plunge()
        cue.switch("s_rollover_advance_hole_1", times=CUE_ADVANCES)

    def mode_start(self, points):
        self.publish(points=f"{points:,}")
        self.sweeps = 0

        self.sweep()
        self.every("sweep", PING_EVERY, self.sweep)

    def sweep(self):
        """Up the lane, an insert at a time, and a ping at the saucer; now and then, the radar."""
        if self.sweeps % RADAR_EVERY == 0:
            self.show_scene(radar, seconds=RADAR_SECONDS)
        self.sweeps += 1

        for number, lane in enumerate(LANES):
            self.delay(lane, number * STEP, partial(self._pass, lane))
        self.delay("ping", len(LANES) * STEP, self.ping)

    def _pass(self, lane):
        self.play_show(passing(lane), key=lane, loops=0)

    def ping(self):
        self.play_sound("sonar_ping_sfx")
        self.play_show(ping_at_the_saucer, loops=0)
