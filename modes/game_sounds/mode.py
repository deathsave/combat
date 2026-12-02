"""Sounds for the whole game, not one mode's: a game starting, a second player, the missile kicker,
and the multiball music while high scores are entered (game over plays its own song after).

MPF: config/common/sound_player.yaml. Always running, like MPF's machine-wide
sound_player.
"""

from vukery import Mode, on


class GameSounds(Mode):
    priority = 10
    start_on = "reset_complete"
    game_mode = False
    stop_on_ball_end = False
    entering = False   # someone's entering a high score

    @on.event("mode_game_started")
    def game_started(self, **_):
        self.play_sound("gun_explosion_sfx")

    @on.event("player_added")
    def second_player(self, number, **_):
        if number == 2:   # MPF: multiplayer_game
            self.play_sound("bullet_ping_pool")

    @on.event("high_score_enter_initials")
    def high_score_music(self, **_):
        if not self.entering:   # once, however many players enter initials
            self.entering = True
            self.play_sound("multiball_bgm")

    @on.event("high_score_complete")
    def high_score_music_over(self, **_):
        if self.entering:
            self.entering = False
            self.stop_sound("multiball_bgm")

    @on.switch("s_kicker_missile")
    def missile_collect(self):   # MPF: balldevice_bd_missile_ball_entered
        self.play_sound("missile_collect_sfx")
