"""The sounds and the callouts."""

import pytest
from playing import lose_ball, plunged
from vukery.testing import expect


def describe_sounds():  # MPF: the sound_player sections; config/sounds.yaml
    def _music_start(game):
        return [m["start_at"] for m in game.display.played if m["sound"] == "base_bgm"]

    def it_plays_the_attract_music_between_games(game):
        expect(game).to_have_played("attract_bgm")

    def it_plays_the_base_music_from_further_in_each_ball(game):
        game.start_game()
        lose_ball(game)
        expect(_music_start(game)).to_equal([0, 50])

    def it_plays_the_sea_under_the_music_every_ball(game):
        game.start_game()
        expect(game).to_have_played("base_bgm", times=1)
        expect(game).to_have_played("base_ambience", times=1)
        lose_ball(game)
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
        lose_ball(game)
        game.advance(1)
        game.machine.set_switch("s_shooter_lane", 0)    # ball 2 plunged
        game.advance()
        expect(game).to_have_played("playfield_active_ball_1", times=1)

    def it_calls_out_the_end_of_a_ball_and_of_the_game(game):
        game.start_game()
        lose_ball(game)
        expect(game).to_have_played("ball_ending_pool", times=1)
        lose_ball(game)
        lose_ball(game)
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
        plunged(game)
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
            plunged(game)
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
            plunged(game)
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
