# /// script
# requires-python = ">=3.12,<3.15"
# dependencies = ["numpy", "scipy", "soundfile"]
# ///
"""The callouts, as if called across the deck of a boat: open air, and waves behind them.

    uv run --no-project scripts/sea_callouts.py            # writes assets/sounds/*-it.ogg
    uv run --no-project scripts/sea_callouts.py some/dir   # writes them there instead (to listen)

It always starts from the dry recordings (in git, at DRY), so running it again with other numbers
never adds the effect twice. The waves are made here, from noise: no recordings to license.
"""

import io
import subprocess
import sys
import zlib
from pathlib import Path

import numpy as np
import soundfile
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, sosfilt, sosfiltfilt

DRY = "cac7640"            # the commit with the recordings as they were made
ROOT = Path(__file__).resolve().parent.parent
SOUNDS = "assets/sounds"

# The numbers to change by ear
WAVES_DB = -17.0           # the waves, against the voice (RMS): -14 is stormy, -22 barely there
ECHO_DB = -15.0            # the voice coming back off the water and the hull
LOWEST, HIGHEST = 170, 7000   # Hz: outdoors, the voice loses its chest and some of its air
LEAD, TAIL = 0.1, 0.7      # seconds of sea before and after the voice (one callout plays at a time)
ECHOES = ((0.083, 0.0, -0.5), (0.171, -4.0, 0.6), (0.297, -9.0, -0.2))   # seconds, dB, pan
PEAK = 10 ** (-1.5 / 20)   # room for what Vorbis adds


def gain(db):
    return 10 ** (db / 20)


def rms(sound):
    return float(np.sqrt(np.mean(sound**2)))


def filtered(sound, kind, hz, rate, order=2):
    return sosfilt(butter(order, hz, kind, fs=rate, output="sos"), sound, axis=0)


def noise(rng, count, tilt):
    """Stereo noise that falls off with frequency: tilt 1 is pink, 2 is brown."""
    spectrum = np.fft.rfft(rng.standard_normal((count, 2)), axis=0)
    bins = np.arange(len(spectrum))
    shape = 1 / np.maximum(bins, 1) ** (tilt / 2)
    shape[0] = 0

    sound = np.fft.irfft(spectrum * shape[:, None], n=count, axis=0)
    return sound / rms(sound)


def drift(rng, count, rate, hz):
    """A slow random wander, about -1 to 1."""
    extra = rate * 4
    wander = rng.standard_normal(count + 2 * extra)
    smooth = sosfiltfilt(butter(2, hz, fs=rate, output="sos"), wander)[extra:extra + count]
    return np.clip(smooth / (2 * np.std(smooth) + 1e-12), -1, 1)


def wave(times, peak, rise, fall):
    """One wave's loudness: it swells up to its crash, then washes away."""
    before = np.exp(-(((times - peak) / rise) ** 2))
    after = np.exp(-(times - peak) / fall)
    return np.where(times < peak, before, after)


def sea(rng, count, rate, voice_end):
    """Swell under everything, a wave breaking every couple of seconds (one as the voice ends),
    its spray, and water slapping the hull."""
    times = np.arange(count) / rate
    crashes = np.zeros(count)
    peak = voice_end + 0.05
    while peak > -1.5:
        crashes += wave(times, peak, rise=0.45, fall=0.5) * rng.uniform(0.75, 1.0)
        peak -= rng.uniform(1.5, 2.1)

    slaps = np.zeros(count)
    for at in rng.uniform(0, times[-1], size=max(2, int(times[-1] * 1.8))):
        slaps += wave(times, at, rise=0.025, fall=0.09) * rng.uniform(0.3, 1.0)

    swell = filtered(noise(rng, count, 2), "bandpass", (45, 320), rate)
    surf = filtered(noise(rng, count, 1), "bandpass", (220, 2600), rate)
    spray = filtered(noise(rng, count, 0), "bandpass", (2500, 9000), rate)
    hull = filtered(noise(rng, count, 1), "bandpass", (350, 900), rate)

    layers = (
        (swell, 0.35 + 0.15 * drift(rng, count, rate, 0.6)),
        (surf, 0.16 + 0.9 * crashes),
        (spray, 0.03 + 0.32 * crashes**2),
        (hull, 0.3 * slaps),
    )
    return sum(sound / rms(sound) * level[:, None] for sound, level in layers)


def outdoors(rng, dry, rate, count):
    """The voice in the open air: thinner, a few soft echoes and no room, the breeze moving it."""
    start = int(LEAD * rate)
    placed = np.zeros((count, 2))
    placed[start:start + len(dry)] = dry

    voice = filtered(placed, "highpass", LOWEST, rate)
    voice = filtered(voice, "lowpass", HIGHEST, rate)
    voice *= gain(1.2 * drift(rng, count, rate, 2.5))[:, None]

    mono = filtered(voice.mean(axis=1), "bandpass", (350, 2400), rate)
    echoes = np.zeros((count, 2))
    for seconds, db, pan in ECHOES:
        shift = int(seconds * rate)
        sides = np.array([np.sqrt((1 - pan) / 2), np.sqrt((1 + pan) / 2)])
        echoes[shift:] += mono[:count - shift, None] * sides * gain(db)

    return voice + echoes * gain(ECHO_DB) * np.sqrt(2)


def limited(sound, rate):
    """Peaks turned down smoothly, instead of clipped."""
    window = int(0.006 * rate) | 1
    loudest = maximum_filter1d(np.abs(sound).max(axis=1), window)
    turn_down = np.minimum(1, PEAK / np.maximum(loudest, 1e-9))
    return sound * uniform_filter1d(turn_down, window)[:, None]


def faded(sound, rate):
    count = len(sound)
    fade_in, fade_out = int(0.08 * rate), int(0.5 * rate)
    envelope = np.ones(count)
    envelope[:fade_in] = np.sin(np.linspace(0, np.pi / 2, fade_in)) ** 2
    envelope[-fade_out:] = np.cos(np.linspace(0, np.pi / 2, fade_out)) ** 2
    return sound * envelope[:, None]


def at_sea(name, dry, rate):
    rng = np.random.default_rng(zlib.crc32(name.encode()))   # its own sea, the same every run
    start = int(LEAD * rate)
    count = start + len(dry) + int(TAIL * rate)

    voice = outdoors(rng, dry, rate, count)
    voice *= rms(dry) / rms(voice[start:start + len(dry)])   # as loud as it was

    waves = sea(rng, count, rate, LEAD + len(dry) / rate)
    waves *= rms(dry) / rms(waves) * gain(WAVES_DB)

    return limited(faded(voice + waves, rate), rate)


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / SOUNDS
    out.mkdir(parents=True, exist_ok=True)

    listing = subprocess.run(
        ["git", "ls-tree", "--name-only", DRY, f"{SOUNDS}/"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    for path in listing.stdout.split():
        if not path.endswith("-it.ogg"):   # the callouts are in Italian; nothing else is
            continue

        recording = subprocess.run(
            ["git", "show", f"{DRY}:{path}"],
            cwd=ROOT,
            check=True,
            capture_output=True,
        )
        dry, rate = soundfile.read(io.BytesIO(recording.stdout), always_2d=True)
        sound = at_sea(Path(path).name, dry, rate)
        soundfile.write(out / Path(path).name, sound, rate, format="OGG", subtype="VORBIS")
        print(f"{Path(path).name}: {len(dry) / rate:.1f}s, now {len(sound) / rate:.1f}s")


if __name__ == "__main__":
    main()
