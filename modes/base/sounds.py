"""Base's sounds: the music for each ball, a sound for every target, and the ball's callouts.

MPF: modes/base/config/sound_player.yaml. The sounds and pools themselves are
in config/sounds.yaml.
"""

from vukery import Music, on

MUSIC_START = {1: 0, 2: 50, 3: 160}   # seconds into base_bgm, by ball (MPF: start_at)


class BaseSounds:
    """Mixed into Base, so these handlers run while it does."""

    # multiball's music takes over, and this one comes back 16 seconds in
    music = Music(
        "base_bgm",
        start_at=lambda mode: MUSIC_START.get(mode.player.ball, 0),
        resume_at=16,
    )

    # a sound for every target
    sounds = {
        "s_kicker_gun": "gun_explosion_sfx",
        "s_bumper_1": "bullet_ping_pool",
        "s_bumper_2": "bullet_ping_pool",
        "s_bumper_3": "bullet_ping_pool",
        "s_spinner": "shot_and_ping_pool",
        # MPF named s_rollover_advance_hole_score_1 and _2 here, which aren't COMBAT's
        # switches, so these two never played there (MIGRATION.md)
        "s_rollover_advance_hole_1": "gun_shot_distant_sfx",
        "s_rollover_advance_hole_2": "gun_shot_distant_sfx",
        "s_stationary_advance_hole_score": "gun_shot_distant_sfx",
        "s_stationary_advance_bonus": "machine_gun_pool",
        "s_slingshot_1": "explosion_pool",
        "s_slingshot_2": "explosion_pool",
        "s_rollover_bonus_ball_1": "explosion_pool",
        "s_rollover_bonus_ball_2": "explosion_pool",
        "s_stationary_thousand": "explosion_pool",
        "s_stationary_special": "explosion_pool",
        "s_drop_target_behind": "explosion_pool",
        "s_drop_target": lambda mode: None if mode.bank_settling else "explosion_pool",
    }

    def start_ambience(self):
        """The sea, under the music (multiball's too): it stops with the mode."""
        self.play_sound("base_ambience")

    @on.switch("s_shooter_lane", state="inactive")
    def first_shot(self):
        """Each player's first launch, once: a plunge that rolls back down the lane (or the lane
        switch bouncing) doesn't call it out again."""
        if self.player.launch_called_out:
            return

        self.player.launch_called_out = True
        self.play_sound("playfield_active_ball_1")

    @on.event("ball_will_end")
    def ball_ending(self):
        # 3 balls, or what the operator set in the maintenance mode (balls per game)
        last_ball = self.player.ball >= self.machine.game.balls_per_game
        shoots_again = self.player.extra_balls > 0
        game_ending = last_ball and not shoots_again

        self.play_sound("game_ending_pool" if game_ending else "ball_ending_pool")
