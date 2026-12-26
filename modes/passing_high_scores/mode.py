"""Passing a high score mid-game: a player whose score goes past an entry in the main high score
table sees a battleship ram through it.

- The entry's card shows first: its label, its initials and its score, with the ship's horn, and
  its mast rising behind the card as it comes on out of the night.
- Then it rams through the card, head-on, tearing it in three, and the playfield flashes.
- Then the entry, struck out, and who passed it.
- Passing several at once (a big bonus, say) shows the best of them. The champion (AMMIRAGLIO) gets
  it all in gold, and the horn twice.

vukery's high score mode says when (`high_score_passed`): the table as it was when the game
started, each player passing each entry once, and a tie doesn't pass. New: COMBAT never had it, and
it scores nothing.
"""

from vukery import Mode, on

from .scenes import high_score_card, high_score_passed, high_score_torn
from .shows import rammed

TABLE = "score"         # the main one, not multiball_score (see modes/high_score/)
CARD_SECONDS = 1.0      # as long as assets/videos/ramming_approach.mp4
TORN_SECONDS = 1.5      # as long as assets/videos/ramming.mp4
PASSED_SECONDS = 2.0
INITIALS = 3            # a piece of the card each
FLASHES, CHAMPION_FLASHES = 3, 8
WHITE, GOLD = "white", "ffb000"


class PassingHighScores(Mode):
    priority = 600              # over the end-of-ball bonus (500), under the replay (900)
    start_on = "game_started"
    will_stop_on_ball_end = False    # a bonus at the end of a ball can pass one too

    scenes = (high_score_card, high_score_torn, high_score_passed)

    @on.event("high_score_passed")
    def ram(self, category, place, player_num, **entry):
        """`entry`: the place's label, name and value."""
        if category != TABLE:
            return
        self.publish_entry(player_num, **entry)
        self.champion = place == 1

        self.remove_scene(high_score_torn)
        self.remove_scene(high_score_passed)
        self.show_scene(high_score_card)
        self.play_sound("ship_horn_sfx")
        self.delay("torn", CARD_SECONDS, self._torn)

    def publish_entry(self, player_num, label, name, value):
        letters = name.ljust(INITIALS)[:INITIALS]
        self.publish(
            label=label,
            value=f"{value:,}",
            entry=f"{name}  {value:,}",
            player=f"MARINAIO {player_num}",
            **{f"letter{number}": letter for number, letter in enumerate(letters, start=1)},
        )

    def _torn(self):
        self.remove_scene(high_score_card)
        self.show_scene(high_score_torn, seconds=TORN_SECONDS)
        self.play_sound("hull_tear_sfx")
        if self.champion:
            self.play_sound("ship_horn_sfx")
            self.play_show(rammed(GOLD, CHAMPION_FLASHES), loops=0)
        else:
            self.play_show(rammed(WHITE, FLASHES), loops=0)
        self.delay("passed", TORN_SECONDS, self._passed)

    def _passed(self):
        self.show_scene(high_score_passed, seconds=PASSED_SECONDS)
