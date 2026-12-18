"""Each mode's cue gets there the way a player would: vuk me's mode list runs them."""

import pytest
from vukery.testing import expect


def describe_cues():
    @pytest.mark.parametrize("mode", ["bombs_dropped", "flash_score", "multiball", "sonar"])
    def it_starts_the_mode(game, mode):
        game.cue(mode)
        expect(game.mode(mode)).to_be_running()
