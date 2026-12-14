"""Laser-guided bombs."""

from playing import OFF, lose_ball, plunged
from vukery.testing import expect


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
        expect(game.lights("l_special")).to_have_color((255, 0, 0))

    def it_scores_20000_for_the_torpedo_and_ends(game):
        game.start_game()
        _drop_all(game)
        game.switch("s_stationary_special")
        expect(game.player.score).to_equal(5000 + 20000)
        expect(game.mode("bombs_dropped")).to_be_stopped()
        expect(game.lights("l_special")).to_have_color(OFF)

    def it_resets_the_drop_targets_when_it_ends(game):
        game.start_game()
        _drop_all(game)
        game.switch("s_stationary_special")
        expect(game.coils("c_drop_target")).to_have_pulsed(times=2)  # at ball start, and now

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
        lose_ball(game)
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
        lose_ball(game)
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
        plunged(game)
        _drop_all(game)
        game.switch("s_kicker_gun")
        expect(game.mode("multiball")).to_be_running()
        expect(game.player.score).to_equal(5000 + 5000)
        expect(game.lights("l_bonus_multiplier")).to_have_color((255, 0, 0))
