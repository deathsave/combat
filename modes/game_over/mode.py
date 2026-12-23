"""Game over: every player's score, and the high scores scrolling by, for as long as the game over
song plays; then the game ends.

MPF: the game_over mode, started by a queue_relay_player on game_ending that
held the game's end until stop_game_over. Here will_use_wait_queue does that.

- It starts as the game ends, but after a high score: while players enter
  their initials (and see their awards), game_sounds plays the multiball
  music, and game over begins when high score is done.
- The match is first, too (modes/match/): it holds game_ending for 5 seconds.
- The song (high_score_bgm) plays once from the start, the scrolls go round,
  and game over ends with the song. Start ends it early.
"""

from vukery import Mode, on

from .scenes import SCROLL_SECONDS, SCROLLS

SONG_SECONDS = 92.4   # assets/sounds/high_score_bgm.ogg, once through


class GameOver(Mode):
    priority = 10                                  # as attract; high score (500) shows over it
    start_on = ("game_ending", "start_game_over")  # start_game_over: shift+o, for trying it
    will_use_wait_queue = True                          # the game ends when this mode stops
    is_game = False
    scenes = SCROLLS

    def cue(self, cue):         # vuk me's mode list, and game.cue in specs: shift+o's event
        cue.start_game()
        cue.post("start_game_over")

    def mode_start(self):
        # waits for the initials only while they're being entered: after the match, they're in,
        # and high_score_complete has been and gone (awards() still counts a grand champion's)
        high_score = self.machine.modes.modes.get("high_score")
        self.is_waiting = high_score is not None and self.is_running("high_score")

        if not self.is_waiting:
            self.begin()

    @on.event("high_score_complete")
    def high_score_done(self):
        if self.is_waiting:
            self.is_waiting = False
            self.begin()

    def begin(self):
        self.play_sound("high_score_bgm")
        self.stop(after=SONG_SECONDS)
        self.scroll(0)

    def scroll(self, index):
        """Each scroll in turn, round again, until the song ends (MPF: high_scores_scroll_dmd)."""
        self.show_scene(SCROLLS[index % len(SCROLLS)], seconds=SCROLL_SECONDS)
        self.delay("scroll", SCROLL_SECONDS, lambda: self.scroll(index + 1))

    @on.switch("s_start")
    def skip(self):
        if not self.is_waiting:   # start enters initials, until high score is done
            self.stop()
