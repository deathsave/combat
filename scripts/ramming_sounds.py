# /// script
# requires-python = ">=3.12,<3.15"
# dependencies = ["numpy", "scipy", "soundfile"]
# ///
"""The sounds of a high score passed mid-game: the battleship's horn as it bears down on the card,
and the card tearing as it rams through, with the crash of its bow wave. Made here, from waves and
noise: nothing to license.

    uv run --no-project scripts/ramming_sounds.py            # writes assets/sounds/ship_horn.ogg
                                                             # and hull_tear.ogg
    uv run --no-project scripts/ramming_sounds.py some/dir   # writes them there instead
"""

import sys
from pathlib import Path

import numpy as np
import soundfile
from scipy.signal import butter, sosfilt

ROOT = Path(__file__).resolve().parent.parent
RATE = 44100
PEAK = 10 ** (-1.5 / 20)   # room for what Vorbis adds

# The numbers to change by ear
HORN = (98.0, 123.5)       # Hz: two low notes a third apart, as a big ship's
HORN_SECONDS = 1.4
TEAR_SECONDS = 1.3
RIP = 0.35                 # seconds of tearing paper, before the crash


def filtered(sound, kind, hz, order=2):
    return sosfilt(butter(order, hz, kind, fs=RATE, output="sos"), sound, axis=0)


def stereo(mono, spread=0.0):
    """Mono to two sides, the right a few ms behind for width."""
    shift = int(spread * RATE)
    right = np.zeros_like(mono)
    right[shift:] = mono[: len(mono) - shift]
    return np.stack([mono, right], axis=1)


def finished(sound):
    fade = int(0.1 * RATE)
    sound[-fade:] *= np.linspace(1, 0, fade)[:, None]
    return sound * PEAK / np.abs(sound).max()


def horn(times):
    """Reedy, rough and enormous: sawtooth-ish notes, a little out of tune, through a pipe."""
    sound = np.zeros_like(times)
    wobble = 1 + 0.004 * np.sin(2 * np.pi * 4.5 * times)
    for pitch in HORN:
        for detune in (0.997, 1.003):
            phase = 2 * np.pi * np.cumsum(np.full_like(times, pitch * detune) * wobble) / RATE
            sound += sum(np.sin(k * phase) / k for k in range(1, 12))

    swell = np.minimum(times / 0.18, 1) * np.minimum((HORN_SECONDS - times) / 0.35, 1)
    sound = filtered(sound * np.clip(swell, 0, 1), "lowpass", 1400)
    echo = np.zeros_like(sound)
    echo[int(0.22 * RATE):] = sound[: -int(0.22 * RATE)] * 0.25     # back off the water
    return finished(stereo(sound + echo, spread=0.012))


def tear(times, rng):
    """Paper ripping, quick crackles getting faster, then the bow's boom and the wave's crash."""
    rip = filtered(rng.standard_normal(len(times)), "bandpass", (1500, 7000))
    crackle = (rng.random(len(times)) < 0.012 + 0.05 * times / RIP).astype(float)
    crackle = filtered(crackle, "lowpass", 400)
    rip *= np.clip(crackle * 30, 0, 1) * (times < RIP)

    after = np.maximum(times - RIP, 0)
    boom = np.sin(2 * np.pi * 52 * after * (1 - 0.3 * after)) * np.exp(-after / 0.25)
    splash = filtered(rng.standard_normal(len(times)), "bandpass", (300, 5000))
    splash *= np.exp(-after / 0.45) * (times >= RIP)

    sound = 0.8 * rip + 1.0 * boom * (times >= RIP) + 0.6 * splash
    return finished(stereo(sound, spread=0.008))


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "assets" / "sounds"
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(1977)

    for name, sound in (
        ("ship_horn", horn(np.arange(int(HORN_SECONDS * RATE)) / RATE)),
        ("hull_tear", tear(np.arange(int(TEAR_SECONDS * RATE)) / RATE, rng)),
    ):
        path = out / f"{name}.ogg"
        soundfile.write(path, sound, RATE, format="OGG", subtype="VORBIS")
        print(path)


if __name__ == "__main__":
    main()
