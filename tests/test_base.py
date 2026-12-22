"""A game starting, base's scores and progress slides, the badges and the bumpers' rings."""

import pytest
from playing import BADGES, BLUE, WHITE, color, lose_ball, plunged
from vukery.testing import expect


def describe_starting_a_game():
    def it_serves_a_ball_and_shows_the_score(game):
        game.start_game()
        expect(game.machine.trough().balls).to_equal(1)
        expect(game.screen()).to_equal(
            ["00", "Marinaio 1 Avanti", "Boccia: 1", *BADGES, "00", "", "", ""],
        )

    def it_puts_the_ball_in_the_shooter_lane(game):  # MPF: bd_trough ejects to bd_shooter_lane
        game.start_game()
        expect(game.machine.switches["s_shooter_lane"].state).to_equal(1)

    def it_resets_the_drop_targets(game):
        game.start_game()
        expect(game.coils("c_drop_target")).to_have_pulsed(times=1)

    def it_pulses_the_missile_light_from_red_to_yellow(game):
        game.start_game()
        first = color(game, "l_missile")
        game.advance(0.15)
        expect(first[0]).to_equal(255)
        expect(color(game, "l_missile")).not_to_equal(first)

    def it_turns_on_the_slingshots_bumpers_and_drop_target_reset(game):
        game.start_game()
        autofire = [r for r in game.machine.platform.rules.values() if r == "pulse_on_hit"]
        expect(len(autofire)).to_equal(6)

    def it_turns_on_both_dual_wound_flippers_with_eos(game):  # MPF: flippers.yaml
        game.start_game()
        rules = sorted(game.machine.platform.rules.values())
        # the main coils, cut by EOS
        expect(rules.count("pulse_on_hit_and_release_and_disable")).to_equal(2)
        expect(rules.count("pulse_on_hit_and_enable_and_release")).to_equal(2)    # hold coils

    def it_drives_the_hold_coil_while_the_button_is_held_and_the_main_until_eos(game):
        game.start_game()
        flipper = game.machine.flippers["left_flipper"]
        game.machine.set_switch("s_flipper_1", 1)
        game.advance()
        expect(flipper.driven()).to_equal({"c_flipper_main_1", "c_flipper_hold_1"})
        game.machine.set_switch("s_flipper_1_eos", 1)
        game.advance()
        expect(flipper.driven()).to_equal({"c_flipper_hold_1"})

    def it_takes_up_to_four_players(game):
        game.start_game(players=4)
        game.switch("s_start")
        expect(len(game.game.players)).to_equal(4)

    def it_pings_as_a_second_player_joins(game):
        game.start_game()
        expect(game).not_to_have_played("bullet_ping_pool")
        game.switch("s_start")
        expect(game).to_have_played("bullet_ping_pool", times=1)

    def it_shows_each_players_score_in_a_corner(game):  # MPF: p1_score to p4_score
        game.start_game(players=2)
        game.switch("s_kicker_gun")   # 5,000 for player 1
        game.advance(2.1)              # the bonus multiplier's slide goes
        expect(game.screen()[11:]).to_equal(["5,000", "00", "", ""])   # after the badges


def describe_base_scoring():
    @pytest.mark.parametrize(("switch", "points"), [
        ("s_bumper_1", 100),
        ("s_slingshot_1", 10),
        ("s_spinner", 100),
        ("s_rollover_top_5", 500),
        ("s_rollover_bonus_ball_1", 1000),
        ("s_rollover_advance_hole_2", 1000),
        ("s_stationary_thousand", 1000),
        ("s_stationary_special", 500),
        ("s_drop_target", 1000),
        ("s_drop_target_behind", 500),
        ("s_stationary_advance_bonus", 100),
        ("s_stationary_advance_hole_score", 100),
        ("s_kicker_gun", 5000),
    ])
    def it_scores_each_switch(game, switch, points):
        game.start_game()
        game.switch(switch)
        expect(game.player.score).to_equal(points)

    def it_doesnt_score_in_attract(game):
        game.switch("s_bumper_1")
        expect(game.game).to_equal(None)


def describe_bumper_lights():
    def it_flashes_the_bumpers_ring_then_goes_around_once(game):
        game.start_game()
        game.switch("s_bumper_2")
        ring = game.machine.light_groups["bumper2_ring"]
        expect({light.current_color() for light in ring}).to_equal({WHITE})

        game.advance(0.12 + 0.58)                         # on row 15
        expect(game.lights("l_bumper2_15")).to_have_color(BLUE)
        expect(game.lights("l_bumper2_1")).to_have_color((0, 0, 0))
        game.advance(1)
        expect({light.current_color() for light in ring}).to_equal({(0, 0, 0)})

    def it_leaves_the_other_bumpers_alone(game):
        game.start_game()
        game.switch("s_bumper_2")
        expect(game.lights("l_bumper1_1")).to_have_color((0, 0, 0))
        expect(game.lights("l_bumper3_1")).to_have_color((0, 0, 0))

    def it_starts_over_when_its_hit_again(game):
        game.start_game()
        game.switch("s_bumper_1")
        game.advance(0.5)
        game.switch("s_bumper_1")
        expect(game.lights("l_bumper1_20")).to_have_color(WHITE)

    def it_shows_over_flash_score_which_carries_on(game):
        game.start_game()
        game.switch("s_kicker_gun")
        game.advance(1)
        game.switch("s_bumper_3")
        expect(game.lights("l_bumper3_1")).to_have_color(WHITE)
        game.advance(1.5)                                 # 2.5 s in: ring 3's turn to chase
        expect(game.lights("l_bumper3_15")).to_have_color(BLUE)


def describe_badges():   # new: the features running, along the top of the score
    def _badge(game, feature, plate="steady", part="color"):
        return game.display.values["base"][f"badge_{feature}_{plate}_{part}"]

    def it_starts_each_ball_with_every_badge_dark(game):
        plunged(game)
        for feature in ("flash_score", "laser_bombs", "multiball", "bonus_x10"):
            expect(_badge(game, feature)).to_equal("232b5e")

    def it_flashes_flash_score_white_and_blue_and_says_to_hit_the_pops(game):
        plunged(game)
        expect(_badge(game, "flash_score", part="label")).to_equal("FLASH SCORE")
        game.switch("s_kicker_missile")   # starts flash score

        expect(_badge(game, "flash_score", part="label")).to_equal("HIT THE POPS")
        expect(_badge(game, "flash_score", "steady")).to_equal("f4ecd8")
        expect(_badge(game, "flash_score", "flash")).to_equal("2c4a9e")

    def it_lights_laser_bombs_while_it_runs(game):
        plunged(game)
        game.switch("s_drop_target_reset")
        expect(_badge(game, "laser_bombs")).to_equal("c9402f")

        game.switch("s_stationary_special")   # ends laser bombs
        expect(_badge(game, "laser_bombs")).to_equal("232b5e")

    def it_letters_a_lit_badge_to_read_on_its_color(game):
        plunged(game)
        game.switch("s_kicker_gun")                        # gold: ink
        game.advance(2)                                    # it kicks the ball back out
        game.switch("s_drop_target_reset")                 # red: old white letters
        expect(_badge(game, "laser_bombs", part="text")).to_equal("f4ecd8")
        expect(_badge(game, "bonus_x10", part="text")).to_equal("16162a")

    def it_lights_the_bonus_multiplier_for_the_rest_of_the_ball(game):
        plunged(game)
        game.switch("s_kicker_gun")
        expect(_badge(game, "bonus_x10")).to_equal("e9b23c")

        game.advance(5)   # the gun kicks the ball back out
        lose_ball(game)
        expect(_badge(game, "bonus_x10")).to_equal("232b5e")


def describe_progress_slides():   # new: what builds up shows how far, after each hit
    def _caption(game, mode):
        return game.display.values[mode]["progress_caption"]

    def it_shows_the_explosion_bonus_after_an_advance_then_the_score_again(game):
        plunged(game)
        game.switch("s_stationary_advance_bonus")
        expect(game.scene()).to_equal("explosion_progress")
        expect(_caption(game, "explosion_bonus")).to_equal("BONUS 1,000")

        game.advance(2.1)
        expect(game.scene()).to_equal("score")

    def it_keeps_it_up_while_the_hits_keep_coming(game):
        plunged(game)
        game.switch("s_stationary_advance_bonus")
        game.advance(1.5)
        game.switch("s_stationary_advance_bonus")
        game.advance(1.5)
        expect(game.scene()).to_equal("explosion_progress")
        expect(_caption(game, "explosion_bonus")).to_equal("BONUS 2,000")

    def it_shows_the_missile_lanes_and_what_the_saucer_pays(game):
        plunged(game)
        game.switch("s_rollover_advance_hole_1", times=4)
        expect(game.scene()).to_equal("missile_progress")
        expect(_caption(game, "hole_score")).to_equal("COLLECT 500")

    def it_spells_bombs_as_the_drop_targets_go_down(game):
        plunged(game)
        game.switch("s_drop_target", times=2)
        expect(game.scene()).to_equal("bombs_progress")
        expect(_caption(game, "base")).to_equal("3 TO GO")
