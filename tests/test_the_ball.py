"""What happens to the ball: the kickers, the ball save, ball search and tilt."""

from playing import BADGES, OFF, lose_ball, plunged
from vukery.testing import expect


def describe_kickers():
    # MPF: missile_hold, release_one_events: 1s
    def it_kicks_the_missile_out_after_a_second(game):
        plunged(game)
        game.switch("s_kicker_missile")
        game.advance(0.9)
        expect(game.coils("c_kicker_missile")).not_to_have_pulsed()
        game.advance(0.2)
        expect(game.coils("c_kicker_missile")).to_have_pulsed(times=1)

    def it_kicks_a_ball_out_at_once_between_games(game):  # no hold outside a game
        game.switch("s_kicker_missile")
        expect(game.coils("c_kicker_missile")).to_have_pulsed(times=1)

    def it_kicks_the_gun_out_after_a_second(game):
        plunged(game)
        game.switch("s_kicker_gun")
        game.advance(1.1)
        expect(game.coils("c_kicker_gun")).to_have_pulsed(times=1)

    def it_kicks_the_gun_out_after_a_second_again_once_laser_bombs_is_over(game):
        plunged(game)
        game.switch("s_drop_target", times=5)
        game.switch("s_stationary_special")           # the torpedo: laser bombs is over
        game.switch("s_kicker_gun")
        game.advance(0.9)
        expect(game.coils("c_kicker_gun")).not_to_have_pulsed()
        game.advance(0.2)
        expect(game.coils("c_kicker_gun")).to_have_pulsed(times=1)


def describe_ball_save():  # MPF: ball_saves.yaml, and its tests/test_ball_saves.py
    def _in_play(game):
        plunged(game)                                      # the clock starts on the plunge
        game.switch("s_spinner")

    # the drop targets reset as the ball starts
    def it_doesnt_start_the_clock_before_the_plunge(game):
        game.start_game()
        game.switch("s_drop_target")                       # their switch flickers
        game.advance(20)
        game.settle()
        game.switch("s_shooter_lane", state="inactive")
        game.advance(5)
        game.drain()
        expect(game).to_have_played("ball_saved")

    def it_saves_a_ball_that_drains_within_twelve_seconds(game):
        _in_play(game)
        game.advance(11)                                    # inside the 2 s grace period
        game.drain()
        expect(game.player.ball).to_equal(1)
        expect(game).to_have_played("ball_saved")
        expect(game.scene()).to_equal("shoot_again")
        expect(game.screen()).to_contain("Torna in battaglia sailor!")         # over the score

    def it_saves_once_per_ball(game):
        _in_play(game)
        game.drain()
        game.advance(0.3)
        game.machine.set_switch("s_shooter_lane", 0)   # the saved ball, plunged
        game.advance()
        expect(game.scene()).to_equal("score")                                 # back in play
        game.drain()
        expect(game.player.ball).to_equal(2)

    def it_doesnt_save_a_ball_after_twelve_seconds(game):
        _in_play(game)
        game.advance(12.1)
        game.drain()
        expect(game.player.ball).to_equal(2)

    def it_blinks_the_shoot_again_light_faster_at_the_end_then_turns_it_off(game):
        _in_play(game)
        expect(game.lights("l_shoots_again")).to_have_color((255, 165, 0))      # orange
        game.advance(8.1)
        expect(game).to_have_posted("ball_save_default_hurry_up", times=1)
        game.advance(4)
        expect(game.lights("l_shoots_again")).to_have_color(OFF)


# MPF: playfields.yaml (15 s, 250 ms, 10 s), the devices' ball_search_order
def describe_ball_search():
    def _stuck(game):
        plunged(game)
        game.switch("s_spinner")                            # last seen here

    def it_waits_while_the_ball_is_in_the_shooter_lane(game):
        game.start_game()
        game.advance(60)
        expect(game).not_to_have_posted("ball_search_started")

    def it_fires_the_gun_then_the_missile_then_the_slings_and_bumpers(game):
        _stuck(game)
        def pulses():
            return [game.machine.coils[c].pulses for c in ("c_kicker_gun", "c_kicker_missile")]

        game.advance(14.9)
        expect(pulses()).to_equal([0, 0])
        game.advance(0.2)
        expect(pulses()).to_equal([1, 0])                    # order 1: the gun
        game.advance(0.25)
        expect(pulses()).to_equal([1, 1])                    # order 2: the missile
        game.advance(2)
        expect(game.machine.coils["c_slingshot_1"].pulses).to_be_greater_than(0)


    def it_leaves_the_full_trough_alone(game):
        _stuck(game)
        ejects = game.machine.coils["c_trough_eject"].pulses
        game.advance(130)
        # only the replacement ball
        expect(game.machine.coils["c_trough_eject"].pulses).to_equal(ejects + 1)

    def it_gives_up_with_a_new_ball_into_the_shooter_lane(game):
        _stuck(game)
        game.advance(130)
        expect(game).to_have_posted("ball_search_failed", times=1)
        expect(game.machine.switches["s_shooter_lane"].state).to_equal(1)
        expect(game.player.ball).to_equal(1)


def describe_tilt():  # vukery's built-in, with COMBAT's settings (MPF: modes/tilt)
    def it_warns_in_italian_then_tilts(game):
        game.start_game()
        game.switch("s_tilt")   # the plumb bob (tagged tilt_warning)
        expect(game.screen()).to_equal(["Pericolo!"])
        game.advance(1)
        game.switch("s_tilt")
        expect(game.screen()).to_equal(["Attenzione,", "pericolo!"])
        game.advance(1)
        game.switch("s_tilt")
        expect(game.screen()).to_equal(["TILT"])
        expect(game.game.is_tilted).to_be_true()

    def it_lets_a_nudge_swing_the_bob_without_two_warnings(game):
        game.start_game()
        game.switch("s_tilt")
        game.advance(0.4)                                       # within COMBAT's 500 ms
        game.switch("s_tilt")
        expect(game.player.tilt_warnings).to_equal(1)

    def it_waits_for_the_ball_and_the_bob_before_the_next_ball(game):
        game.start_game()
        game.switch("s_tilt", times=3, every=1)
        lose_ball(game)
        expect(game.player.ball).to_equal(1)
        game.advance(5)
        expect(game.player.ball).to_equal(2)
        expect(game.screen()[1:]).to_equal(
            ["Marinaio 1 Avanti", "Boccia: 2", *BADGES, "00", "", "", ""],
        )
