"""The light shows between games, MPF's attract's. Each loops on its own, so they drift apart."""

from vukery.shows import show, step

ORANGE, WHITE = "ff8000", "ffffff"

LANE_COLORS = (               # red to yellow, up the lanes
    "ff0000",
    "ff1900",
    "ff3300",
    "ff4d00",
    "ff6600",
    "ff8000",
    "ff9900",
    "ffb300",
    "ffcc00",
    "ffff00",
)
LANES = [f"l_hole_score_lane_{number}" for number in range(1, 11)]

EXPLOSION = (                 # from the bottom of the trough up, so the ship blows up
    ("l_explosion_7", "ff0000"),
    ("l_explosion_5", "ff0000"),
    ("l_explosion_8", "ff8000"),
    ("l_explosion_6", "ff8000"),
    ("l_explosion_4", "ff8000"),
    ("l_explosion_9", "ffff00"),
    ("l_explosion_2", "ffff00"),
    ("l_explosion_10", "ffff00"),
    ("l_explosion_3", "ffffff"),
    ("l_explosion_1", "ffffff"),
)

TARGETS = {
    "l_spinner": WHITE,
    "l_special": "ff69b4",
    "l_bonus_ball_1": "ff0000",
    "l_bonus_ball_2": "ff0000",
    "l_shoots_again": WHITE,
    "l_bonus_multiplier": WHITE,
}
TOPS = ((1, 7), (2, 6), (3, 5), (4,), (3, 5), (2, 6))


@show
def lane_sweep():
    for lane, color in zip(LANES, LANE_COLORS, strict=True):
        yield step(0.15, lights={lane: color})
    for lane in LANES:
        yield step(0.15, lights={lane: "off"})


@show
def explosion_sweep():
    yield step(0.1)
    *rising, (top, last_color) = EXPLOSION
    for light, color in rising:
        yield step(0.1, lights={light: color})
    yield step(2, lights={top: last_color})
    yield step(1, lights={"explosions": "off"})


@show
def target_triplet():
    """Three flashes: short, longer, longest."""
    dark = dict.fromkeys(TARGETS, "off")

    yield step(1)
    for lit_for, dark_for in ((0.15, 0.15), (0.3, 0.3), (1.1, 1)):
        yield step(lit_for, lights=TARGETS)
        yield step(dark_for, lights=dark)


@show
def rollover_swap():
    """The top rollovers, from the outside in and back out."""
    for pair in TOPS:
        lit = {f"l_rollover_top_{number}": ORANGE for number in pair}
        yield step(0.3, lights={"rollover_tops": "off"} | lit)
