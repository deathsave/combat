"""The maintenance mode."""

from playing import lose_ball, plunged
from vukery.testing import expect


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
        lose_ball(game)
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
        plunged(game)
        for ball in range(1, 6):
            expect(game.player.ball).to_equal(ball)
            expect(game).not_to_have_played("game_ending_pool")
            lose_ball(game)
            game.advance(3)
        expect(game).to_have_played("game_ending_pool", times=1)
        expect(game).to_have_posted("game_ending", times=1)
