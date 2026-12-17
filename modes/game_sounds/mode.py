"""Sounds for the whole game, not one mode's: a game starting, a second player, the missile kicker,
an extra ball (whoever awarded it: a replay, the bonus ball, or laser bombs' special) and a replay's
knock, even in the end-of-ball bonus, and the multiball music while high scores are entered (game
over plays its own song after).

MPF: config/common/sound_player.yaml. Always running, like MPF's machine-wide
sound_player.
"""

from vukery import Mode, on


class GameSounds(Mode):
    priority = 10
    start_on = "reset_complete"
    game_mode = False
    entering = False   # someone's entering a high score

    @on.event("mode_game_started")
    def game_started(self):
        self.play_sound("gun_explosion_sfx")

    @on.event("player_added")
    def second_player(self, number):
        if number == 2:   # MPF: multiplayer_game
            self.play_sound("bullet_ping_pool")

    @on.event("player_extra_balls")
    def extra_ball(self, change):
        if change > 0:
            self.play_sound("missile_advance_3_sfx")   # MPF: on extra_ball_awarded
            self.play_sound("extra_ball")              # the callout

    @on.event("replay_awarded")
    def knock(self):
        self.machine.coils["c_knocker"].pulse()

    @on.event("high_score_enter_initials")
    def high_score_music(self):
        if not self.entering:   # once, however many players enter initials
            self.entering = True
            self.play_sound("multiball_bgm")

    @on.event("high_score_complete")
    def high_score_music_over(self):
        if self.entering:
            self.entering = False
            self.stop_sound("multiball_bgm")

    @on.switch("s_kicker_missile")
    def missile_collect(self):   # MPF: balldevice_bd_missile_ball_entered
        self.play_sound("missile_collect_sfx")
