"""The end-of-ball bonus: the bonus esplosione, counted out."""

from playing import BONUS_SECONDS, OFF, bonus_paid, lose_ball, plunged
from vukery.testing import expect

WHITE, BLUE, RED = (255, 255, 255), (0, 41, 222), (255, 0, 0)


def _advance(game, times):
    game.switch("s_stationary_advance_bonus", times=times)


def _gun(game):
    game.switch("s_kicker_gun")   # 5,000 from base, and the multiplier
    game.advance(2)               # the gun kicks the ball back out


def _ball_ends(game):
    """The ball's over, this moment: the bonus starts."""
    game.machine.game.end_ball()
    game.advance()


def _shown(game):
    values = game.display.values["bonus"]
    return [values["title"], values["points"], values["sum"]]


def describe_bonus_esplosione():
    def it_pays_1000_an_advance_as_the_ball_ends(game):
        plunged(game)
        _advance(game, 3)
        score = game.player.score
        bonus_paid(game)
        expect(game.game.players[0].score - score).to_equal(3000)

    def it_pays_10000_at_most(game):
        plunged(game)
        _advance(game, 12)
        score = game.player.score
        bonus_paid(game)
        expect(game.game.players[0].score - score).to_equal(10_000)

    def it_is_10_times_as_much_once_the_gun_lights_the_multiplier(game):
        plunged(game)
        _advance(game, 2)
        _gun(game)
        score = game.player.score
        bonus_paid(game)
        expect(game.game.players[0].score - score).to_equal(20_000)

    def it_holds_the_next_ball_until_its_counted_out(game):
        plunged(game)
        _advance(game, 3)
        lose_ball(game)
        expect(game).to_have_posted("ball_started", times=1)
        expect(game.scene()).to_equal("bonus_esplosione")

        game.advance(BONUS_SECONDS)
        expect(game).to_have_posted("ball_started", times=2)

    def it_skips_straight_on_without_an_advance(game):
        plunged(game)
        _gun(game)
        lose_ball(game)
        expect(game).not_to_have_posted("bonus_start")
        expect(game).to_have_posted("ball_started", times=2)

    def it_gives_nothing_after_a_tilt(game):
        plunged(game)
        _advance(game, 3)
        score = game.player.score
        game.game.is_tilted = True
        bonus_paid(game)
        expect(game.game.players[0].score - score).to_equal(0)


def describe_counting_it_out():
    def it_shows_the_lights_still_lit_first(game):
        plunged(game)
        _advance(game, 3)
        _ball_ends(game)
        lights = [game.lights(f"l_explosion_{n}").current_color() for n in (1, 2, 3, 4)]
        expect(lights).to_equal([WHITE, WHITE, BLUE, OFF])
        expect(_shown(game)).to_equal(["BONUS ESPLOSIONE", "0", ""])

    def it_puts_the_lights_out_one_by_one_as_it_counts(game):
        plunged(game)
        _advance(game, 3)
        _ball_ends(game)
        game.advance(1.2)                     # the first line
        expect(_shown(game)).to_equal(["BONUS ESPLOSIONE", "0", "3 × 1,000"])

        game.advance(0.09)
        expect(_shown(game)[1]).to_equal("1,000")
        expect(game.lights("l_explosion_3")).to_have_color(OFF)
        expect(game.lights("l_explosion_2")).to_have_color(BLUE)

        game.advance(0.2)
        expect(_shown(game)[1]).to_equal("3,000")
        expect(game.lights("l_explosion_1")).to_have_color(OFF)
        expect(game).to_have_played("bullet_ping_pool", times=3)

    def it_multiplies_with_a_bang(game):
        plunged(game)
        _advance(game, 2)
        _gun(game)
        _ball_ends(game)
        expect(game.lights("l_bonus_multiplier")).to_have_color(RED)

        game.advance(1.2 * 3 + 0.05)          # the line, the subtotal, then the multiplier
        expect(_shown(game)).to_equal(["X10", "20,000", "2,000 × 10"])
        expect(game).to_have_played("gun_explosion_sfx")

    def it_lands_the_total(game):
        plunged(game)
        _advance(game, 2)
        _ball_ends(game)
        game.advance(1.2 * 2 + 0.05)
        expect(_shown(game)).to_equal(["TOTALE", "2,000", ""])
        expect(game).to_have_played("explosion_pool")

    def it_counts_the_rest_at_once_when_both_flippers_hurry_it(game):
        plunged(game)
        _advance(game, 10)
        _ball_ends(game)
        game.advance(1.25)
        game.post("flipper_cancel")
        expect(_shown(game)).to_equal(["TOTALE", "10,000", ""])

        game.advance(1)                       # after the total's flash
        expect(game.lights("l_explosion_1")).to_have_color(OFF)

    def it_stops_counting_the_lights_out_once_its_hurried(game):
        plunged(game)
        _advance(game, 10)
        _ball_ends(game)
        game.advance(1.25)
        game.post("flipper_cancel")
        pings = game.times_played("bullet_ping_pool")
        game.advance(3)
        expect(game.times_played("bullet_ping_pool")).to_equal(pings)   # one ping a light
