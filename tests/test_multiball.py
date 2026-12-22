"""Multiball."""

from playing import lose_ball, plunged
from vukery.testing import expect


def describe_multiball():  # MPF: the multiball mode, bombs_dropped's gun_multi ball hold
    def _locked(game):
        """Laser bombs, then the ball goes in the gun: locked for multiball."""
        plunged(game)
        game.switch("s_drop_target", times=5)
        game.switch("s_kicker_gun")

    def _second_ball(game):
        game.settle()                                      # ball 2 waits in the shooter lane
        game.switch("s_shooter_lane", state="inactive")
        game.switch("s_rollover_top_1")                    # a playfield switch: the gun lets go

    def it_starts_when_the_gun_locks_the_ball_during_laser_bombs(game):
        _locked(game)
        expect(game.mode("multiball")).to_be_running()
        expect(game.game.balls_in_play).to_equal(2)
        expect(game).to_have_posted("multiball_multi_bombs_started")
        expect(game.coils("c_kicker_gun")).not_to_have_pulsed()        # held

    def it_lets_the_locked_ball_go_once_the_second_is_in_play(game):
        _locked(game)
        _second_ball(game)
        expect(game.coils("c_kicker_gun")).to_have_pulsed(times=1)
        expect(game.mode("bombs_dropped")).to_be_stopped()   # no extra balls during multiball

    def it_kicks_a_ball_out_of_the_gun_during_it(game):
        _locked(game)
        _second_ball(game)
        game.advance(2)
        game.switch("s_kicker_gun")                   # either ball, back in the gun
        game.advance(1.1)
        expect(game.coils("c_kicker_gun")).to_have_pulsed(times=2)

    def it_scores_ten_times_as_much_and_keeps_its_own_score(game):
        _locked(game)
        _second_ball(game)
        score = game.player.score
        game.switch("s_bumper_1")
        expect(game.player.score - score).to_equal(1000)            # 100 in base
        expect(game.player.multiball_score).to_equal(1000)

    def it_plays_its_music_instead_of_base(game):
        _locked(game)
        expect(game).to_have_played("multiball_sfx")
        expect(game).to_have_played("multiball_bgm")

    def it_ends_when_a_ball_drains(game):
        _locked(game)
        _second_ball(game)
        game.advance(2)
        lose_ball(game)
        expect(game).to_have_posted("multiball_multi_bombs_ended")
        expect(game.mode("multiball")).to_be_stopped()
        expect(game.player.ball).to_equal(1)                       # one ball still in play
        expect(game.game.balls_in_play).to_equal(1)

    def it_doesnt_lock_without_laser_bombs(game):                  # the gun hold kicks it out
        plunged(game)
        game.switch("s_kicker_gun")
        game.advance(1.1)
        expect(game.mode("multiball")).to_be_stopped()
        expect(game.coils("c_kicker_gun")).to_have_pulsed(times=1)
