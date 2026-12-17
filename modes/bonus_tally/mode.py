"""The bonus, counted out: the explosion lights go out one by one, each one ricocheting into the
bonus esplosione as it climbs; then the multiplier strobes and it jumps 10 times over; then the
total lands with a bang.

The bonus mode (vukery's built-in, in modes/bonus/) says what it pays and when. This draws it,
from the bonus's events, as a built-in mode can't react to events of its own.
"""

from vukery import Mode, on

from ..shared.explosions import LIGHTS, light_explosions
from .scenes import bonus_tally
from .shows import multiplied, paid

TICK = 0.08          # seconds a light: all ten are out within the bonus's 1.2 s a line


class BonusTally(Mode):
    priority = 500             # over whatever's left lit as the ball ends, as the bonus (500)
    start_on = "bonus_start"
    stop_on = "mode_bonus_stopped"
    stop_on_ball_end = False   # it starts once the ball's over

    scenes = (bonus_tally,)

    def mode_start(self):
        self.left = self.player.explosion_bonus
        self.counted = 0
        self.each = 0

        light_explosions(self, self.left, rest="off")
        if self.player.bonus_multiplier > 1:
            self.light("l_bonus_multiplier", "red")

        self.publish(title="BONUS ESPLOSIONE", points="0", sum="")
        self.show_scene(bonus_tally)

    @on.event("bonus_esplosione")
    def count(self, score, hits):
        self.each = score // hits
        self.publish(sum=f"{hits} × {self.each:,}")
        self.every("tick", TICK, self._tick)

    def _tick(self):
        if self.left == 0:
            self.cancel_delay("tick")
            return

        self.left -= 1
        self.counted += self.each
        light_explosions(self, self.left, rest="off")
        self.publish(points=f"{self.counted:,}")
        self.play_sound("bullet_ping_pool")

    @on.event("bonus_subtotal", "bonus_multiplier", "bonus_total")
    def counted_out(self):
        """Both flippers hurry the bonus on: whatever's left is counted at once."""
        self.cancel_delay("tick")
        self.counted += self.left * self.each
        self.left = 0
        self.light(LIGHTS, "off")
        self.publish(points=f"{self.counted:,}")

    @on.event("bonus_multiplier", priority=-1)   # once it's counted out
    def multiply(self, multiplier):
        self.publish(
            title=f"X{multiplier}",
            points=f"{self.counted * multiplier:,}",
            sum=f"{self.counted:,} × {multiplier}",
        )
        self.play_show(multiplied, loops=0)
        self.play_sound("gun_explosion_sfx")

    @on.event("bonus_total", priority=-1)
    def total(self, score):
        self.publish(title="TOTALE", points=f"{score:,}", sum="")
        self.play_show(paid, loops=0)
        self.play_sound("explosion_pool")
