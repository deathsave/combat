# vuk with runs this in the game: it gives machine and asyncio, and await works at the top level
# ruff: noqa: F704, F821
"""Rehearses passing a high score, in the game running here (vuk me), as you watch:

    vuk with scripts/rehearse_high_score.py

It starts a game if there isn't one, plunges, and puts the score 40,000 under the main table's
lowest entry. Then it fills the missile lane (the sonar sweeps at 9), and collects the 50,000
missile, which passes the entry: the battleship rams through it. It prints what the display shows
as it goes, and the score. It needs a vukery with vuk with (after 0.0.107).
"""

TAP = 0.05          # seconds a switch is held
SHORT_OF = 40_000   # under the lowest entry: the missile's 50,000 takes it past


async def tap(switch, then=0.3):
    machine.set_switch(switch, 1)
    await asyncio.sleep(TAP)
    machine.set_switch(switch, 0)
    await asyncio.sleep(then)


async def watch(seconds):
    """Say each scene the display changes to, for ``seconds``."""
    shown = None
    for _ in range(round(seconds / 0.1)):
        now = machine.media.showing.get(machine.media.default_display)
        if now != shown:
            print(f"  display: {now}")
            shown = now
        await asyncio.sleep(0.1)


name, value = machine.modes["high_score"].tables["score"][-1]

if machine.game is None:
    await tap("s_start", then=2)
machine.set_switch("s_shooter_lane", 0)     # plunged
await tap("s_rollover_top_1", then=1)       # on the playfield

machine.game.player.score = value - SHORT_OF
print(f"score {machine.game.player.score:,}: {name}'s {value:,} is next")

for _ in range(9):
    await tap("s_stationary_advance_hole_score", then=0.25)
print("missile one short: the sonar")
await watch(4)

await tap("s_stationary_advance_hole_score", then=1)
print("the missile")
await tap("s_kicker_missile", then=0)
await watch(6)

print(f"score {machine.game.player.score:,}")
