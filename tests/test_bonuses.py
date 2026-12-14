"""The bonus ball, the cluster bombs, the explosion bonus and the replay."""

from playing import OFF, color, lose_ball, plunged
from vukery.testing import expect


# the playfield: "BONUS BALL 10,000 points when lit"; the instruction card: a full missile lane
# lights them, alternately
def describe_bonus_ball():
    RED = (255, 0, 0)

    def _fill_the_lane(game):
        game.switch("s_stationary_advance_hole_score", times=10)

    def _outlanes(game):
        return [color(game, "l_bonus_ball_1"), color(game, "l_bonus_ball_2")]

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
        plunged(game)
        _fill_the_lane(game)
        game.switch("s_kicker_missile")
        game.advance(2)
        expect(_outlanes(game)).to_equal([RED, OFF])
        lose_ball(game)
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
        plunged(game)
        _fill_the_lane(game)
        game.machine.modes["multiball"].start()
        game.advance(0.1)
        score = game.player.score
        game.switch("s_rollover_bonus_ball_1")
        expect(game.player.score - score).to_equal(10_000)


def describe_cluster_bombs():  # MPF: cluster_bombs_a and cluster_bombs_b
    CLUSTER_A = ("l_rollover_top_1", "l_rollover_top_4", "l_rollover_top_7")
    CLUSTER_B = ("l_rollover_top_2", "l_rollover_top_3", "l_rollover_top_5", "l_rollover_top_6")
    ORANGE = (255, 128, 0)

    def it_lights_cluster_a_as_each_ball_starts(game):
        game.start_game()
        expect([color(game, light) for light in CLUSTER_A]).to_equal([ORANGE] * 3)
        expect([color(game, light) for light in CLUSTER_B]).to_equal([OFF] * 4)

    def it_hands_over_to_cluster_b_after_8_seconds_and_back(game):
        game.start_game()
        game.advance(8)
        expect([color(game, light) for light in CLUSTER_B]).to_equal([ORANGE] * 4)
        expect([color(game, light) for light in CLUSTER_A]).to_equal([OFF] * 3)
        game.advance(8)
        expect(game.lights("l_rollover_top_1")).to_have_color(ORANGE)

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
        lose_ball(game)
        expect(game.player.ball).to_equal(2)
        expect(game.lights("l_rollover_top_1")).to_have_color(ORANGE)


# MPF: the explosion_bonus counter and modes, explosion_multiplier
def describe_explosion_bonus():
    BLUE, WHITE = (0, 41, 222), (255, 255, 255)

    def _advance(game, times):
        game.switch("s_stationary_advance_bonus", times=times)

    def it_shows_the_count_on_the_explosion_lights(game):
        game.start_game()
        expect(game.lights("l_explosion_1")).to_have_color(OFF)
        _advance(game, 3)
        lights = [color(game, f"l_explosion_{n}") for n in (1, 2, 3, 4)]

        expect(lights).to_equal([WHITE, WHITE, BLUE, OFF])

    def it_is_advanced_by_lit_cluster_bombs_too(game):
        game.start_game()
        game.switch("s_rollover_top_1")                       # cluster A is lit
        expect(game.lights("l_explosion_1")).to_have_color(BLUE)

    def it_adds_1000_an_advance_as_the_ball_ends(game):
        game.start_game()
        _advance(game, 3)
        score = game.player.score
        lose_ball(game)
        expect(game.game.players[0].score - score).to_equal(3000)

    def it_stops_at_10_advances(game):
        game.start_game()
        _advance(game, 12)
        expect(game).to_have_posted("explosion_bonus_complete", times=1)
        expect(game.lights("l_explosion_10")).to_have_color(BLUE)
        score = game.player.score
        lose_ball(game)
        expect(game.game.players[0].score - score).to_equal(10000)

    def it_is_10_times_as_much_once_the_gun_lights_the_multiplier(game):
        plunged(game)
        _advance(game, 2)
        game.switch("s_kicker_gun")   # 5,000 from base, and the multiplier
        expect(game.lights("l_bonus_multiplier")).to_have_color((255, 0, 0))
        game.advance(2)                                       # the gun kicks the ball back out
        score = game.player.score
        lose_ball(game)
        expect(game.game.players[0].score - score).to_equal(20000)

    def it_starts_over_each_ball(game):
        game.start_game()
        _advance(game, 3)
        lose_ball(game)
        expect(game.lights("l_explosion_1")).to_have_color(OFF)
        score = game.player.score
        lose_ball(game)
        expect(game.game.players[0].score - score).to_equal(0)

    def it_gives_nothing_after_a_tilt(game):
        game.start_game()
        _advance(game, 3)
        score = game.player.score
        game.game.tilted = True
        lose_ball(game)
        expect(game.game.players[0].score - score).to_equal(0)


def describe_replay():  # vukery's built-in, with COMBAT's score and screen
    def it_awards_an_extra_ball_at_290000_and_knocks(game):
        game.start_game()
        game.machine.modes["base"].score(289_000)
        game.advance()
        expect(game.player.extra_balls).to_equal(0)                # none at 250,000 now
        expect(game.coils("c_knocker")).not_to_have_pulsed()

        game.switch("s_stationary_thousand")
        expect(game.player.extra_balls).to_equal(1)
        expect(game.coils("c_knocker")).to_have_pulsed(times=1)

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
        lose_ball(game)
        expect(game.player.ball).to_equal(1)  # the same ball number, again
        expect(game).to_have_posted("ball_started", times=2)

    # the playfield: "SAME PLAYER SHOOTS AGAIN when lit"
    def it_lights_shoot_again_until_the_extra_ball_is_played(game):
        plunged(game)
        game.advance(13)                                        # the ball save is over
        expect(game.lights("l_shoots_again")).to_have_color(OFF)

        game.machine.modes["base"].score(300_000)
        game.advance()
        expect(game.lights("l_shoots_again")).to_have_color((255, 165, 0))

        lose_ball(game)                                        # now it's the extra ball
        game.advance(1)
        expect(game.player.extra_balls).to_equal(0)
        expect(game.lights("l_shoots_again")).to_have_color(OFF)

    def it_saves_the_game_ending_callout_for_the_last_ball_played(game):
        game.machine.settings.set("balls_per_game", 1)
        plunged(game)
        game.player.extra_balls = 1
        lose_ball(game)
        expect(game).to_have_played("ball_ending_pool", times=1)
        expect(game).not_to_have_played("game_ending_pool")

        game.advance(1)                                         # the extra ball, then it's over
        lose_ball(game)
        expect(game).to_have_played("game_ending_pool", times=1)

    def it_calls_out_one_the_end_of_ball_bonus_wins(game):
        plunged(game)
        game.switch("s_stationary_advance_bonus", times=10)    # a bonus of 10,000
        game.player.score = 285_000
        lose_ball(game)
        expect(game).to_have_posted("ball_started", times=2)
        expect(game.player.ball).to_equal(1)
        expect(game).to_have_played("extra_ball", times=1)
        expect(game.coils("c_knocker")).to_have_pulsed(times=1)
