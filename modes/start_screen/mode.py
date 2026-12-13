"""Between games: the title, the scores to beat and the last game's on the backbox display, MPF's
attract light shows (the YAML files in this folder), and flash score's bumper chase."""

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
        shows = (
            "hole_score_lane_sweep",
            "explosion_sweep",
            "target_triplet",
            "rollover_top_swap",
            "flash_score.bumper_chase",   # another mode's show, by its full name
        )

        self.show_scene(title)
        for show in shows:
            self.play_show(show)   # they loop until the mode stops
        self.play_sound("attract_bgm")

    def mode_stop(self, **_):
        # MPF stopped it outright; it would otherwise play to its end
        self.stop_sound("attract_bgm")
