"""The light shows."""

from playing import OFF, WHITE, color, plunged
from vukery.testing import expect


def describe_shows():   # new: a show for each big moment
    RED, DARK_RED, YELLOW = (255, 0, 0), (128, 0, 0), (255, 255, 0)
    TOPS = [f"l_rollover_top_{i}" for i in range(1, 8)]

    def _lit(game, lights):
        return [light for light in lights if color(game, light) != OFF]

    def it_strobes_the_rings_and_spinner_as_flash_score_starts(game):
        game.start_game()
        game.switch("s_kicker_gun")
        expect(game.lights("l_spinner")).to_have_color(WHITE)
        game.advance(0.1)
        expect(game.lights("l_spinner")).to_have_color(OFF)              # strobing
        game.advance(0.5)
        expect(game.lights("l_spinner")).to_have_color(WHITE)            # lit for flash score

    def it_launches_the_missile_on_a_big_collect(game):
        game.start_game()
        game.player.hole_score_count = 7                             # 5,000
        game.switch("s_kicker_missile")
        expect(game.lights("l_hole_score_lane_1")).to_have_color(YELLOW) # the rocket sets off
        game.advance(0.3)
        expect(game.lights("l_hole_score_lane_6")).to_have_color(YELLOW) # and climbs
        game.advance(0.7)
        expect(_lit(game, ["l_explosion_7", "l_explosion_5"])).not_to_equal([])  # it blows up
        game.advance(2)
        expect(game.lights("l_hole_score_lane_1")).to_have_color(OFF)    # back to the count: 0

    def it_launches_it_in_red_in_multiball(game):
        game.cue("multiball")
        game.advance(3)                                               # its start's flashes
        game.player.hole_score_count = 7
        game.switch("s_kicker_missile")
        expect(game.lights("l_hole_score_lane_1")).to_have_color(RED)    # the rocket sets off
        game.advance(0.3)
        expect([RED, DARK_RED]).to_contain(color(game, "l_hole_score_lane_6"))  # climbs, in red

    def it_doesnt_for_a_small_one(game):
        game.start_game()
        game.player.hole_score_count = 2                             # 50
        game.switch("s_kicker_missile")
        expect(game.lights("l_hole_score_lane_1")).to_have_color(OFF)

    def it_sweeps_a_laser_as_laser_bombs_is_lit(game):
        plunged(game)
        game.switch("s_drop_target", times=4)
        clusters = _lit(game, TOPS)                                  # cluster bombs' lights
        game.switch("s_drop_target")
        game.advance(0.1)
        expect(game.lights("l_rollover_top_2")).to_have_color(RED)      # the laser
        game.advance(3)                                              # twice through: done
        expect(_lit(game, TOPS)).to_equal(clusters)

    def it_flashes_everything_as_multiball_starts_then_turns_the_beacons(game):
        plunged(game)
        game.switch("s_drop_target", times=5)
        game.advance(3)
        game.switch("s_kicker_gun")                                  # locked: multiball
        expect(game.lights("l_hole_score_lane_1")).to_have_color(RED)
        game.advance(0.15)
        expect(game.lights("l_hole_score_lane_1")).to_have_color(WHITE)
        game.advance(2)
        expect(game.lights("l_hole_score_lane_1")).to_have_color(OFF)    # the count shows again
        ring = [f"l_bumper1_{i}" for i in range(1, 25)]
        expect(len(_lit(game, ring))).to_equal(6)                    # the beacon, turning
        game.advance(5)
        expect(len(_lit(game, ring))).to_equal(6)
