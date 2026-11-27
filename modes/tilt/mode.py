"""Tilt, vukery's built-in mode with COMBAT's timing and Italian screens.

MPF: modes/tilt/config/tilt.yaml. (base's own tilt: section was never read
by MPF: only the tilt mode reads one, so it isn't migrated.)
"""

from vukery.modes import Moment, Tilt

from .scenes import attenzione, pericolo, tilt


class CombatTilt(Tilt):
    warnings_to_tilt = 3
    multiple_hit_window = 0.5
    settle_time = 5
    look = Tilt.Look(warnings=(Moment(pericolo, 2), Moment(attenzione, 4)), tilt=Moment(tilt))
