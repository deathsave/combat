"""The missile launch (hole score)."""

import pytest
from playing import OFF, high_scores_out_of_reach, lose_ball
from vukery.testing import expect


def describe_hole_score():  # MPF: missile launch
    def it_advances_on_the_inlanes_and_the_advance_target(game):
        game.start_game()
        game.switch(
            "s_rollover_advance_hole_1",
            "s_rollover_advance_hole_2",
            "s_stationary_advance_hole_score",
        )
        expect(game.player.hole_score_count).to_equal(3)

    def it_advances_every_five_spins(game):
        game.start_game()
        game.switch("s_spinner", times=9)
        expect(game.player.hole_score_count).to_equal(1)
        game.switch("s_spinner")
        expect(game.player.hole_score_count).to_equal(2)

    def it_stops_at_ten(game):
        game.start_game()
        game.switch("s_rollover_advance_hole_1", times=12)
        expect(game.player.hole_score_count).to_equal(10)

    def it_lights_a_lane_per_advance(game):
        game.start_game()
        game.switch("s_rollover_advance_hole_1", times=4)
        expect(game.lights("l_hole_score_lane_1")).to_have_color((0x56, 0xA2, 0x0A))
        expect(game.lights("l_hole_score_lane_4")).to_have_color((0xFF, 0x69, 0xB4))
        expect(game.lights("l_hole_score_lane_5")).to_have_color(OFF)

    @pytest.mark.parametrize(
        ("advances", "points"),
        [(0, 50), (3, 50), (4, 500), (7, 5000), (10, 50000)],
    )
    def it_collects_in_the_missile_saucer(game, advances, points):
        game.start_game()
        game.switch("s_stationary_advance_hole_score", times=advances)  # 100 each from base
        game.switch("s_kicker_missile")
        expect(game.player.score).to_equal(advances * 100 + points)

    @pytest.mark.parametrize("advances", [7, 10])
    def it_flies_the_missile_over_the_score_for_a_big_one(game, advances):
        high_scores_out_of_reach(game)
        game.start_game()
        game.switch("s_rollover_advance_hole_1", times=advances)
        game.switch("s_kicker_missile")
        expect(game.scene()).to_equal("missile_away")
        expect(game.images()).to_contain("missile")

        game.advance(2)
        expect(game.scene()).to_equal("score")

    def it_stays_on_the_ground_for_a_small_one(game):
        game.start_game()
        game.switch("s_kicker_missile")
        expect(game.scene()).to_equal("score")

    def it_starts_over_after_collecting(game):
        game.start_game()
        game.switch("s_rollover_advance_hole_1", times=5)
        game.switch("s_kicker_missile")
        expect(game.player.hole_score_count).to_equal(0)
        expect(game.lights("l_hole_score_lane_1")).to_have_color(OFF)

    def it_starts_over_every_ball(game):
        game.start_game()
        game.switch("s_rollover_advance_hole_1", times=5)
        lose_ball(game)
        expect(game.player.hole_score_count).to_equal(0)
