"""A pop bumper that's hit flashes its own ring white, then a light goes once around it.

It shows over whatever the rings are doing: flash score's chase or multiball's alarm beacons. They
carry on under it, and on the other two.
"""

from vukery import Mode, on

from .shows import bumper_hit


class BumperLights(Mode):
    priority = 170              # above multiball's red and white start (160)
    start_on = "ball_started"

    @on.switch("bumpers")       # a switch group (switches.yaml)
    def light_up(self, index):
        ring = f"bumper{index + 1}_ring"
        lights = [light.name for light in self.machine.light_groups[ring]]

        self.play_show(bumper_hit(lights), loops=0, key=ring)   # hit again: it starts over
