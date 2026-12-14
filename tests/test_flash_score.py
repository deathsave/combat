"""Flash score."""

import pytest
from playing import BLUE, OFF, WHITE, lose_ball, plunged
from vukery.testing import expect


def describe_flash_score():  # MPF: flash_score
    def it_starts_when_the_gun_or_missile_kicker_is_hit(game):
        game.start_game()
        game.switch("s_kicker_missile")
        expect(game.mode("flash_score")).to_be_running()

    def it_makes_bumpers_and_the_spinner_score_1000_instead_of_100(game):
        game.start_game()
        game.switch("s_kicker_gun")  # 5,000 from base
        game.switch("s_bumper_2", "s_spinner")
        expect(game.player.score).to_equal(5000 + 2000)

    def it_lights_the_spinner_while_it_runs(game):
        game.start_game()
        game.switch("s_kicker_gun")
        expect(game.lights("l_spinner")).to_have_color((255, 255, 255))

    def it_chases_one_bumper_ring_while_the_others_blink_in_turn(game):
        game.start_game()
        game.switch("s_kicker_gun")
        expect(game.lights("l_bumper1_1")).to_have_color(WHITE)  # flash_start strobes them first
        game.advance(0.58)                                    # 4 strobes of 0.14 s: over
        # the chase ran under it: rows are 0.04 s, so it's on row 15 of ring 1
        expect(game.lights("l_bumper1_15")).to_have_color(BLUE)
        game.advance(0.96)
        expect(game.lights("l_bumper2_15")).to_have_color(BLUE)           # then ring 2 chases
        game.advance(0.96)
        expect(game.lights("l_bumper3_15")).to_have_color(BLUE)           # then ring 3
        game.advance(0.96)
        expect(game.lights("l_bumper1_15")).to_have_color(BLUE)           # and round again
        game.advance(15)
        expect(game.lights("l_bumper1_1")).to_have_color(OFF)

    def it_ends_after_15_seconds(game):
        game.start_game()
        game.switch("s_kicker_gun")
        game.advance(15)
        expect(game.mode("flash_score")).to_be_stopped()
        expect(game.lights("l_spinner")).to_have_color(OFF)
        game.switch("s_bumper_1")
        expect(game.player.score).to_equal(5000 + 100)

    # the playfield: "BALL LEAVING HOLE SCORES FLASH SCORE ON BUMPERS", and the gun's
    @pytest.mark.parametrize("again", ["s_kicker_gun", "s_kicker_missile"])
    def it_starts_its_15_seconds_over_on_either_kicker(game, again):
        game.start_game()
        game.switch("s_kicker_missile")
        game.advance(13)
        game.switch(again)
        game.advance(14)
        expect(game.mode("flash_score")).to_be_running()
        game.advance(1)
        expect(game.mode("flash_score")).to_be_stopped()

    def it_ends_with_the_ball(game):
        plunged(game)
        game.switch("s_kicker_gun")
        game.advance(1.1)                                # the gun lets it go
        lose_ball(game)
        expect(game.mode("flash_score")).to_be_stopped()

    def it_leaves_the_spinner_lit_for_multiball(game):
        plunged(game)
        game.switch("s_drop_target", times=5)               # laser bombs: the gun locks the ball
        game.switch("s_kicker_gun")                         # multiball, and flash score
        game.advance(16)
        expect(game.mode("flash_score")).to_be_stopped()
        expect(game.mode("multiball")).to_be_running()
        expect(game.lights("l_spinner")).to_have_color(WHITE)
