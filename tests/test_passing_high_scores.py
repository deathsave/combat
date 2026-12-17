"""A high score passed mid-game: a battleship rams through it."""

from playing import plunged
from vukery.testing import expect

# the main table's defaults (modes/high_score/): ZAC 240,000 down to BAT 50,000
CHAMPION, FIFTH = 240_000, 50_000


def _score(game, points, player=None):
    (player or game.player).score = points
    game.advance()


def _values(game):
    return game.display.values["passing_high_scores"]


def describe_passing_high_scores():
    def it_shows_the_card_of_the_entry_passed(game):
        plunged(game)
        _score(game, FIFTH + 10)
        expect(game.scene()).to_equal("high_score_card")
        expect(game.screen()).to_equal(["PUNTEGGIO ELEVATO 4", "B", "A", "T", "50,000"])
        expect(game).to_have_played("ship_horn_sfx")

    def it_rams_through_it_then_strikes_it_out(game):
        plunged(game)
        _score(game, FIFTH + 10)
        game.advance(1)
        expect(game.scene()).to_equal("high_score_torn")
        expect(game).to_have_played("hull_tear_sfx")
        expect(game.lights("l_explosion_1")).to_have_color((255, 255, 255))

        game.advance(1.5)
        expect(game.scene()).to_equal("high_score_passed")
        expect(game.screen()).to_contain("SUPERATO DA MARINAIO 1")
        expect(game.screen()).to_contain("BAT  50,000")

        game.advance(2)
        expect(game.scene()).to_equal("score")

    def it_doesnt_pass_on_a_tie(game):
        plunged(game)
        _score(game, FIFTH)
        expect(game.scene()).to_equal("score")

    def it_passes_each_entry_once(game):
        plunged(game)
        _score(game, FIFTH + 10)
        game.advance(5)
        _score(game, FIFTH + 20)
        expect(game.scene()).to_equal("score")
        expect(game).to_have_played("ship_horn_sfx", times=1)

    def it_shows_the_best_of_several_passed_at_once(game):
        plunged(game)
        _score(game, 160_000)
        expect(_values(game)["label"]).to_equal("PUNTEGGIO ELEVATO 2")
        expect(_values(game)["entry"]).to_equal("RIA  150,000")

    def it_goes_gold_for_the_champion(game):
        plunged(game)
        _score(game, CHAMPION + 1)
        expect(_values(game)["label"]).to_equal("AMMIRAGLIO")
        game.advance(1)
        expect(game.lights("l_explosion_1")).to_have_color((0xFF, 0xB0, 0x00))
        expect(game).to_have_played("ship_horn_sfx", times=2)

    def it_tells_each_player_their_own(game):
        game.start_game(players=2)
        players = game.game.players
        _score(game, FIFTH + 10, players[0])
        game.advance(5)
        _score(game, FIFTH + 10, players[1])
        expect(game.scene()).to_equal("high_score_card")
        game.advance(2.5)
        expect(game.screen()).to_contain("SUPERATO DA MARINAIO 2")

    def it_leaves_the_multiball_table_alone(game):
        plunged(game)
        game.player.multiball_score = 1_000_000
        game.advance()
        expect(game.scene()).to_equal("score")
