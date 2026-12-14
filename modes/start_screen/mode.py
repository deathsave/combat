"""Between games: the title, the scores to beat and the last game's on the backbox display, MPF's
attract light shows, and flash score's bumper chase."""

from vukery import Mode

from ..shared.shows import bumper_chase
from .scenes import title
from .shows import explosion_sweep, lane_sweep, rollover_swap, target_triplet


class StartScreen(Mode):
    priority = 10
    start_on = ("reset_complete", "game_ended")  # at power-on, and after every game
    stop_on = "game_start"
    game_mode = False           # runs outside games

    scenes = (title,)

    def mode_start(self):
        self.show_scene(title)
        for show in (lane_sweep, explosion_sweep, target_triplet, rollover_swap, bumper_chase):
            self.play_show(show)
        self.play_sound("attract_bgm")

    def mode_stop(self):
        # MPF stopped it outright; it would otherwise play to its end
        self.stop_sound("attract_bgm")
