"""The light shows between games, MPF's attract's. Each loops on its own, so they drift apart."""

from vukery.shows import show, step

from ..shared.theme import LAMP_ORANGE

LANE_COLORS = (               # red to yellow, up the lanes
    "red",
    "ff1900",
    "ff3300",
    "ff4d00",
    "ff6600",
    LAMP_ORANGE,
    "ff9900",
    "ffb300",
    "ffcc00",
    "yellow",
)
LANES = [f"l_hole_score_lane_{number}" for number in range(1, 11)]

EXPLOSION = (                 # from the bottom of the trough up, so the ship blows up
    ("l_explosion_7", "red"),
    ("l_explosion_5", "red"),
    ("l_explosion_8", LAMP_ORANGE),
    ("l_explosion_6", LAMP_ORANGE),
    ("l_explosion_4", LAMP_ORANGE),
    ("l_explosion_9", "yellow"),
    ("l_explosion_2", "yellow"),
    ("l_explosion_10", "yellow"),
    ("l_explosion_3", "white"),
    ("l_explosion_1", "white"),
)

TARGETS = {
    "l_spinner": "white",
    "l_special": "ff69b4",
    "l_bonus_ball_1": "red",
    "l_bonus_ball_2": "red",
    "l_shoots_again": "white",
    "l_bonus_multiplier": "white",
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
        lit = {f"l_rollover_top_{number}": LAMP_ORANGE for number in pair}
        yield step(0.3, lights={"rollover_tops": "off"} | lit)
