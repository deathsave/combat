# /// script
# requires-python = ">=3.12,<3.15"
# dependencies = ["numpy", "scipy", "soundfile"]
# ///
"""The sonar's ping, for one advance short of the full missile: a bright tone going out into the
water, ringing on, and its faint echo coming back off the target. Made here, from sine waves and
noise: nothing to license.

    uv run --no-project scripts/sonar_ping.py            # writes assets/sounds/sonar_ping.ogg
    uv run --no-project scripts/sonar_ping.py some/dir   # writes it there instead (to listen)

It rings for under 2 seconds: the sonar mode pings every 10.
"""

import sys
from pathlib import Path

import numpy as np
import soundfile
from scipy.signal import butter, sosfilt

ROOT = Path(__file__).resolve().parent.parent
RATE = 44100
SECONDS = 1.9

# The numbers to change by ear
PITCH = 1180.0             # Hz, falling a little as it rings
FALLS = 0.03               # how far it falls, over the ping
RINGS = 0.45               # seconds for the ring to die down to a third
ECHO_AT = 0.85             # seconds: the target's this far out
ECHO_DB = -16.0
WATER_DB = -40.0           # the hiss of the sea under it
REVERB = ((0.031, -7.0, -0.6), (0.047, -9.0, 0.5), (0.083, -12.0, -0.2), (0.127, -15.0, 0.7))
PEAK = 10 ** (-1.5 / 20)   # room for what Vorbis adds


def gain(db):
    return 10 ** (db / 20)


def ping(times):
    """The tone: a sharp start, a round body, and a long ring, with a little metal in it."""
    pitch = PITCH * (1 - FALLS * np.minimum(times / SECONDS, 1))
    phase = 2 * np.pi * np.cumsum(pitch) / RATE
    tone = np.sin(phase) + 0.12 * np.sin(2 * phase) + 0.05 * np.sin(3.01 * phase)

    attack = np.minimum(times / 0.004, 1)
    body = np.exp(-times / 0.09)
    ring = np.exp(-times / RINGS)
    shimmer = 1 + 0.15 * np.sin(2 * np.pi * 5.5 * times)      # the water moving it
    return tone * attack * (0.6 * body + 0.4 * ring * shimmer)


def delayed(sound, seconds):
    shift = int(seconds * RATE)
    out = np.zeros_like(sound)
    out[shift:] = sound[: len(sound) - shift]
    return out


def underwater(mono):
    """In the water: rolled off on top, a few close reflections to each side."""
    soft = sosfilt(butter(2, 3800, "lowpass", fs=RATE, output="sos"), mono)
    stereo = np.stack([soft, soft], axis=1)

    for seconds, db, pan in REVERB:
        sides = np.array([np.sqrt((1 - pan) / 2), np.sqrt((1 + pan) / 2)])
        stereo += delayed(soft, seconds)[:, None] * sides * gain(db) * np.sqrt(2)
    return stereo


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "assets" / "sounds"
    out.mkdir(parents=True, exist_ok=True)

    times = np.arange(int(SECONDS * RATE)) / RATE
    tone = ping(times)

    echo = delayed(tone, ECHO_AT)
    echo = sosfilt(butter(2, (700, 2200), "bandpass", fs=RATE, output="sos"), echo)

    rng = np.random.default_rng(1977)
    hiss = rng.standard_normal(len(times))
    water = sosfilt(butter(2, (80, 600), "bandpass", fs=RATE, output="sos"), hiss)
    water *=gain(WATER_DB) / np.sqrt(np.mean(water**2))

    sound = underwater(tone + echo * gain(ECHO_DB) + water)

    fade = int(0.25 * RATE)                                  # quiet by the end
    sound[-fade:] *= np.cos(np.linspace(0, np.pi / 2, fade))[:, None] ** 2
    sound *= PEAK / np.abs(sound).max()

    path = out / "sonar_ping.ogg"
    soundfile.write(path, sound, RATE, format="OGG", subtype="VORBIS")
    print(path)


if __name__ == "__main__":
    main()
