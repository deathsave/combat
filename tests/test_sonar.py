"""The sonar: one advance short of the full missile."""

from playing import OFF, lose_ball
from vukery.testing import expect

ONE_SHORT = 9
GREEN, YELLOW, SONAR = (0x56, 0xA2, 0x0A), (255, 255, 0), (0x32, 0xCD, 0x32)


def one_short(game):
    game.start_game()
    game.switch("s_rollover_advance_hole_1", times=ONE_SHORT)


def describe_sonar():
    def it_starts_one_advance_short_of_the_full_missile(game):
        game.start_game()
        game.switch("s_rollover_advance_hole_1", times=ONE_SHORT - 1)
        expect(game.mode("sonar")).to_be_stopped()

        game.switch("s_rollover_advance_hole_1")
        expect(game.mode("sonar")).to_be_running()

    def it_pings_every_ten_seconds_as_the_sweep_gets_to_the_saucer(game):
        one_short(game)
        expect(game).not_to_have_played("sonar_ping_sfx")

        game.advance(1.1)
        expect(game).to_have_played("sonar_ping_sfx", times=1)
        expect(game.lights("l_missile")).to_have_color(SONAR)

        game.advance(9.9)
        expect(game).to_have_played("sonar_ping_sfx", times=1)
        game.advance(0.1)
        expect(game).to_have_played("sonar_ping_sfx", times=2)

    def it_sweeps_up_the_nine_lit_inserts_from_the_bottom(game):
        one_short(game)
        expect(game.lights("l_hole_score_lane_1")).to_have_color(SONAR)
        expect(game.lights("l_hole_score_lane_2")).to_have_color(GREEN)    # not there yet

        game.advance(0.5)
        expect(game.lights("l_hole_score_lane_1")).to_have_color(GREEN)    # back as it was
        expect(game.lights("l_hole_score_lane_5")).to_have_color(SONAR)

        game.advance(0.5)
        expect(game.lights("l_hole_score_lane_9")).to_have_color(SONAR)
        expect(game.lights("l_hole_score_lane_10")).to_have_color(OFF)     # the one to go

        game.advance(1.5)
        expect(game.lights("l_hole_score_lane_9")).to_have_color(YELLOW)

    def it_shows_on_the_yellow_inserts_and_the_saucer(game):   # white didn't: no blue in them
        one_short(game)
        game.advance(0.9)
        expect(game.lights("l_hole_score_lane_8")).to_have_color(SONAR)

        game.advance(0.2)                                      # the ping
        expect(game.lights("l_missile")).to_have_color(SONAR)

        game.advance(1)
        expect(game.lights("l_missile").current_color()).not_to_equal(SONAR)  # glowing again

    def it_shows_the_radar_for_a_moment(game):
        one_short(game)
        expect(game.scene()).to_equal("radar")
        expect(game.screen()).to_contain("ONE MORE FOR 50,000")

        game.advance(3)
        expect(game.scene()).to_equal("score")

    def it_shows_the_radar_again_every_third_sweep(game):
        one_short(game)
        game.advance(10)
        expect(game.scene()).to_equal("score")          # the second sweep
        game.advance(10)
        expect(game.scene()).to_equal("score")          # the third
        game.advance(10)
        expect(game.scene()).to_equal("radar")          # the fourth

    def it_stops_once_the_missile_is_full(game):
        one_short(game)
        game.switch("s_rollover_advance_hole_1")
        expect(game.mode("sonar")).to_be_stopped()
        expect(game.lights("l_hole_score_lane_9")).to_have_color(YELLOW)

        game.advance(12)
        expect(game).not_to_have_played("sonar_ping_sfx")

    def it_stops_when_the_missile_is_collected(game):
        one_short(game)
        game.switch("s_kicker_missile")
        expect(game.mode("sonar")).to_be_stopped()

    def it_stops_with_the_ball(game):
        one_short(game)
        lose_ball(game)
        expect(game.mode("sonar")).to_be_stopped()
