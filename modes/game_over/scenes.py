"""Game over's screens: MPF's game_over widget and the high_scores_scroll_dmd show.

Each of the four scrolls is a scene with the same base inside it (GAME OVER
and every player's score), since a display shows one scene at a time.
"""

from vukery.media.scenes import Scene, Text, scene

RED, YELLOW, BLUE = "ff6242", "f9ed32", "99ccff"   # MPF: named_colors
SCROLL_SECONDS = 10      # MPF: wide_scroll_left, from x 4200 to -4200
START, END = 2.2, -2.2   # one and a bit display widths either side of the middle


def base():
    """GAME OVER (pulsate_slow) and each player's score in a corner."""
    game_over = Text("GAME OVER", y=0.65, size=0.17, color=RED)

    return Scene(
        game_over.blinks(every=0.5, fade=True),
        Text("{players[1].score:02,}", x=0.05, y=0.9, size=0.1, color=YELLOW, anchor="left"),
        Text("{players[2].score:02,}", x=0.95, y=0.9, size=0.1, color=YELLOW, anchor="right"),
        Text("{players[3].score:02,}", x=0.05, y=0.1, size=0.1, color=YELLOW, anchor="left"),
        Text("{players[4].score:02,}", x=0.95, y=0.1, size=0.1, color=YELLOW, anchor="right"),
    )


def _scroll(text, size, color, y=0.4):
    line = Text(text, x=START, y=y, size=size, color=color)

    return Scene(base(), line.moves(x=END, seconds=SCROLL_SECONDS))


@scene
def grand_champion():
    champion = (
        "{high_score.score1_label}    "
        "{high_score.score1_name}: {high_score.score1_value:02,}"
    )

    return _scroll(champion, 0.19, BLUE, y=0.42)


@scene
def high_scores():
    entries = [
        f"{{high_score.score{i}_name}}: {{high_score.score{i}_value:02,}}"
        for i in range(2, 6)
    ]

    return _scroll("   ".join(entries), 0.14, BLUE)


@scene
def multiball_champions():
    entries = [
        f"{{high_score.multiball_score{i}_label}} {{high_score.multiball_score{i}_name}}: "
        f"{{high_score.multiball_score{i}_value:02,}}"
        for i in (1, 2)
    ]

    return _scroll("      ".join(entries), 0.15, BLUE)


@scene
def credits():
    thanks = "Saved by Pinball Plaid & Death Save Pinball Cult. Music by Flannel. SFX by Raphael."

    return _scroll(thanks, 0.125, RED)


SCROLLS = (grand_champion, high_scores, multiball_champions, credits)
