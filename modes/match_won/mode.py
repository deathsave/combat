"""Match won: a moment after a matching number is drawn, a knock, and who won."""

from vukery import Mode

from .scenes import match_won

SUSPENSE = 1.5   # seconds to look at the number first


class MatchWon(Mode):
    priority = 450            # over the match itself (400)
    start_on = "match_has_match"
    stop_on = "mode_match_stopped"
    is_game = False         # it runs as the game ends
    scenes = (match_won,)

    def cue(self, cue):         # vuk me's mode list, and game.cue in specs: player 1 matched
        cue.start_game()
        cue.post("match_has_match", winner_number=30, match_number0=30)

    def mode_start(self, winner_number=0, **numbers):
        players = range(1, self.machine.game.max_players + 1)
        winners = [
            str(player)
            for player in players
            if numbers.get(f"match_number{player - 1}") == winner_number
        ]

        self.publish(players=" + ".join(winners))
        self.delay("won", SUSPENSE, self.celebrate)

    def celebrate(self):
        self.pulse("c_knocker")
        self.play_sound("missile_advance_3_sfx")
        self.show_scene(match_won)
