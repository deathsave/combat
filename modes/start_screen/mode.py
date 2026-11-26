"""Between games: the title and "PRESS START" on the backbox display."""

from vukery import Mode

from .scenes import title


class StartScreen(Mode):
    priority = 10
    start_on = ("reset_complete", "game_ended")  # at power-on, and after every game
    stop_on = "game_start"
    game_mode = False           # runs outside games
    stop_on_ball_end = False

    scenes = (title,)

    def mode_start(self, **_):
        self.show_scene(title)
