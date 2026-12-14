"""COMBAT: the rules migrated so far, from attract to game over.

Specs are RSpec-style: describe_ blocks group them, it_ functions are the
specs. Run them with `uv run vuk you`.
"""

from pathlib import Path

import pytest
from vukery.testing import GameRig, expect

GAME = Path(__file__).parents[1]
# along the top of the score: each badge twice, a steady plate and one that flashes over it
LABELS = ("FLASH SCORE", "LASER BOMBS", "MULTIBALL", "BONUS X10")
BADGES = [label for label in LABELS for _ in (1, 2)]


@pytest.fixture
def game():
    rig = GameRig(GAME)
    yield rig
    rig.stop()


def _lose_ball(game):
    """The ball drains for good: the ball save (on for each ball until 12 s of play) has run out."""
    game.machine.ball_saves["default"].disable()
    game.drain()


def _plunged(game):
    """Start a game and shoot ball 1, so it's on the playfield (and can land in a kicker)."""
    game.start_game()
    game.settle()                                        # the shooter lane counts it first
    game.switch("s_shooter_lane", state="inactive")


def _color(game, light):
    return game.machine.lights[light].current_color()


def _pulses(game, coil):
    return game.machine.coils[coil].pulses


NAMES = ["Saved by Pinball Plaid", "& Death Save Pinball Cult"]


def _title(*last_game, best="00"):
    """The start screen's words: the scores to beat, then the last game's, a corner each."""
    corners = [*last_game, "", "", "", ""][:4]
    to_beat = ["REPLAY AT", "290,000", "TODAY'S BEST", best]
    return ["Zaccaria « Combat »", *to_beat, *NAMES, *corners]


OFF = (0, 0, 0)
WHITE = (255, 255, 255)
BLUE = (0, 41, 222)    # flash score's blue, 0029DE


def describe_combat():
    def describe_at_power_on():
        def it_shows_the_title_and_who_saved_it(game):  # MPF: the attract widgets
            expect(game.mode("attract")).to_be_running()
            expect(game.screen()).to_equal(_title())

        def it_scrolls_the_title_to_the_right(game):  # MPF: scroll_right, every 4 seconds
            x = game.display.texts("dmd")[0].x
            game.advance(1)
            expect(game.display.texts("dmd")[0].x).to_be_greater_than(x)

        def it_pulsates_who_saved_it(game):  # MPF: pulsate_slow
            game.advance(0.5)
            expect(game.screen()).to_equal([line for line in _title() if line not in NAMES])

        def it_has_two_balls_in_the_trough(game):
            expect(game.machine.trough().balls).to_equal(2)

        # start_screen/*.yaml, as MPF's attract mode did
        def it_plays_mpfs_attract_light_shows(game):
            expect(_color(game, "l_hole_score_lane_1")).to_equal((255, 0, 0))   # starts red
            expect(_color(game, "l_rollover_top_1")).to_equal((255, 128, 0))   # outer ones first
            expect(_color(game, "l_rollover_top_7")).to_equal((255, 128, 0))
            game.advance(0.3)
            expect(_color(game, "l_rollover_top_2")).to_equal((255, 128, 0))   # then they swap in
            expect(_color(game, "l_rollover_top_1")).to_equal(OFF)

        def it_chases_the_bumper_rings_in_turn(game):   # flash score's bumper_chase
            expect(_color(game, "l_bumper1_1")).to_equal(BLUE)
            expect(_color(game, "l_bumper1_2")).to_equal(OFF)
            game.advance(0.98)   # mid-row: a lap is 24 rows of 0.04 s
            expect(_color(game, "l_bumper2_1")).to_equal(BLUE)
            expect(_color(game, "l_bumper2_2")).to_equal(OFF)

        def it_stops_the_attract_shows_when_a_game_starts(game):
            game.start_game()
            # (1 is cluster bombs', lit as the ball starts)
            expect(_color(game, "l_rollover_top_2")).to_equal(OFF)
            expect(_color(game, "l_explosion_7")).to_equal(OFF)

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
            expect(_pulses(game, "c_drop_target")).to_equal(1)

        def it_pulses_the_missile_light_from_red_to_yellow(game):  # base/hole_score_collect.yaml
            game.start_game()
            first = _color(game, "l_missile")
            game.advance(0.15)
            expect(first[0]).to_equal(255)
            expect(_color(game, "l_missile")).not_to_equal(first)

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
            expect(_color(game, "l_bumper2_15")).to_equal(BLUE)
            expect(_color(game, "l_bumper2_1")).to_equal((0, 0, 0))
            game.advance(1)
            expect({light.current_color() for light in ring}).to_equal({(0, 0, 0)})

        def it_leaves_the_other_bumpers_alone(game):
            game.start_game()
            game.switch("s_bumper_2")
            expect(_color(game, "l_bumper1_1")).to_equal((0, 0, 0))
            expect(_color(game, "l_bumper3_1")).to_equal((0, 0, 0))

        def it_starts_over_when_its_hit_again(game):
            game.start_game()
            game.switch("s_bumper_1")
            game.advance(0.5)
            game.switch("s_bumper_1")
            expect(_color(game, "l_bumper1_20")).to_equal(WHITE)

        def it_shows_over_flash_score_which_carries_on(game):
            game.start_game()
            game.switch("s_kicker_gun")
            game.advance(1)
            game.switch("s_bumper_3")
            expect(_color(game, "l_bumper3_1")).to_equal(WHITE)
            game.advance(1.5)                                 # 2.5 s in: ring 3's turn to chase
            expect(_color(game, "l_bumper3_15")).to_equal(BLUE)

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
            expect(_color(game, "l_spinner")).to_equal((255, 255, 255))

        # flash_score/bumper_chase.yaml
        def it_chases_one_bumper_ring_while_the_others_blink_in_turn(game):
            game.start_game()
            game.switch("s_kicker_gun")
            expect(_color(game, "l_bumper1_1")).to_equal(WHITE)  # flash_start strobes them first
            game.advance(0.58)                                    # 4 strobes of 0.14 s: over
            # the chase ran under it: rows are 0.04 s, so it's on row 15 of ring 1
            expect(_color(game, "l_bumper1_15")).to_equal(BLUE)
            game.advance(0.96)
            expect(_color(game, "l_bumper2_15")).to_equal(BLUE)           # then ring 2 chases
            game.advance(0.96)
            expect(_color(game, "l_bumper3_15")).to_equal(BLUE)           # then ring 3
            game.advance(0.96)
            expect(_color(game, "l_bumper1_15")).to_equal(BLUE)           # and round again
            game.advance(15)
            expect(_color(game, "l_bumper1_1")).to_equal(OFF)

        def it_ends_after_15_seconds(game):
            game.start_game()
            game.switch("s_kicker_gun")
            game.advance(15)
            expect(game.mode("flash_score")).to_be_stopped()
            expect(_color(game, "l_spinner")).to_equal(OFF)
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
            _plunged(game)
            game.switch("s_kicker_gun")
            game.advance(1.1)                                # the gun lets it go
            _lose_ball(game)
            expect(game.mode("flash_score")).to_be_stopped()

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
            expect(_color(game, "l_hole_score_lane_1")).to_equal((0x56, 0xA2, 0x0A))
            expect(_color(game, "l_hole_score_lane_4")).to_equal((0xFF, 0x69, 0xB4))
            expect(_color(game, "l_hole_score_lane_5")).to_equal(OFF)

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
            expect(_color(game, "l_hole_score_lane_1")).to_equal(OFF)

        def it_starts_over_every_ball(game):
            game.start_game()
            game.switch("s_rollover_advance_hole_1", times=5)
            _lose_ball(game)
            expect(game.player.hole_score_count).to_equal(0)

    def describe_laser_guided_bombs():  # MPF: bombs_dropped
        def _drop_all(game):
            game.switch("s_drop_target", times=5)  # 5,000 from base

        def it_starts_when_all_five_drop_targets_are_down(game):
            game.start_game()
            game.switch("s_drop_target", times=4)
            expect(game.mode("bombs_dropped")).to_be_stopped()
            game.switch("s_drop_target")
            expect(game.mode("bombs_dropped")).to_be_running()

        def it_drops_a_stick_of_bombs_across_the_score_as_it_starts(game):
            game.start_game()
            game.switch("s_drop_target_reset")
            expect(game.scene()).to_equal("bombs_away")
            expect(game.images().count("bomb")).to_equal(5)

            game.advance(3)
            expect(game.scene()).to_equal("score")

        def it_starts_from_the_drop_target_reset_switch_too(game):
            game.start_game()
            game.switch("s_drop_target_reset")
            expect(game.mode("bombs_dropped")).to_be_running()

        def it_scores_10000_per_drop_target_instead_of_1000(game):
            game.start_game()
            _drop_all(game)
            game.switch("s_drop_target")
            expect(game.player.score).to_equal(5000 + 10000)

        def it_lights_the_special_red(game):
            game.start_game()
            _drop_all(game)
            expect(_color(game, "l_special")).to_equal((255, 0, 0))

        def it_scores_20000_for_the_torpedo_and_ends(game):
            game.start_game()
            _drop_all(game)
            game.switch("s_stationary_special")
            expect(game.player.score).to_equal(5000 + 20000)
            expect(game.mode("bombs_dropped")).to_be_stopped()
            expect(_color(game, "l_special")).to_equal(OFF)

        def it_resets_the_drop_targets_when_it_ends(game):
            game.start_game()
            _drop_all(game)
            game.switch("s_stationary_special")
            expect(_pulses(game, "c_drop_target")).to_equal(2)  # at ball start, and now

        def it_counts_the_five_drop_targets_again_after(game):
            game.start_game()
            _drop_all(game)
            game.switch("s_stationary_special")
            game.advance(0.5)                            # the bank's up again, and still
            game.switch("s_drop_target", times=5)
            expect(game.mode("bombs_dropped")).to_be_running()

        def it_takes_all_five_on_one_ball(game):
            game.start_game()
            game.switch("s_drop_target", times=4)
            _lose_ball(game)
            game.settle()
            expect(game.player.ball).to_equal(2)
            game.switch("s_drop_target", times=4)
            expect(game.mode("bombs_dropped")).to_be_stopped()
            game.switch("s_drop_target")
            expect(game.mode("bombs_dropped")).to_be_running()

        # raising the bank shakes its own switches
        def it_ignores_the_bank_being_raised_for_the_next_ball(game):
            game.start_game()
            game.switch("s_drop_target", times=3)
            coil = game.machine.coils["c_drop_target"].hw_driver
            shakes = []

            def shake(_driver):
                shakes.append(game.player.ball)
                for switch in ("s_drop_target", "s_drop_target_reset"):
                    game.machine.clock.call_later(0.1, game.machine.set_switch, switch, 1)
                    game.machine.clock.call_later(0.2, game.machine.set_switch, switch, 0)

            game.machine.platform.on_driver_fired(coil, shake)
            score = game.player.score
            _lose_ball(game)
            for _ in range(10):
                game.advance(0.1)
                expect(game.scene()).not_to_equal("bombs_progress")
                expect(game.scene()).not_to_equal("bombs_away")
            expect(shakes).to_contain(2)
            expect(game.player.score).to_equal(score)
            expect(game.mode("bombs_dropped")).to_be_stopped()

        # Zaccaria's instruction card: the red target, lit, gives a bonus ball
        def it_awards_a_bonus_ball_for_the_first_torpedo_of_the_game(game):
            game.start_game()
            for _ in range(2):
                _drop_all(game)
                game.switch("s_stationary_special")
            expect(game.player.extra_balls).to_equal(1)

        # the playfield: "5,000 POINTS and X10 BONUS SCORE VALUE"
        def it_still_scores_5000_for_the_gun(game):
            _plunged(game)
            _drop_all(game)
            game.switch("s_kicker_gun")
            expect(game.mode("multiball")).to_be_running()
            expect(game.player.score).to_equal(5000 + 5000)
            expect(_color(game, "l_bonus_multiplier")).to_equal((255, 0, 0))

    # the playfield: "BONUS BALL 10,000 points when lit"; the instruction card: a full missile lane
    # lights them, alternately
    def describe_bonus_ball():
        RED = (255, 0, 0)

        def _fill_the_lane(game):
            game.switch("s_stationary_advance_hole_score", times=10)

        def _outlanes(game):
            return [_color(game, "l_bonus_ball_1"), _color(game, "l_bonus_ball_2")]

        def it_lights_an_outlane_once_the_missile_lane_is_full(game):
            game.start_game()
            game.switch("s_stationary_advance_hole_score", times=9)
            expect(_outlanes(game)).to_equal([OFF, OFF])
            game.switch("s_stationary_advance_hole_score")
            expect(_outlanes(game)).to_equal([RED, OFF])

        def it_changes_sides_on_each_slingshot_hit(game):
            game.start_game()
            game.switch("s_slingshot_1")
            expect(_outlanes(game)).to_equal([OFF, OFF])          # not lit yet
            _fill_the_lane(game)
            game.switch("s_slingshot_1")
            expect(_outlanes(game)).to_equal([OFF, RED])
            game.switch("s_slingshot_2")
            expect(_outlanes(game)).to_equal([RED, OFF])

        def it_scores_10000_and_a_bonus_ball_on_the_lit_one(game):
            game.start_game()
            _fill_the_lane(game)
            score = game.player.score
            game.switch("s_rollover_bonus_ball_2")                # the other one: base's 1,000
            expect(game.player.score - score).to_equal(1000)
            expect(game.player.extra_balls).to_equal(0)

            game.switch("s_rollover_bonus_ball_1")
            expect(game.player.score - score).to_equal(11_000)
            expect(game.player.extra_balls).to_equal(1)
            expect(_outlanes(game)).to_equal([OFF, OFF])

        def it_stays_lit_after_the_missile_until_the_ball_ends(game):
            _plunged(game)
            _fill_the_lane(game)
            game.switch("s_kicker_missile")
            game.advance(2)
            expect(_outlanes(game)).to_equal([RED, OFF])
            _lose_ball(game)
            expect(_outlanes(game)).to_equal([OFF, OFF])

        def it_is_once_per_game(game):
            game.start_game()
            _fill_the_lane(game)
            game.switch("s_rollover_bonus_ball_1")
            game.switch("s_kicker_missile")                       # the lane starts over
            _fill_the_lane(game)
            expect(_outlanes(game)).to_equal([OFF, OFF])

        def it_isnt_lit_by_laser_bombs(game):
            game.start_game()
            game.switch("s_drop_target", times=5)
            expect(game.mode("bombs_dropped")).to_be_running()
            expect(_outlanes(game)).to_equal([OFF, OFF])

        def it_is_10000_in_multiball_too(game):
            _plunged(game)
            _fill_the_lane(game)
            game.machine.modes["multiball"].start()
            game.advance(0.1)
            score = game.player.score
            game.switch("s_rollover_bonus_ball_1")
            expect(game.player.score - score).to_equal(10_000)

    def describe_badges():   # new: the features running, along the top of the score
        def _badge(game, feature, plate="steady", part="color"):
            return game.display.values["base"][f"badge_{feature}_{plate}_{part}"]

        def it_starts_each_ball_with_every_badge_dark(game):
            _plunged(game)
            for feature in ("flash_score", "laser_bombs", "multiball", "bonus_x10"):
                expect(_badge(game, feature)).to_equal("232b5e")

        def it_flashes_flash_score_white_and_blue_and_says_to_hit_the_pops(game):
            _plunged(game)
            expect(_badge(game, "flash_score", part="label")).to_equal("FLASH SCORE")
            game.switch("s_kicker_missile")   # starts flash score

            expect(_badge(game, "flash_score", part="label")).to_equal("HIT THE POPS")
            expect(_badge(game, "flash_score", "steady")).to_equal("f4ecd8")
            expect(_badge(game, "flash_score", "flash")).to_equal("2c4a9e")

        def it_lights_laser_bombs_while_it_runs(game):
            _plunged(game)
            game.switch("s_drop_target_reset")
            expect(_badge(game, "laser_bombs")).to_equal("c9402f")

            game.switch("s_stationary_special")   # ends laser bombs
            expect(_badge(game, "laser_bombs")).to_equal("232b5e")

        def it_lights_the_bonus_multiplier_for_the_rest_of_the_ball(game):
            _plunged(game)
            game.switch("s_kicker_gun")
            expect(_badge(game, "bonus_x10")).to_equal("e9b23c")

            game.advance(5)   # the gun kicks the ball back out
            _lose_ball(game)
            expect(_badge(game, "bonus_x10")).to_equal("232b5e")

    def describe_progress_slides():   # new: what builds up shows how far, after each hit
        def _caption(game, mode):
            return game.display.values[mode]["progress_caption"]

        def it_shows_the_explosion_bonus_after_an_advance_then_the_score_again(game):
            _plunged(game)
            game.switch("s_stationary_advance_bonus")
            expect(game.scene()).to_equal("explosion_progress")
            expect(_caption(game, "explosion_bonus")).to_equal("BONUS 1,000")

            game.advance(2.1)
            expect(game.scene()).to_equal("score")

        def it_keeps_it_up_while_the_hits_keep_coming(game):
            _plunged(game)
            game.switch("s_stationary_advance_bonus")
            game.advance(1.5)
            game.switch("s_stationary_advance_bonus")
            game.advance(1.5)
            expect(game.scene()).to_equal("explosion_progress")
            expect(_caption(game, "explosion_bonus")).to_equal("BONUS 2,000")

        def it_shows_the_missile_lanes_and_what_the_saucer_pays(game):
            _plunged(game)
            game.switch("s_rollover_advance_hole_1", times=4)
            expect(game.scene()).to_equal("missile_progress")
            expect(_caption(game, "hole_score")).to_equal("COLLECT 500")

        def it_spells_bombs_as_the_drop_targets_go_down(game):
            _plunged(game)
            game.switch("s_drop_target", times=2)
            expect(game.scene()).to_equal("bombs_progress")
            expect(_caption(game, "base")).to_equal("3 TO GO")

    def describe_replay():  # vukery's built-in, with COMBAT's score and screen
        def it_awards_an_extra_ball_at_290000_and_knocks(game):
            game.start_game()
            game.machine.modes["base"].score(289_000)
            game.advance()
            expect(game.player.extra_balls).to_equal(0)                # none at 250,000 now
            expect(_pulses(game, "c_knocker")).to_equal(0)

            game.switch("s_stationary_thousand")
            expect(game.player.extra_balls).to_equal(1)
            expect(_pulses(game, "c_knocker")).to_equal(1)

        def it_says_so_for_three_seconds(game):
            game.start_game()
            game.machine.modes["base"].score(300_000)
            game.advance()
            expect(game.screen()).to_equal(["Replay!", "Marinaio 1"])
            game.advance(3)
            expect(game.scene()).to_equal("score")

        def it_only_does_it_once_a_game(game):
            game.start_game()
            game.machine.modes["base"].score(300_000)
            game.advance()
            game.machine.modes["base"].score(300_000)
            game.advance()
            expect(game.player.extra_balls).to_equal(1)

        def it_sets_its_score_by_how_many_earn_one(game):   # every 50 players
            game.machine.variables.set("replay_games", 49)
            game.start_game()
            game.machine.game.end_game()
            game.advance(1)
            expect(game.mode("replay").replay_at).to_equal(260_000)

        def it_plays_the_extra_ball(game):
            game.start_game()
            game.machine.modes["base"].score(300_000)
            game.advance()
            _lose_ball(game)
            expect(game.player.ball).to_equal(1)  # the same ball number, again
            expect(game).to_have_posted("ball_started", times=2)

        # the playfield: "SAME PLAYER SHOOTS AGAIN when lit"
        def it_lights_shoot_again_until_the_extra_ball_is_played(game):
            _plunged(game)
            game.advance(13)                                        # the ball save is over
            expect(_color(game, "l_shoots_again")).to_equal(OFF)

            game.machine.modes["base"].score(300_000)
            game.advance()
            expect(_color(game, "l_shoots_again")).to_equal((255, 165, 0))

            _lose_ball(game)                                        # now it's the extra ball
            game.advance(1)
            expect(game.player.extra_balls).to_equal(0)
            expect(_color(game, "l_shoots_again")).to_equal(OFF)

        def it_saves_the_game_ending_callout_for_the_last_ball_played(game):
            game.machine.settings.set("balls_per_game", 1)
            _plunged(game)
            game.player.extra_balls = 1
            _lose_ball(game)
            expect(game).to_have_played("ball_ending_pool", times=1)
            expect(game).not_to_have_played("game_ending_pool")

            game.advance(1)                                         # the extra ball, then it's over
            _lose_ball(game)
            expect(game).to_have_played("game_ending_pool", times=1)

        def it_calls_out_one_the_end_of_ball_bonus_wins(game):
            _plunged(game)
            game.switch("s_stationary_advance_bonus", times=10)    # a bonus of 10,000
            game.player.score = 285_000
            _lose_ball(game)
            expect(game).to_have_posted("ball_started", times=2)
            expect(game.player.ball).to_equal(1)
            expect(game).to_have_played("extra_ball", times=1)
            expect(_pulses(game, "c_knocker")).to_equal(1)

    def describe_cluster_bombs():  # MPF: cluster_bombs_a and cluster_bombs_b
        CLUSTER_A = ("l_rollover_top_1", "l_rollover_top_4", "l_rollover_top_7")
        CLUSTER_B = ("l_rollover_top_2", "l_rollover_top_3", "l_rollover_top_5", "l_rollover_top_6")
        ORANGE = (255, 128, 0)

        def it_lights_cluster_a_as_each_ball_starts(game):
            game.start_game()
            expect([_color(game, light) for light in CLUSTER_A]).to_equal([ORANGE] * 3)
            expect([_color(game, light) for light in CLUSTER_B]).to_equal([OFF] * 4)

        def it_hands_over_to_cluster_b_after_8_seconds_and_back(game):
            game.start_game()
            game.advance(8)
            expect([_color(game, light) for light in CLUSTER_B]).to_equal([ORANGE] * 4)
            expect([_color(game, light) for light in CLUSTER_A]).to_equal([OFF] * 3)
            game.advance(8)
            expect(_color(game, "l_rollover_top_1")).to_equal(ORANGE)

        def it_scores_5000_for_a_lit_rollover_instead_of_500(game):
            game.start_game()
            game.switch("s_rollover_top_4")                     # cluster A: lit
            expect(game.player.score).to_equal(5000)
            game.switch("s_rollover_top_5")                     # cluster B: not lit, base's 500
            expect(game.player.score).to_equal(5500)

        def it_advances_the_explosion_bonus_from_a_lit_rollover(game):
            game.start_game()
            game.switch("s_rollover_top_7")
            expect(game).to_have_posted("cluster_a_advance_bonus_hit")
            game.advance(8)
            game.switch("s_rollover_top_2")
            expect(game).to_have_posted("cluster_b_advance_bonus_hit", times=1)

        def it_fires_a_gunshot_from_the_other_clusters_rollovers(game):
            game.start_game()
            game.switch("s_rollover_top_3")
            expect(game).to_have_played("gun_shot_near_sfx")
            expect(game).not_to_have_posted("cluster_b_advance_bonus_hit")

        def it_ends_with_the_ball_and_starts_over_with_a(game):
            game.start_game()
            game.advance(8)                                      # cluster B
            _lose_ball(game)
            expect(game.player.ball).to_equal(2)
            expect(_color(game, "l_rollover_top_1")).to_equal(ORANGE)

    # MPF: the explosion_bonus counter and modes, explosion_multiplier
    def describe_explosion_bonus():
        BLUE, WHITE = (0, 41, 222), (255, 255, 255)

        def _advance(game, times):
            game.switch("s_stationary_advance_bonus", times=times)

        def it_shows_the_count_on_the_explosion_lights(game):
            game.start_game()
            expect(_color(game, "l_explosion_1")).to_equal(OFF)
            _advance(game, 3)
            lights = [_color(game, f"l_explosion_{n}") for n in (1, 2, 3, 4)]

            expect(lights).to_equal([WHITE, WHITE, BLUE, OFF])

        def it_is_advanced_by_lit_cluster_bombs_too(game):
            game.start_game()
            game.switch("s_rollover_top_1")                       # cluster A is lit
            expect(_color(game, "l_explosion_1")).to_equal(BLUE)

        def it_adds_1000_an_advance_as_the_ball_ends(game):
            game.start_game()
            _advance(game, 3)
            score = game.player.score
            _lose_ball(game)
            expect(game.game.players[0].score - score).to_equal(3000)

        def it_stops_at_10_advances(game):
            game.start_game()
            _advance(game, 12)
            expect(game).to_have_posted("explosion_bonus_complete", times=1)
            expect(_color(game, "l_explosion_10")).to_equal(BLUE)
            score = game.player.score
            _lose_ball(game)
            expect(game.game.players[0].score - score).to_equal(10000)

        def it_is_10_times_as_much_once_the_gun_lights_the_multiplier(game):
            _plunged(game)
            _advance(game, 2)
            game.switch("s_kicker_gun")   # 5,000 from base, and the multiplier
            expect(_color(game, "l_bonus_multiplier")).to_equal((255, 0, 0))
            game.advance(2)                                       # the gun kicks the ball back out
            score = game.player.score
            _lose_ball(game)
            expect(game.game.players[0].score - score).to_equal(20000)

        def it_starts_over_each_ball(game):
            game.start_game()
            _advance(game, 3)
            _lose_ball(game)
            expect(_color(game, "l_explosion_1")).to_equal(OFF)
            score = game.player.score
            _lose_ball(game)
            expect(game.game.players[0].score - score).to_equal(0)

        def it_gives_nothing_after_a_tilt(game):
            game.start_game()
            _advance(game, 3)
            score = game.player.score
            game.game.tilted = True
            _lose_ball(game)
            expect(game.game.players[0].score - score).to_equal(0)

    def describe_multiball():  # MPF: the multiball mode, bombs_dropped's gun_multi ball hold
        def _locked(game):
            """Laser bombs, then the ball goes in the gun: locked for multiball."""
            _plunged(game)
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
            expect(_pulses(game, "c_kicker_gun")).to_equal(0)        # held

        def it_lets_the_locked_ball_go_once_the_second_is_in_play(game):
            _locked(game)
            _second_ball(game)
            expect(_pulses(game, "c_kicker_gun")).to_equal(1)
            expect(game.mode("bombs_dropped")).to_be_stopped()   # no extra balls during multiball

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
            _lose_ball(game)
            expect(game).to_have_posted("multiball_multi_bombs_ended")
            expect(game.mode("multiball")).to_be_stopped()
            expect(game.player.ball).to_equal(1)                       # one ball still in play
            expect(game.game.balls_in_play).to_equal(1)

        def it_doesnt_lock_without_laser_bombs(game):                  # the gun hold kicks it out
            _plunged(game)
            game.switch("s_kicker_gun")
            game.advance(1.1)
            expect(game.mode("multiball")).to_be_stopped()
            expect(_pulses(game, "c_kicker_gun")).to_equal(1)

    def describe_kickers():
        # MPF: missile_hold, release_one_events: 1s
        def it_kicks_the_missile_out_after_a_second(game):
            _plunged(game)
            game.switch("s_kicker_missile")
            game.advance(0.9)
            expect(_pulses(game, "c_kicker_missile")).to_equal(0)
            game.advance(0.2)
            expect(_pulses(game, "c_kicker_missile")).to_equal(1)

        def it_kicks_a_ball_out_at_once_between_games(game):  # no hold outside a game
            game.switch("s_kicker_missile")
            expect(_pulses(game, "c_kicker_missile")).to_equal(1)

        def it_kicks_the_gun_out_after_a_second(game):
            _plunged(game)
            game.switch("s_kicker_gun")
            game.advance(1.1)
            expect(_pulses(game, "c_kicker_gun")).to_equal(1)

    def describe_sounds():  # MPF: the sound_player sections; config/sounds.yaml
        def _music_start(game):
            return [m["start_at"] for m in game.display.played if m["sound"] == "base_bgm"]

        def it_plays_the_attract_music_between_games(game):
            expect(game).to_have_played("attract_bgm")

        def it_plays_the_base_music_from_further_in_each_ball(game):
            game.start_game()
            _lose_ball(game)
            expect(_music_start(game)).to_equal([0, 50])

        def it_plays_the_sea_under_the_music_every_ball(game):
            game.start_game()
            expect(game).to_have_played("base_bgm", times=1)
            expect(game).to_have_played("base_ambience", times=1)
            _lose_ball(game)
            expect(game).to_have_played("base_ambience", times=2)

        def it_plays_a_sound_for_the_targets(game):
            game.start_game()
            game.switch("s_bumper_1", "s_spinner", "s_slingshot_2", "s_rollover_advance_hole_1")
            sounds = (
                "bullet_ping_pool",
                "shot_and_ping_pool",
                "explosion_pool",
                "gun_shot_distant_sfx",
            )

            for sound in sounds:
                expect(game).to_have_played(sound)

        def it_calls_out_the_first_plunge_of_the_game(game):
            game.start_game()
            game.advance(0.3)                               # the ball is in the shooter lane
            game.machine.set_switch("s_shooter_lane", 0)    # plunged
            game.advance()
            expect(game).to_have_played("playfield_active_ball_1", times=1)

        def it_calls_out_the_launch_once_when_the_ball_rolls_back_down_the_lane(game):
            game.start_game()
            game.advance(0.3)
            for _ in range(3):                              # a weak plunge, twice, then a good one
                game.machine.set_switch("s_shooter_lane", 0)
                game.advance(0.5)
                game.machine.set_switch("s_shooter_lane", 1)
                game.advance(0.5)
            game.machine.set_switch("s_shooter_lane", 0)
            game.advance()
            expect(game).to_have_played("playfield_active_ball_1", times=1)

        def it_doesnt_call_out_the_launch_again_on_later_balls(game):
            game.start_game()
            game.advance(0.3)
            game.machine.set_switch("s_shooter_lane", 0)
            game.advance()
            _lose_ball(game)
            game.advance(1)
            game.machine.set_switch("s_shooter_lane", 0)    # ball 2 plunged
            game.advance()
            expect(game).to_have_played("playfield_active_ball_1", times=1)

        def it_calls_out_the_end_of_a_ball_and_of_the_game(game):
            game.start_game()
            _lose_ball(game)
            expect(game).to_have_played("ball_ending_pool", times=1)
            _lose_ball(game)
            _lose_ball(game)
            expect(game).to_have_played("game_ending_pool", times=1)

        def it_plays_a_gun_explosion_when_a_game_starts(game):
            game.start_game()
            expect(game).to_have_played("gun_explosion_sfx", times=1)

        def it_calls_out_flash_score_a_second_after_it_starts(game):
            game.start_game()
            game.switch("s_kicker_gun")
            expect(game).not_to_have_played("flash_score")
            game.advance(1)
            expect(game).to_have_played("flash_score")

        def it_plays_the_missile_sounds(game):
            game.start_game()
            game.switch("s_rollover_advance_hole_1")
            expect(game).to_have_played("missile_advance_pool")
            game.switch("s_kicker_missile")
            game.advance(0.5)
            expect(game).to_have_played("missile_collect_sfx")
            # a small collect: no callout, the saucer's hit too often
            expect(game).not_to_have_played("hole_score_redeem")

        def it_calls_out_a_big_missile_collect(game):
            _plunged(game)
            game.switch("s_rollover_advance_hole_1", times=7)   # 5,000
            game.advance(2)                                     # the missile kicks out first
            game.switch("s_kicker_missile")
            game.advance(0.5)
            expect(game).to_have_played("hole_score_redeem", times=1)

        def it_calls_out_laser_guided_bombs(game):
            game.start_game()
            game.switch("s_drop_target_reset")
            expect(game).to_have_played("laser_bombs_sfx")
            game.advance(2)
            expect(game).to_have_played("special_bombs")

        # recorded for MPF, which never played them
        def describe_callouts():
            def _laser_bombs(game):
                _plunged(game)
                game.switch("s_drop_target", times=5)

            def it_calls_out_a_replays_extra_ball(game):
                game.start_game()
                game.machine.modes["base"].score(289_000)
                game.advance()
                expect(game).not_to_have_played("extra_ball")
                game.switch("s_stationary_thousand")
                expect(game).to_have_played("extra_ball", times=1)

            def it_calls_out_the_outlane_extra_ball_once(game):
                game.start_game()
                game.switch("s_rollover_advance_hole_1", times=10)   # a full missile lane
                game.switch("s_rollover_bonus_ball_1", times=2)
                expect(game).to_have_played("extra_ball", times=1)

            def it_says_to_shoot_the_gun_after_the_laser_bombs_callout(game):
                _laser_bombs(game)
                game.advance(4.5)
                expect(game).to_have_played("special_bombs", times=1)
                expect(game).not_to_have_played("bombs_full")
                game.advance(0.5)
                expect(game).to_have_played("bombs_full", times=1)

            def it_doesnt_say_so_once_the_gun_is_loaded(game):
                _laser_bombs(game)
                game.switch("s_kicker_gun")
                game.advance(6)
                expect(game.mode("bombs_dropped")).to_be_running()
                expect(game).not_to_have_played("bombs_full")

            def it_doesnt_say_so_once_laser_bombs_is_over(game):
                _laser_bombs(game)
                game.switch("s_stationary_special")
                game.advance(6)
                expect(game).not_to_have_played("bombs_full")

            def it_calls_out_multiball_as_it_locks_then_as_it_begins(game):
                _laser_bombs(game)
                game.switch("s_kicker_gun")
                game.advance(1)
                expect(game).to_have_played("multiball_ready", times=1)
                expect(game).not_to_have_played("multiball_begins")
                game.settle()
                game.switch("s_shooter_lane", state="inactive")
                game.switch("s_rollover_top_1")   # a playfield switch: the gun lets go
                expect(game).to_have_played("multiball_begins", times=1)

            def it_calls_out_a_full_missile_once(game):
                game.start_game()
                game.switch("s_rollover_advance_hole_1", times=9)
                expect(game).not_to_have_played("hole_score_full")
                game.switch("s_rollover_advance_hole_1", times=3)
                expect(game).to_have_played("hole_score_full", times=1)

            @pytest.mark.parametrize("gun_first", [True, False])
            def it_calls_out_the_biggest_bonus_once(game, gun_first):
                _plunged(game)
                switches = ["s_kicker_gun", "s_stationary_advance_bonus"]

                for switch in switches if gun_first else reversed(switches):
                    expect(game).not_to_have_played("bonus-max")
                    game.switch(switch, times=12 if switch != "s_kicker_gun" else 1)
                    game.advance(2)   # the gun kicks the ball back out

                game.switch("s_kicker_gun")
                expect(game).to_have_played("bonus-max", times=1)

        def it_stops_the_attract_music_when_a_game_starts(game):
            messages = []
            game.machine.media.attach(messages.append)
            game.start_game()
            stopped = [
                message["id"]
                for message in messages
                if message.get("type") == "sound" and message["action"] == "stop"
            ]
            played = next(m["id"] for m in game.display.played if m["sound"] == "attract_bgm")
            expect(stopped).to_contain(played)

    def describe_keys():  # MPF: keyboard.yaml (config/keyboard.yaml), in vuk me's window
        def it_presses_the_start_button_with_s():
            from vukery.dashboard.keys import KeyboardInput

            rig = GameRig(GAME, dashboard=True)
            try:
                def send(message):
                    rig.machine.media.handle(message, from_dashboard=True)

                keys = KeyboardInput(rig.dashboard, send)
                keys.press(ord("s"), "s")
                keys.release(ord("s"))
                rig.advance(1)
                expect(rig.game).not_to_be_none()
            finally:
                rig.stop()

    def describe_ball_save():  # MPF: ball_saves.yaml, and its tests/test_ball_saves.py
        def _in_play(game):
            _plunged(game)                                      # the clock starts on the plunge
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
            expect(_color(game, "l_shoots_again")).to_equal((255, 165, 0))      # orange
            game.advance(8.1)
            expect(game).to_have_posted("ball_save_default_hurry_up", times=1)
            game.advance(4)
            expect(_color(game, "l_shoots_again")).to_equal(OFF)

    # MPF: playfields.yaml (15 s, 250 ms, 10 s), the devices' ball_search_order
    def describe_ball_search():
        def _stuck(game):
            _plunged(game)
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
            expect(game.game.tilted).to_be_true()

        def it_lets_a_nudge_swing_the_bob_without_two_warnings(game):
            game.start_game()
            game.switch("s_tilt")
            game.advance(0.4)                                       # within COMBAT's 500 ms
            game.switch("s_tilt")
            expect(game.player.tilt_warnings).to_equal(1)

        def it_waits_for_the_ball_and_the_bob_before_the_next_ball(game):
            game.start_game()
            game.switch("s_tilt", times=3, every=1)
            _lose_ball(game)
            expect(game.player.ball).to_equal(1)
            game.advance(5)
            expect(game.player.ball).to_equal(2)
            expect(game.screen()[1:]).to_equal(
                ["Marinaio 1 Avanti", "Boccia: 2", *BADGES, "00", "", "", ""],
            )

    def describe_shows():   # new: a show for each big moment
        RED, YELLOW = (255, 0, 0), (255, 255, 0)
        TOPS = [f"l_rollover_top_{i}" for i in range(1, 8)]

        def _lit(game, lights):
            return [light for light in lights if _color(game, light) != OFF]

        def it_strobes_the_rings_and_spinner_as_flash_score_starts(game):
            game.start_game()
            game.switch("s_kicker_gun")
            expect(_color(game, "l_spinner")).to_equal(WHITE)
            game.advance(0.1)
            expect(_color(game, "l_spinner")).to_equal(OFF)              # strobing
            game.advance(0.5)
            expect(_color(game, "l_spinner")).to_equal(WHITE)            # lit for flash score

        def it_launches_the_missile_on_a_big_collect(game):
            game.start_game()
            game.player.hole_score_count = 7                             # 5,000
            game.switch("s_kicker_missile")
            expect(_color(game, "l_hole_score_lane_1")).to_equal(YELLOW) # the rocket sets off
            game.advance(0.3)
            expect(_color(game, "l_hole_score_lane_6")).to_equal(YELLOW) # and climbs
            game.advance(0.7)
            expect(_lit(game, ["l_explosion_7", "l_explosion_5"])).not_to_equal([])  # it blows up
            game.advance(2)
            expect(_color(game, "l_hole_score_lane_1")).to_equal(OFF)    # back to the count: 0

        def it_doesnt_for_a_small_one(game):
            game.start_game()
            game.player.hole_score_count = 2                             # 50
            game.switch("s_kicker_missile")
            expect(_color(game, "l_hole_score_lane_1")).to_equal(OFF)

        def it_sweeps_a_laser_as_laser_bombs_is_lit(game):
            _plunged(game)
            game.switch("s_drop_target", times=4)
            clusters = _lit(game, TOPS)                                  # cluster bombs' lights
            game.switch("s_drop_target")
            game.advance(0.1)
            expect(_color(game, "l_rollover_top_2")).to_equal(RED)      # the laser
            game.advance(3)                                              # twice through: done
            expect(_lit(game, TOPS)).to_equal(clusters)

        def it_flashes_everything_as_multiball_starts_then_turns_the_beacons(game):
            _plunged(game)
            game.switch("s_drop_target", times=5)
            game.advance(3)
            game.switch("s_kicker_gun")                                  # locked: multiball
            expect(_color(game, "l_hole_score_lane_1")).to_equal(RED)
            game.advance(0.15)
            expect(_color(game, "l_hole_score_lane_1")).to_equal(WHITE)
            game.advance(2)
            expect(_color(game, "l_hole_score_lane_1")).to_equal(OFF)    # the count shows again
            ring = [f"l_bumper1_{i}" for i in range(1, 25)]
            expect(len(_lit(game, ring))).to_equal(6)                    # the beacon, turning
            game.advance(5)
            expect(len(_lit(game, ring))).to_equal(6)

    def describe_game_over():  # MPF: the game_over mode and high_scores_scroll_dmd
        def _three_balls(game, targets=0):
            game.start_game()
            game.switch("s_drop_target_behind", times=targets)   # 500 each
            for _ in range(3):
                _lose_ball(game)
            game.advance(5)                                        # the match is first

        def it_shows_every_score_then_ends_the_game_with_the_song(game):
            _three_balls(game)
            expect(game.mode("game_over")).to_be_running()
            expect(game.game).not_to_be_none()                     # held until game over is done
            expect(game.screen()[:2]).to_equal(["GAME OVER", "00"])
            game.advance(91)                                       # it began after the match
            expect(game.game).not_to_be_none()                     # the song's still playing
            game.advance(1.5)
            expect(game.game).to_be_none()
            expect(game.screen()).to_equal(_title("00"))

        def it_scrolls_the_high_scores_by_round_and_round(game):
            _three_balls(game)
            expect(game.scene()).to_equal("grand_champion")
            expect(game.screen()[-1]).to_equal("AMMIRAGLIO    ZAC: 240,000")
            game.advance(10)
            expect(game.scene()).to_equal("high_scores")
            game.advance(20)
            expect(game.scene()).to_equal("credits")
            game.advance(10)
            expect(game.scene()).to_equal("grand_champion")         # round again

        def it_ends_when_start_is_pressed(game):
            _three_balls(game)
            game.switch("s_start")
            expect(game.game).to_be_none()

        def it_plays_its_song_once_and_stops_it_with_the_mode(game):
            _three_balls(game)
            expect(game).to_have_played("high_score_bgm", times=1)
            expect(game).not_to_have_played("multiball_bgm")       # no high score
            played = [m for m in game.display.played if m["sound"] == "high_score_bgm"]
            expect(played[0]["loops"]).to_equal(0)
            game.switch("s_start")
            playing = [m for m in game.machine.media.playing() if m["sound"] == "high_score_bgm"]
            expect(playing).to_equal([])

    def describe_scoreboard():  # the start screen's scores
        def _play(game, *scores):
            """A game of one ball each, ending with these scores, then back to the start screen."""
            game.machine.settings.set("balls_per_game", 1)
            game.start_game(players=len(scores))
            for score in scores:
                game.player.score = score
                _lose_ball(game)
            game.advance(5)                                        # the match
            game.switch("s_start")                                 # skips game over
            expect(game.game).to_be_none()

        def it_keeps_the_last_games_scores_in_their_corners(game):
            _play(game, 31_200, 4_570, 0, 12_310)
            last = ["31,200", "4,570", "00", "12,310"]
            expect(game.screen()).to_equal(_title(*last, best="31,200"))

            during = [(text.x, text.y) for text in game.display.texts("dmd")[-4:]]
            game.start_game(players=4)
            expect([(text.x, text.y) for text in game.display.texts("dmd")[-4:]]).to_equal(during)

        def it_clears_the_corners_of_players_who_werent_in_the_last_game(game):
            _play(game, 31_200, 4_570)
            _play(game, 2_000)
            expect(game.screen()).to_equal(_title("2,000", best="31,200"))

        def it_starts_todays_best_over_when_the_day_does(game):
            _play(game, 31_200)
            game.machine.variables.set("best_today_date", "1977-06-01")
            game.advance(60)
            expect(game.screen()).to_equal(_title("31,200"))

            _play(game, 2_000)                                     # yesterday's doesn't count
            expect(game.screen()).to_equal(_title("2,000", best="2,000"))

        def it_remembers_both_after_a_restart(game, tmp_path):
            first = GameRig(GAME, data_dir=tmp_path)
            _play(first, 31_200, 4_570)
            first.stop()

            second = GameRig(GAME, data_dir=tmp_path)
            expect(second.screen()).to_equal(_title("31,200", "4,570", best="31,200"))
            second.stop()

        def it_shows_the_replay_score_as_it_changes(game):
            game.machine.variables.set("replay_games", 49)         # every 50 players
            _play(game, 2_000)
            expect(game.screen()).to_contain("260,000")

    def describe_match():  # vukery's built-in, with COMBAT's screen; modes/match_won
        def _ends(game, *scores):
            """A game of one ball each, ending with these scores."""
            game.machine.settings.set("balls_per_game", 1)
            game.start_game(players=len(scores))
            for score in scores:
                game.player.score = score
                _lose_ball(game)

        def it_draws_a_number_before_game_over(game):
            game.random(False, 40)
            _ends(game, 12_310, 9_770)
            expect(game.screen()).to_equal(["Numero fortunato", "40", "10  70"])
            expect(game.mode("game_over")).to_be_stopped()

            game.advance(5)
            expect(game.mode("game_over")).to_be_running()
            expect(_pulses(game, "c_knocker")).to_equal(0)

        def it_knocks_and_says_who_won(game):
            game.random(True, 70)
            _ends(game, 12_370, 9_810, 4_570)
            expect(game.scene()).to_equal("match")
            expect(_pulses(game, "c_knocker")).to_equal(0)        # a moment to look at it

            game.advance(1.5)
            expect(game.screen()).to_equal(["70: Hai vinto!", "Marinaio 1 + 3"])
            expect(_pulses(game, "c_knocker")).to_equal(1)

            game.advance(3.5)
            expect(game.scene()).to_equal("grand_champion")
            expect(game.mode("match_won")).to_be_stopped()

    def describe_high_score():  # vukery's built-in, with COMBAT's tables (MPF: high_score.yaml)
        def it_asks_for_initials_in_italian_when_a_score_makes_the_table(game):
            _plunged(game)
            game.switch("s_kicker_gun", times=11)                 # 55,000, past BAT's 50,000
            game.advance(2)                                        # the gun kicks the ball back out
            for _ in range(3):
                _lose_ball(game)
            expect(game.screen()[:2]).to_equal(["MARINAIO 1", "PUNTEGGIO ELEVATO 4"])

        def it_shows_the_award_over_game_over_then_both_end(game):
            _plunged(game)
            game.switch("s_kicker_gun", times=11)
            game.advance(2)
            for _ in range(3):
                _lose_ball(game)
            game.switch("s_start", times=3)                       # AAA
            expect(game.screen()).to_equal(["AAA", "55,000", "PUNTEGGIO ELEVATO 4"])
            game.advance(4)
            expect(game.scene()).to_equal("match")                # then the match
            game.advance(5)
            expect(game.scene()).to_equal("grand_champion")
            game.advance(92.5)
            expect(game.game).to_be_none()

        def it_plays_the_multiball_music_until_the_scores_are_in_then_game_over(game):
            _plunged(game)
            game.switch("s_kicker_gun", times=11)
            game.advance(2)
            for _ in range(3):
                _lose_ball(game)
            expect(game).to_have_played("multiball_bgm", times=1)
            expect(game).not_to_have_played("high_score_bgm")
            game.advance(30)                                       # taking their time
            expect(game).not_to_have_played("high_score_bgm")
            expect(game.scene()).not_to_equal("grand_champion")

            game.switch("s_start", times=3)                       # AAA, the award (4 s), the match
            game.advance(4 + 5)
            expect(game).to_have_played("high_score_bgm", times=1)
            playing = [m["sound"] for m in game.machine.media.playing()]
            expect(playing).not_to_contain("multiball_bgm")
            expect(game.scene()).to_equal("grand_champion")
            game.advance(92)
            expect(game.game).not_to_be_none()                     # game over's song, in full
            game.advance(0.5)
            expect(game.game).to_be_none()


def describe_maintenance():
    def _enter(game):
        game.switch("s_flipper_1", "s_flipper_2", state="active")   # both flippers first
        game.switch("s_start", state="active")                      # then start, held
        game.advance(2)
        game.switch("s_start", "s_flipper_1", "s_flipper_2", state="inactive")

    def _step_to(game, line):
        """Step through a page (right flipper) to a line."""
        for _ in range(30):
            if game.screen()[1] == line:
                return
            game.switch("s_flipper_2")
        raise AssertionError(f"no line {line!r}")

    def it_opens_between_games_with_start_and_both_flippers(game):
        _enter(game)
        expect(game.mode("maintenance")).to_be_running()
        expect(game.screen()[:2]).to_equal(["MAINTENANCE", "TESTS"])

    def it_pings_as_each_switch_closes_in_the_switch_test(game):
        _enter(game)
        game.switch("s_start")                                      # TESTS
        game.switch("s_start")                                      # SWITCHES
        game.switch("s_bumper_1")
        expect(game).to_have_played("bullet_ping_pool", times=1)

    def it_has_combats_settings_and_resets(game):
        _enter(game)
        game.switch("s_flipper_2")
        game.switch("s_start")                                      # ADJUSTMENTS
        lines = [tuple(game.screen()[1:3])]
        while lines[-1][0] != "RESET HIGH SCORES":
            game.switch("s_flipper_2")
            lines.append(tuple(game.screen()[1:3]))
        expect(lines).to_equal(
            [
                ("VOLUME", "20"),
                ("BALLS PER GAME", "3"),
                ("WARNINGS TO TILT", "3"),
                ("FREE PLAY", "ON"),
                ("MATCH PERCENTAGE", "10%"),
                ("REPLAY AUTO PERCENTAGE", "10%"),
                ("RESET SETTINGS", "START RESETS"),
                ("RESET HIGH SCORES", "START RESETS"),
            ]
        )

    def it_plays_the_operators_balls_per_game(game):
        game.machine.settings.set("balls_per_game", 1)
        game.start_game()
        _lose_ball(game)
        game.advance(3)
        expect(game).to_have_posted("game_ending", times=1)        # after one ball

    def it_sets_a_five_ball_game(game):
        _enter(game)
        game.switch("s_flipper_2")
        game.switch("s_start")                                      # ADJUSTMENTS
        _step_to(game, "BALLS PER GAME")
        game.switch("s_start")                                      # change it: 3…
        game.switch("s_flipper_2", times=2)                         # …4, 5
        game.switch("s_start")                                      # save it
        expect(game.screen()[1:3]).to_equal(["BALLS PER GAME", "5"])
        game.switch("s_flipper_1", "s_flipper_2", state="active")   # both flippers: out
        game.advance(5)
        game.switch("s_flipper_1", "s_flipper_2", state="inactive")
        game.advance(1)
        expect(game.machine.settings.get("balls_per_game")).to_equal(5)

    def it_plays_five_balls_and_calls_out_the_last(game):
        game.machine.settings.set("balls_per_game", 5)
        _plunged(game)
        for ball in range(1, 6):
            expect(game.player.ball).to_equal(ball)
            expect(game).not_to_have_played("game_ending_pool")
            _lose_ball(game)
            game.advance(3)
        expect(game).to_have_played("game_ending_pool", times=1)
        expect(game).to_have_posted("game_ending", times=1)
