"""Maintenance, vukery's built-in mode: the switch test pings as each switch closes.

COMBAT has no service buttons: get in with start + both flippers, held, between games.
MPF: COMBAT had no service mode.
"""

from vukery.modes import Maintenance


class CombatMaintenance(Maintenance):
    # a bullet ping on each switch that closes: walk the playfield and listen
    switch_sound = "bullet_ping_pool"
