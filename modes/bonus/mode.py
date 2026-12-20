"""The end-of-ball bonus, vukery's built-in mode: the bonus esplosione, the one bonus on Zaccaria's
instruction card ("ADVANCE THE BONUS", "INCREASES THE BONUS SCORE X10").

As each ball ends, unless it was tilted or nothing was earned: 1,000 for each explosion bonus
advance (modes/explosion_bonus/), then 10 times that if the gun lit the multiplier. Both flipper
buttons hurry it along. MPF: the explosion_bonus mode added it straight to the score.

It's counted out on the display and the playfield: the explosion lights go out one by one, each one
ricocheting into the bonus esplosione as it climbs; then the multiplier strobes and it jumps 10
times over; then the total lands with a bang.
"""

from vukery.modes import Bonus, Entry

from ..shared.explosions import LIGHTS, POINTS, light_explosions
from .scenes import bonus_esplosione
from .shows import multiplied, paid

TICK = 0.08          # seconds a light: all ten are out within a line's 1.2 s


class CombatBonus(Bonus):
    entries = (
        Entry(
            "bonus_esplosione",
            POINTS,
            player_variable="explosion_bonus",
            label="BONUS ESPLOSIONE",
        ),
    )
    display_seconds = 1.2
    is_skipped_if_zero = True                   # no advances: straight on to the next ball
    look = Bonus.Look(scene=bonus_esplosione)

    # vukery's steps (super() does the counting), each with COMBAT's look

    def begin(self):
        super().begin()
        self.left = self.player.explosion_bonus    # lights still lit
        self.counted = 0
        self.each = 0

        light_explosions(self, self.left, rest="off")
        if self.multiplier() > 1:
            self.light("l_bonus_multiplier", "red")
        self.publish(title="BONUS ESPLOSIONE", points="0", sum="")

    def count(self, entry, score, hits):
        super().count(entry, score, hits)
        self.each = score // hits
        self.publish(sum=f"{hits} × {self.each:,}")
        self.every("tick", TICK, self.put_one_out)

    def subtotal(self):
        self.count_the_rest()
        super().subtotal()

    def multiply(self):
        self.count_the_rest()
        super().multiply()

        multiplier = self.multiplier()
        self.publish(
            title=f"X{multiplier}",
            points=f"{self.counted * multiplier:,}",
            sum=f"{self.counted:,} × {multiplier}",
        )
        self.play_show(multiplied, loops=0)
        self.play_sound("gun_explosion_sfx")

    def total(self):
        self.count_the_rest()
        super().total()

        self.publish(title="TOTALE", points=f"{self.running_total:,}", sum="")
        self.play_show(paid, loops=0)
        self.play_sound("explosion_pool")

    # the lights going out

    def put_one_out(self):
        if self.left == 0:
            self.cancel_delay("tick")
            return

        self.left -= 1
        self.counted += self.each
        light_explosions(self, self.left, rest="off")
        self.publish(points=f"{self.counted:,}")
        self.play_sound("bullet_ping_pool")

    def count_the_rest(self):
        """Both flippers hurry the bonus on: whatever's left is counted at once."""
        self.cancel_delay("tick")
        self.counted += self.left * self.each
        self.left = 0
        self.light(LIGHTS, "off")
        self.publish(points=f"{self.counted:,}")
