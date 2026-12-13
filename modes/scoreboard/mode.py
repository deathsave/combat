"""The scoreboard: what the last game scored, and the best score of the day, for the start screen.

It runs all the time, since a game's scores are final as it ends and the day turns over whether
or not anyone's playing. Both are kept in machine variables, so they survive a restart. A day is
the computer's, from midnight to midnight.

Scenes read {scoreboard.score1} to {scoreboard.score4} (empty for a player who wasn't in the
game) and {scoreboard.best}.
"""

from datetime import date

from vukery import Mode, on

PLAYERS = (1, 2, 3, 4)
CHECK_EVERY = 60          # seconds: is it tomorrow yet?

# its machine variables
LAST, BEST, DAY = "last_scores", "best_today", "best_today_date"


class Scoreboard(Mode):
    start_on = "reset_complete"
    game_mode = False         # between games too
    stop_on_ball_end = False

    def mode_start(self, **_):
        self.show_last()
        self.check_the_day()

    @on.event("game_will_end")   # after the last ball's bonus
    def game_over(self, **_):
        scores = [player.score for player in self.machine.game.players]
        best = max(self.best(), *scores)

        self.machine.variables.set(LAST, scores, persist=True)
        self.machine.variables.set(BEST, best, persist=True)
        self.machine.variables.set(DAY, date.today().isoformat(), persist=True)
        self.show_last()
        self.show_best()

    def best(self):
        """Today's best: 0 until a game ends."""
        if self.machine.variables.get(DAY) != date.today().isoformat():
            return 0
        return self.machine.variables.get(BEST, 0)

    def show_last(self):
        scores = self.machine.variables.get(LAST) or []
        values = {f"score{number}": "" for number in PLAYERS}
        for number, score in enumerate(scores, start=1):
            values[f"score{number}"] = f"{score:02,}"

        self.publish(**values)

    def show_best(self):
        self.publish(best=f"{self.best():02,}")

    def check_the_day(self):
        self.show_best()
        self.delay("day", CHECK_EVERY, self.check_the_day)
