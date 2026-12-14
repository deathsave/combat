"""Getting the game to where a spec starts, and what several of them look for."""

from pathlib import Path

COMBAT = Path(__file__).parents[1]

OFF = (0, 0, 0)
WHITE = (255, 255, 255)
BLUE = (0, 41, 222)    # flash score's blue, 0029DE

# along the top of the score: each badge twice, a steady plate and one that flashes over it
LABELS = ("FLASH SCORE", "LASER BOMBS", "MULTIBALL", "BONUS X10")
BADGES = [label for label in LABELS for _ in (1, 2)]

NAMES = ["Saved by Pinball Plaid", "& Death Save Pinball Cult"]


def title(*last_game, best="00"):
    """The start screen's words: the scores to beat, then the last game's, a corner each."""
    corners = [*last_game, "", "", "", ""][:4]
    to_beat = ["REPLAY AT", "290,000", "TODAY'S BEST", best]
    return ["Zaccaria « Combat »", *to_beat, *NAMES, *corners]


def plunged(game):
    """Start a game and shoot ball 1, so it's on the playfield (and can land in a kicker)."""
    game.start_game()
    game.settle()                                        # the shooter lane counts it first
    game.plunge()


def lose_ball(game):
    """The ball drains for good, whatever the ball save (on until 12 s of play) says."""
    game.drain(saves=False)


def color(game, light):
    return game.lights(light).current_color()
