"""Game over: every player's score, and the high scores scrolling by, before the game ends.

MPF: the game_over mode, started by a queue_relay_player on game_ending that
held the game's end until stop_game_over. Here use_wait_queue does that. It
ends after 46 seconds, or when start is pressed.
"""

from vukery import Mode, on

from .scenes import SCROLL_SECONDS, SCROLLS

GAME_OVER_SECONDS = 46   # MPF: the game_over timer, from 0 to 46


class GameOver(Mode):
    priority = 10                                  # as attract; high score (500) shows over it
    start_on = ("game_ending", "start_game_over")  # start_game_over: the o key, for trying it
    use_wait_queue = True                          # the game ends when this mode stops
    game_mode = False
    stop_on_ball_end = False
    scenes = SCROLLS

    def mode_start(self, **_):
        self.delay("over", GAME_OVER_SECONDS, self.stop)
        self.scroll(0)

    def scroll(self, index):
        """Each scroll in turn (MPF: high_scores_scroll_dmd, once through)."""
        if index > 0:
            self.remove_scene(SCROLLS[index - 1])

        if index < len(SCROLLS):
            self.show_scene(SCROLLS[index])
            self.delay("scroll", SCROLL_SECONDS, lambda: self.scroll(index + 1))

    @on.switch("s_start")
    def skip(self):
        self.stop()
