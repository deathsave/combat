"""Sounds for the whole game, not one mode's: a game starting, a second player, the missile kicker,
and the high score music, which plays from high score to the end of game over.

MPF: config/common/sound_player.yaml. Always running, like MPF's machine-wide
sound_player.
"""

from vukery import Mode, on


class GameSounds(Mode):
    priority = 10
    start_on = "reset_complete"
    game_mode = False
    stop_on_ball_end = False

    @on.event("mode_game_started")
    def game_started(self, **_):
        self.play_sound("gun_explosion_sfx")

    @on.event("player_added")
    def second_player(self, number, **_):
        if number == 2:   # MPF: multiplayer_game
            self.play_sound("bullet_ping_pool")

    @on.event("mode_high_score_started")
    def high_score_music(self, **_):
        self.play_sound("high_score_bgm")   # MPF: carried on through game over

    @on.event("mode_game_over_stopped")
    def high_score_music_over(self, **_):
        self.stop_sound("high_score_bgm")

    @on.switch("s_kicker_missile")
    def missile_collect(self):   # MPF: balldevice_bd_missile_ball_entered
        self.play_sound("missile_collect_sfx")
