"""High score, vukery's built-in mode with COMBAT's tables, labels and screens.

MPF: modes/high_score/config/high_score.yaml. Its code (a flag nothing read)
isn't needed. The music is played by game_sounds, as MPF's machine-wide
sound_player did, so it carries on through game over.
"""

from vukery.modes import HighScore

from .scenes import award, enter_initials


class CombatHighScore(HighScore):
    categories = {
        "score": [
            "AMMIRAGLIO",
            "PUNTEGGIO ELEVATO 1",
            "PUNTEGGIO ELEVATO 2",
            "PUNTEGGIO ELEVATO 3",
            "PUNTEGGIO ELEVATO 4",
        ],
        # TODO: passing one of these mid-game could get its own moment, as the score's will (a
        # boat tearing through the initials it passes: planned, for "score" only)
        "multiball_score": ["DUE PALLE CAMPIONE", "SECONDO DUE PALLE"],
    }
    defaults = {
        "score": [
            ("ZAC", 240_000),
            ("CAR", 200_000),
            ("RIA", 150_000),
            ("COM", 100_000),
            ("BAT", 50_000),
        ],
        "multiball_score": [("ZAC", 1_000), ("CAR", 500)],
    }
    enter_initials_seconds = 45
    award_seconds = 4
    look = HighScore.Look(enter_initials=enter_initials, award=award)
