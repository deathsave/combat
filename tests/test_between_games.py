"""Between games: the start screen, game over, the scoreboard, the match and the high scores."""

from playing import BLUE, COMBAT, NAMES, OFF, lose_ball, plunged, title
from vukery.testing import GameRig, expect


def describe_at_power_on():
    def it_shows_the_title_and_who_saved_it(game):  # MPF: the attract widgets
        expect(game.mode("attract")).to_be_running()
        expect(game.screen()).to_equal(title())

    def it_scrolls_the_title_to_the_right(game):  # MPF: scroll_right, every 4 seconds
        x = game.display.texts("dmd")[0].x
        game.advance(1)
        expect(game.display.texts("dmd")[0].x).to_be_greater_than(x)

    def it_pulsates_who_saved_it(game):  # MPF: pulsate_slow
        game.advance(0.5)
        expect(game.screen()).to_equal([line for line in title() if line not in NAMES])

    def it_has_two_balls_in_the_trough(game):
        expect(game.machine.trough().balls).to_equal(2)

    # as MPF's attract mode did
    def it_plays_mpfs_attract_light_shows(game):
        expect(game.lights("l_hole_score_lane_1")).to_have_color((255, 0, 0))   # starts red
        expect(game.lights("l_rollover_top_1")).to_have_color((255, 128, 0))   # outer ones first
        expect(game.lights("l_rollover_top_7")).to_have_color((255, 128, 0))
        game.advance(0.3)
        expect(game.lights("l_rollover_top_2")).to_have_color((255, 128, 0))   # then they swap in
        expect(game.lights("l_rollover_top_1")).to_have_color(OFF)

    def it_chases_the_bumper_rings_in_turn(game):   # flash score's bumper_chase
        expect(game.lights("l_bumper1_1")).to_have_color(BLUE)
        expect(game.lights("l_bumper1_2")).to_have_color(OFF)
        game.advance(0.98)   # mid-row: a lap is 24 rows of 0.04 s
        expect(game.lights("l_bumper2_1")).to_have_color(BLUE)
        expect(game.lights("l_bumper2_2")).to_have_color(OFF)

    def it_stops_the_attract_shows_when_a_game_starts(game):
        game.start_game()
        # (1 is cluster bombs', lit as the ball starts)
        expect(game.lights("l_rollover_top_2")).to_have_color(OFF)
        expect(game.lights("l_explosion_7")).to_have_color(OFF)


def describe_game_over():  # MPF: the game_over mode and high_scores_scroll_dmd
    def _three_balls(game, targets=0):
        game.start_game()
        game.switch("s_drop_target_behind", times=targets)   # 500 each
        for _ in range(3):
            lose_ball(game)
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
        expect(game.screen()).to_equal(title("00"))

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
            lose_ball(game)
        game.advance(5)                                        # the match
        game.switch("s_start")                                 # skips game over
        expect(game.game).to_be_none()

    def it_keeps_the_last_games_scores_in_their_corners(game):
        _play(game, 31_200, 4_570, 0, 12_310)
        last = ["31,200", "4,570", "00", "12,310"]
        expect(game.screen()).to_equal(title(*last, best="31,200"))

        during = [(text.x, text.y) for text in game.display.texts("dmd")[-4:]]
        game.start_game(players=4)
        expect([(text.x, text.y) for text in game.display.texts("dmd")[-4:]]).to_equal(during)

    def it_clears_the_corners_of_players_who_werent_in_the_last_game(game):
        _play(game, 31_200, 4_570)
        _play(game, 2_000)
        expect(game.screen()).to_equal(title("2,000", best="31,200"))

    def it_starts_todays_best_over_when_the_day_does(game):
        _play(game, 31_200)
        game.machine.variables.set("best_today_date", "1977-06-01")
        game.advance(60)
        expect(game.screen()).to_equal(title("31,200"))

        _play(game, 2_000)                                     # yesterday's doesn't count
        expect(game.screen()).to_equal(title("2,000", best="2,000"))

    def it_remembers_both_after_a_restart(game, tmp_path):
        first = GameRig(COMBAT, data_dir=tmp_path)
        _play(first, 31_200, 4_570)
        first.stop()

        second = GameRig(COMBAT, data_dir=tmp_path)
        expect(second.screen()).to_equal(title("31,200", "4,570", best="31,200"))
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
            lose_ball(game)

    def it_draws_a_number_before_game_over(game):
        game.random(False, 40)
        _ends(game, 12_310, 9_770)
        expect(game.screen()).to_equal(["Numero fortunato", "40", "10  70"])
        expect(game.mode("game_over")).to_be_stopped()

        game.advance(5)
        expect(game.mode("game_over")).to_be_running()
        expect(game.coils("c_knocker")).not_to_have_pulsed()

    def it_knocks_and_says_who_won(game):
        game.random(True, 70)
        _ends(game, 12_370, 9_810, 4_570)
        expect(game.scene()).to_equal("match")
        expect(game.coils("c_knocker")).not_to_have_pulsed()        # a moment to look at it

        game.advance(1.5)
        expect(game.screen()).to_equal(["70: Hai vinto!", "Marinaio 1 + 3"])
        expect(game.coils("c_knocker")).to_have_pulsed(times=1)

        game.advance(3.5)
        expect(game.scene()).to_equal("grand_champion")
        expect(game.mode("match_won")).to_be_stopped()


def describe_high_score():  # vukery's built-in, with COMBAT's tables (MPF: high_score.yaml)
    def it_asks_for_initials_in_italian_when_a_score_makes_the_table(game):
        plunged(game)
        game.switch("s_kicker_gun", times=11)                 # 55,000, past BAT's 50,000
        game.advance(2)                                        # the gun kicks the ball back out
        for _ in range(3):
            lose_ball(game)
        expect(game.screen()[:2]).to_equal(["MARINAIO 1", "PUNTEGGIO ELEVATO 4"])

    def it_shows_the_award_over_game_over_then_both_end(game):
        plunged(game)
        game.switch("s_kicker_gun", times=11)
        game.advance(2)
        for _ in range(3):
            lose_ball(game)
        game.switch("s_start", times=4)                       # AAA, then END
        expect(game.screen()).to_equal(["AAA", "55,000", "PUNTEGGIO ELEVATO 4"])
        game.advance(4)
        expect(game.scene()).to_equal("match")                # then the match
        game.advance(5)
        expect(game.scene()).to_equal("grand_champion")
        game.advance(92.5)
        expect(game.game).to_be_none()

    def it_ends_the_game_after_a_grand_champions_initials(game):   # it went black, then nothing
        game.start_game(players=2)
        game.settle()
        game.plunge()
        game.switch("s_kicker_gun", times=33)                 # 165,000: the grand champion
        game.advance(2)
        for _ in range(6):                                     # three balls each
            lose_ball(game)
        game.switch("s_start", times=4)                       # AAA, END: the award (4 s), the match
        game.advance(4 + 5)
        expect(game.scene()).not_to_be_none()                 # not a black screen
        expect(game).to_have_played("high_score_bgm", times=1)  # game over began
        game.advance(93)
        expect(game.game).to_be_none()

    def it_plays_the_multiball_music_until_the_scores_are_in_then_game_over(game):
        plunged(game)
        game.switch("s_kicker_gun", times=11)
        game.advance(2)
        for _ in range(3):
            lose_ball(game)
        expect(game).to_have_played("multiball_bgm", times=1)
        expect(game).not_to_have_played("high_score_bgm")
        game.advance(30)                                       # taking their time
        expect(game).not_to_have_played("high_score_bgm")
        expect(game.scene()).not_to_equal("grand_champion")

        game.switch("s_start", times=4)                       # AAA, END: the award (4 s), the match
        game.advance(4 + 5)
        expect(game).to_have_played("high_score_bgm", times=1)
        playing = [m["sound"] for m in game.machine.media.playing()]
        expect(playing).not_to_contain("multiball_bgm")
        expect(game.scene()).to_equal("grand_champion")
        game.advance(92)
        expect(game.game).not_to_be_none()                     # game over's song, in full
        game.advance(0.5)
        expect(game.game).to_be_none()
