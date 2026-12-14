"""Base's sounds: the music for each ball, a sound for every target, and the ball's callouts.

MPF: modes/base/config/sound_player.yaml. The sounds and pools themselves are
in config/sounds.yaml.
"""

from vukery import on

MUSIC_START = {1: 0, 2: 50, 3: 160}   # seconds into base_bgm, by ball (MPF: start_at)


class BaseSounds:
    """Mixed into Base, so these handlers run while it does."""

    def start_music(self):
        """The ball's music, with the sea under it (multiball too); both stop with the mode."""
        self.play_sound("base_ambience")
        self.play_sound("base_bgm", start_at=MUSIC_START.get(self.player.ball, 0))

    @on.event("mode_multiball_started")
    def multiball_music(self, **_):
        self.stop_sound("base_bgm")                  # multiball plays its own

    @on.event("mode_multiball_stopped")
    def music_after_multiball(self, **_):
        self.play_sound("base_bgm", start_at=16)

    @on.switch("s_kicker_gun")
    def gun_explosion(self):
        self.play_sound("gun_explosion_sfx")

    @on.switch("s_bumper_1")
    @on.switch("s_bumper_2")
    @on.switch("s_bumper_3")
    def bullet_ping(self):
        self.play_sound("bullet_ping_pool")

    @on.switch("s_spinner")
    def shot_and_ping(self):
        self.play_sound("shot_and_ping_pool")

    # MPF named s_rollover_advance_hole_score_1 and _2 here, which aren't COMBAT's
    # switches, so these two never played there (MIGRATION.md)
    @on.switch("s_rollover_advance_hole_1")
    @on.switch("s_rollover_advance_hole_2")
    @on.switch("s_stationary_advance_hole_score")
    def distant_gun_shot(self):
        self.play_sound("gun_shot_distant_sfx")

    @on.switch("s_stationary_advance_bonus")
    def machine_gun(self):
        self.play_sound("machine_gun_pool")

    @on.switch("s_slingshot_1")
    @on.switch("s_slingshot_2")
    @on.switch("s_rollover_bonus_ball_1")
    @on.switch("s_rollover_bonus_ball_2")
    @on.switch("s_stationary_thousand")
    @on.switch("s_stationary_special")
    @on.switch("s_drop_target_behind")
    def explosion(self):
        self.play_sound("explosion_pool")

    @on.switch("s_drop_target")
    def bomb_explosion(self):
        if not self.bank_settling:     # base's
            self.play_sound("explosion_pool")

    @on.switch("s_shooter_lane", state="inactive")
    def first_shot(self):
        """Each player's first launch, once: a plunge that rolls back down the lane (or the lane
        switch bouncing) doesn't call it out again."""
        if self.player.get("launch_called_out", False):
            return

        self.player.launch_called_out = True
        self.play_sound("playfield_active_ball_1")

    @on.event("ball_will_end")
    def ball_ending(self, **_):
        # 3 balls, or what the operator set in the maintenance mode (balls per game)
        last_ball = self.player.ball >= self.machine.game.balls_per_game
        shoots_again = self.player.extra_balls > 0
        game_ending = last_ball and not shoots_again

        self.play_sound("game_ending_pool" if game_ending else "ball_ending_pool")
