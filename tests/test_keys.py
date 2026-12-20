"""The keys, in `vuk me`'s window."""

from playing import COMBAT
from vukery.testing import GameRig, expect


def describe_keys():  # MPF: keyboard.yaml (config/keyboard.yaml), in vuk me's window
    def it_presses_the_start_button_with_s():
        from vukery.dashboard.keys import KeyboardInput

        rig = GameRig(COMBAT, has_dashboard=True)
        try:
            def send(message):
                rig.machine.media.handle(message, from_dashboard=True)

            keys = KeyboardInput(rig.dashboard, send)
            keys.press(ord("s"), "s")
            keys.release(ord("s"))
            rig.advance(1)
            expect(rig.game).not_to_be_none()
        finally:
            rig.stop()
