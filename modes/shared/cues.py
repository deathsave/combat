"""How vuk me's mode list, and game.cue in specs, get to a mode: the steps several share."""


def in_play(cue, switch, times=1):
    """A game with its ball shot, then the switch that starts the mode."""
    cue.start_game()
    cue.plunge()
    cue.switch(switch, times=times)
