"""Whole games, start to game over, played only with switches, the way a player would.

The other specs each start where their rule does. These go the long way round, so a mode that
leaves something behind for the next one, or a ball that goes missing between them, shows up.
Chance is seeded: the same game every time.
"""

from vukery.testing import expect

SEED = 1977
INLANES = ("s_rollover_advance_hole_1", "s_rollover_advance_hole_2")


def _wait_for(game, is_there, most=60):
    """Let time go by until ``is_there()``, for at most ``most`` seconds."""
    waited = 0.0
    while not is_there() and waited < most:
        game.advance(0.5)
        waited += 0.5
    expect(is_there()).to_be_true()


def _plunge(game, ball):
    """Ball ``ball`` gets to the shooter lane, and goes."""
    _wait_for(game, lambda: game.game and game.player.ball == ball)
    _wait_for(game, lambda: game.machine.switches["s_shooter_lane"].state == 1)
    game.plunge()
    game.advance(1)


def _lose(game):
    """The ball's gone, for good: down the middle with no save left."""
    game.drain(is_saved=False)


def _game_over(game):
    """Each sailor who makes the high scores signs them (start, three times), then the start
    screen."""
    for _ in range(600):
        if game.mode("start_screen").active:
            return
        if game.scene() == "enter_initials":
            game.switch("s_start", times=3)
        game.advance(0.5)
    expect(game.mode("start_screen").active).to_be_true()


def describe_a_whole_game():
    def it_goes_from_start_to_game_over_through_multiball(game):
        game.random(seed=SEED)
        game.switch("s_start")
        _plunge(game, ball=1)

        game.switch(*INLANES, times=5)                    # the missile, full
        game.switch("s_kicker_missile")                   # 50,000, and flash score
        expect(game).to_have_posted("hole_score_redeem_max", times=1)
        expect(game.mode("flash_score").active).to_be_true()
        game.advance(2)

        game.switch("s_drop_target", times=5)             # laser bombs
        expect(game.mode("bombs_dropped").active).to_be_true()
        game.switch("s_kicker_gun")                       # the gun locks it: multiball
        expect(game.mode("multiball").active).to_be_true()
        _wait_for(game, lambda: game.machine.switches["s_shooter_lane"].state == 1)
        game.plunge()
        game.switch("s_rollover_top_1")                   # in play: the gun lets go
        expect(game.coils("c_kicker_gun")).to_have_pulsed(times=1)

        game.switch("s_rollover_advance_hole_1", times=10)
        before = game.player.score
        game.switch("s_kicker_missile")                   # double in multiball
        expect(game.player.score - before).to_equal(100_000)
        game.advance(2)

        _lose(game)
        _wait_for(game, lambda: not game.mode("multiball").active)
        expect(game.game.balls_in_play).to_equal(1)

        game.switch("s_stationary_advance_bonus", times=3)
        _lose(game)
        expect(game.mode("bonus").active).to_be_true()

        for ball in (2, 3):
            _plunge(game, ball)
            game.switch("s_spinner", times=20)
            _lose(game)

        _game_over(game)
        expect(game).to_have_posted("high_score_enter_initials")   # 100,000 and more
        expect(game.game).to_be_none()
        expect(game.machine.ball_devices["bd_trough"].balls).to_equal(2)

    def it_takes_turns_with_two_players(game):
        game.random(seed=SEED)
        game.switch("s_start", times=2)
        players = game.game.players
        expect(len(players)).to_equal(2)

        for ball in (1, 2, 3):
            for number in (1, 2):
                _plunge(game, ball=ball)
                expect(game.player.number).to_equal(number)
                game.switch("s_kicker_gun")               # 5,000
                game.advance(2)
                _lose(game)

        _game_over(game)
        for player in players:
            expect(player.score).to_be_greater_than(14_999)   # 5,000 from the gun, every ball
