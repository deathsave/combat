"""Between games: the title and "PRESS START" on the backbox display."""

from vukery import Mode

from .slides import SLIDES


class StartScreen(Mode):
    priority = 10
    start_on = ("reset_complete", "game_ended")  # at power-on, and after every game
    stop_on = "game_start"
    game_mode = False           # runs outside games
    stop_on_ball_end = False

    slides = SLIDES

    def mode_start(self, **_):
        self.show_slide("title")
