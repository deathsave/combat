"""Score levels: an extra ball, and the knocker, the first time a player passes 250,000."""

from vukery import Mode, on

EXTRA_BALL_SCORE = 250_000


class ScoreLevels(Mode):
    priority = 100
    start_on = "ball_started"

    @on.event("player_score")
    def check(self, **_):
        if self.player.score_level == 0 and self.player.score >= EXTRA_BALL_SCORE:
            self.player.score_level = 1
            self.player.extra_balls += 1   # base calls it out (modes/base/shoot_again.py)
            self.machine.coils["c_knocker"].pulse()
