"""Takes the docs' pictures of the display (docs/images/screens): plays the game to each moment in
the simulator, and saves what the machine's display draws there. Run it after changing a screen:

    uv run python scripts/screenshots.py            # all of them
    uv run python scripts/screenshots.py missile multiball        # some
"""

import subprocess
import sys
import tempfile
from pathlib import Path

import pyglet
from vukery.mc.app import FontBook, ImageBook, draw
from vukery.testing import GameRig

GAME = Path(__file__).parents[1]
OUT = GAME / "docs" / "images" / "screens"
DISPLAY, WIDTH, HEIGHT = "dmd", 640, 240          # the docs show them this wide
MOMENTS = {}
# taken at once: what moves would be gone
MOVING = (
    "attract",
    "laser-bombs",
    "missile-launch",
    "missile-doubled",
    "sonar",
    "high-score-card",
    "high-score-torn",
)


def moment(function):
    """A picture, named for its function."""
    MOMENTS[function.__name__.strip("_").replace("_", "-")] = function
    return function



def plunged(game, players=1):
    game.start_game(players=players)
    game.settle()
    game.switch("s_shooter_lane", state="inactive")
    game.machine.ball_saves["default"].disable()


def play(game, score, players=1):
    plunged(game, players=players)
    game.player.score = score


def hit(game, *switches):
    for switch in switches:
        game.switch(switch)
        game.advance(0.1)


def drop_the_bombs(game):
    hit(game, *["s_drop_target"] * 5)


# --- the moments


@moment
def attract(game):
    last_game = {"score1": "31,200", "score2": "48,570", "score3": "9,810", "score4": "112,310"}
    game.machine.modes["scoreboard"].publish(best="186,400", **last_game)
    game.advance(2.15)                # the title scrolls by: all of it's on now


@moment
def score(game):
    play(game, score=23_450)
    game.advance(0.5)


@moment
def four_players(game):
    play(game, score=23_450, players=4)
    for number, points in ((2, 118_300), (3, 64_720), (4, 9_850)):
        game.machine.game.players[number - 1].score = points
    game.advance(0.5)


@moment
def bombs(game):
    play(game, score=31_200)
    hit(game, *["s_drop_target"] * 3)


@moment
def laser_bombs(game):
    play(game, score=36_900)
    drop_the_bombs(game)
    game.advance(0.4)


@moment
def missile(game):
    play(game, score=42_600)
    hit(game, *["s_stationary_advance_hole_score"] * 7)


@moment
def missile_ready(game):
    play(game, score=48_100)
    hit(game, *["s_stationary_advance_hole_score"] * 10)


@moment
def sonar(game):
    play(game, score=46_300)
    hit(game, *["s_stationary_advance_hole_score"] * 9)
    game.advance(2.4)                 # the radar's sweep round to the blip


@moment
def missile_launch(game):
    play(game, score=48_100)
    hit(game, *["s_stationary_advance_hole_score"] * 10, "s_kicker_missile")
    game.advance(0.5)


@moment
def missile_doubled(game):
    play(game, score=212_400)
    game.post("bombs_complete")
    game.advance(4)
    game.post("ball_hold_gun_multi_full")
    game.advance(3)
    hit(game, *["s_stationary_advance_hole_score"] * 7, "s_kicker_missile")
    game.advance(0.55)        # a red flash, with X2


@moment
def explosion_bonus(game):
    play(game, score=57_300)
    hit(game, *["s_stationary_advance_bonus"] * 6)


@moment
def explosion_bonus_x10(game):
    play(game, score=74_800)
    hit(game, "s_kicker_gun", *["s_stationary_advance_bonus"] * 8)


@moment
def bonus(game):
    play(game, score=57_300)
    hit(game, *["s_stationary_advance_bonus"] * 7, "s_kicker_gun")
    game.advance(2)                   # the gun kicks the ball back out
    game.machine.game.end_ball()
    game.advance(1.2 * 3 + 0.1)       # counted out, and X10


@moment
def flash_score(game):
    play(game, score=66_500)
    hit(game, "s_kicker_gun")
    game.advance(3)


@moment
def multiball(game):
    play(game, score=142_000)
    game.post("bombs_complete")
    game.advance(4)
    game.post("ball_hold_gun_multi_full")
    game.advance(3)


@moment
def ball_saved(game):
    game.start_game()
    game.settle()
    game.switch("s_shooter_lane", state="inactive")
    game.advance(3)
    game.player.score = 3_200
    game.drain()


@moment
def high_score_card(game):
    play(game, score=48_100)
    game.player.score = 152_400       # past RIA's 150,000
    game.advance(0.9)                 # the ship's mast over the card


@moment
def high_score_torn(game):
    high_score_card(game)
    game.advance(0.3)                 # the ship's through, the pieces flying


@moment
def high_score_passed(game):
    high_score_card(game)
    game.advance(2.2)


@moment
def replay(game):
    play(game, score=285_000)
    game.player.score = 291_400


def end_game(game, *picks):
    """A two-player game's end, with what the match draws."""
    game.random(*picks)
    game.machine.settings.set("balls_per_game", 1)
    game.start_game(players=2)
    for points in (48_210, 31_770):
        game.player.score = points
        game.machine.ball_saves["default"].disable()
        game.drain()


@moment
def match(game):
    end_game(game, False, 40)


@moment
def match_won(game):
    end_game(game, True, 70)
    game.advance(1.5)


@moment
def tilt_warning(game):
    play(game, score=51_000)
    hit(game, "s_tilt")


@moment
def tilt(game):
    play(game, score=51_000)
    for _ in range(3):
        game.switch("s_tilt")
        game.advance(1)



# --- taking them


class Camera:
    def __init__(self):
        self.window = pyglet.window.Window(WIDTH, HEIGHT, visible=False)
        self.fonts, self.images = FontBook(), ImageBook()
        self.raw = Path(tempfile.mkdtemp()) / "screen.png"

    def take(self, game, path):
        for _ in range(2):            # the first draw loads the pictures
            pyglet.clock.tick()
            self.window.dispatch_events()
            draw(self.window, game.display, DISPLAY, self.fonts, self.images)
            drawn = pyglet.image.get_buffer_manager().get_color_buffer()
            drawn.save(str(self.raw))
            self.window.flip()
        shrink(self.raw, path)


def wait_for_the_words(game):
    """Blinking words fade in and out: go on to when they're all the way in."""
    def seen():
        return sum(text.opacity for text in game.display.texts(DISPLAY))

    brightest = 0
    for _ in range(50):               # a second: any blink in full
        brightest = max(brightest, seen())
        game.advance(0.02)
    for _ in range(50):
        if seen() >= brightest * 0.98:
            return
        game.advance(0.02)


def shrink(raw, path):
    """A Mac's screen draws it at twice the size, and a PNG is over a megabyte."""
    scale = f"scale={WIDTH}:{HEIGHT}:flags=lanczos"
    command = ["ffmpeg", "-v", "error", "-y", "-i", raw, "-vf", scale, "-q:v", "3", path]
    subprocess.run(command, check=True)


def main(names):
    if unknown := set(names) - set(MOMENTS):
        sys.exit(f"No picture named {', '.join(sorted(unknown))}. There are: {', '.join(MOMENTS)}")

    OUT.mkdir(parents=True, exist_ok=True)
    camera = Camera()
    for name in names or MOMENTS:
        game = GameRig(GAME)
        try:
            MOMENTS[name](game)
            if name not in MOVING:
                wait_for_the_words(game)
            camera.take(game, OUT / f"{name}.jpg")
        finally:
            game.stop()
        print(name)


if __name__ == "__main__":
    main(sys.argv[1:])
