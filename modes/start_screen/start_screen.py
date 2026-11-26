"""Between games: the title and "PRESS START" on the backbox display."""

from vukery import Mode
from vukery.media.slides import Slide, Text


class StartScreen(Mode):
    priority = 10
    start_on = ("reset_complete", "game_ended")  # at power-on, and after every game
    stop_on = "game_start"
    game_mode = False           # runs outside games
    stop_on_ball_end = False

    slides = {
        "title": Slide(
            Text("COMBAT!", y=0.62, size=0.38, color="ffcc00"),
            Text("PRESS START", y=0.2, size=0.12),
        ),
    }

    def mode_start(self, **_):
        self.show_slide("title")
