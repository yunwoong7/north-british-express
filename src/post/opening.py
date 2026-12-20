"""Original Forth Bridge film foley. Run with Python and NumPy.

Regenerate the opening source with python src/post/opening.py assets/audio/opening.wav

The film runs at 24 frames per second. A hydraulic snap seats at frame 16,
presses through frame 32 and opens from frame 39. The locomotive's four
exhaust beats per revolution follow the animated 0.965 m radius drivers.
The close and estuary perspectives are mixed separately, with propagation
delay across the water. No audio samples or recordings are used.
"""

import argparse
from pathlib import Path
import wave

import numpy as np


RATE = 48000
FPS = 24
FRAMES = 312
N = RATE * FRAMES // FPS
TAU = 2 * np.pi


def sec(frame):
    return (frame - 1) / FPS


def envelope(t, points):
    xs, ys = zip(*points)
    return np.interp(t, xs, ys)


def band(rng, n, low, high):
    """Unit-RMS filtered turbulence with smooth, unpitched roll-offs."""
    f = np.fft.rfftfreq(n, 1 / RATE)
    shape = 1 / np.sqrt(1 + (low / np.maximum(f, 0.1)) ** 8)
    shape /= np.sqrt(1 + (f / high) ** 8)
    shape[0] = 0
    spectrum = np.fft.rfft(rng.normal(size=n)) * shape
    out = np.fft.irfft(spectrum, n)
    return out / max(1e-8, np.sqrt(np.mean(out**2)))


def place(mix, start, mono, pan=0.0):
    """Equal-power stereo position; the signal may extend outside either cut."""
    offset = round(start * RATE)
    lo = max(0, -offset)
    hi = min(len(mono), len(mix) - offset)
    if lo >= hi:
        return
    phi = (np.asarray(pan) + 1) * np.pi / 4
    phi = phi[lo:hi] if phi.ndim else phi
    mix[offset + lo : offset + hi, 0] += mono[lo:hi] * np.cos(phi)
    mix[offset + lo : offset + hi, 1] += mono[lo:hi] * np.sin(phi)


def strike(rng, freqs, levels, decays, noise_band=(700, 4200), length=0.7):
    """A plate or loaded steel bearing excited by a single brief contact."""
    n = round(length * RATE)
    t = np.arange(n) / RATE
    s = np.zeros(n)
    for hz, level, decay in zip(freqs, levels, decays):
        phase = rng.uniform(-0.35, 0.35)
        s += level * np.exp(-t / decay) * np.sin(TAU * hz * t + phase)
    s += 0.38 * np.exp(-t / 0.007) * band(rng, n, *noise_band)
    return s * (1 - np.exp(-t / 0.0008))


def coast(mix, rng, t):
    open_water = envelope(
        t,
        [
            (0, 0.32),
            (2.12, 0.34),
            (2.66, 0.75),
            (5.73, 0.7),
            (6.18, 0.3),
            (7.86, 0.36),
            (8.15, 0.61),
            (9.38, 0.62),
            (9.90, 1.0),
            (13, 0.95),
        ],
    )
    gust = (
        0.75
        + 0.13 * np.sin(TAU * t * 0.21 + 0.82)
        + 0.10 * np.sin(TAU * t * 0.53 + 1.8)
    )
    low = 0.020 * band(rng, N, 37, 175) + 0.007 * band(rng, N, 170, 560)
    place(mix, 0, low * gust * open_water, -0.15)
    for side in (-1, 1):
        air = band(rng, N, 165, 1280)
        spray = band(rng, N, 620, 2750)
        side_gust = (
            0.52
            + 0.48
            * (0.5 + 0.5 * np.sin(TAU * t * (0.24 + side * 0.041) + side * 1.8)) ** 2
        )
        wash = (
            0.15
            + 0.85
            * (0.5 + 0.5 * np.sin(TAU * t * (0.43 + side * 0.027) + side * 0.58)) ** 3
        )
        place(
            mix,
            0,
            open_water * (0.013 * air * side_gust + 0.011 * spray * wash),
            side * 0.85,
        )
    # Distant estuary bird; a single soft two-syllable call in the last shot.
    start = 10.32
    for gap, length, hz, power in ((0, 0.31, 1140, 0.0069), (0.36, 0.23, 1090, 0.0052)):
        n = round(length * RATE)
        u = np.arange(n) / RATE
        f = envelope(
            u, [(0, hz * 0.83), (0.060, hz), (0.105, hz * 1.035), (length, hz * 0.80)]
        )
        phase = TAU * np.cumsum(f) / RATE
        e = np.sin(np.pi * u / length) ** 1.7
        s = (
            np.sin(phase)
            + 0.24 * np.sin(2 * phase + 0.6)
            + 0.08 * band(rng, n, 960, 2250)
        ) * e
        place(mix, start + gap, power * s, 0.51)


def hydraulic(mix, rng, t):
    drive = envelope(
        t,
        [
            (0, 0),
            (0.09, 0.20),
            (0.19, 0.74),
            (0.39, 0.59),
            (0.53, 0.86),
            (sec(16), 0.16),
            (0.72, 0.48),
            (0.93, 0.97),
            (1.26, 1.0),
            (1.39, 0.48),
            (1.51, 0.21),
            (1.62, 0.0),
            (13, 0),
        ],
    )
    low = band(rng, N, 66, 217)
    grain = band(rng, N, 330, 1490)
    rate = 31 + 4 * np.sin(t * 4.8) + 2.1 * np.sin(t * 13.3)
    bearing = np.sin(TAU * np.cumsum(rate) / RATE)
    place(
        mix,
        0,
        drive
        * (0.060 * low + 0.029 * grain * (0.71 + 0.29 * bearing) + 0.045 * bearing),
        -0.15,
    )
    # Most energy on the first seat is a dead tap. The clamped plate damps the ring.
    seat = strike(
        rng,
        [106, 241, 557, 982, 1607],
        [0.83, 0.53, 0.24, 0.16, 0.06],
        [0.063, 0.075, 0.11, 0.105, 0.071],
        length=0.69,
    )
    place(mix, sec(16), 0.50 * seat, -0.10)
    place(mix, sec(16) + 0.023, 0.083 * seat, 0.26)
    for f, pitch, power in (
        (22.2, 907, 0.070),
        (26.8, 674, 0.046),
        (29.5, 1102, 0.077),
        (31.1, 861, 0.053),
    ):
        chip = strike(
            rng, [pitch, pitch * 1.62], [0.45, 0.24], [0.031, 0.021], (1300, 6400), 0.13
        )
        place(mix, sec(f), power * chip, rng.uniform(-0.31, 0.22))
    pressure = envelope(
        t,
        [
            (0, 0),
            (0.48, 0),
            (0.64, 0.10),
            (0.83, 0.35),
            (1.20, 1),
            (1.37, 0.7),
            (1.44, 0.14),
            (1.58, 0),
            (13, 0),
        ],
    )
    moan = np.sin(TAU * np.cumsum(222 + 105 * pressure + 7 * np.sin(14 * t)) / RATE)
    place(mix, 0, 0.026 * pressure * moan * (0.63 + 0.37 * band(rng, N, 29, 94)), 0.09)
    # Opening the valve: a short dry click followed by pressure bleeding away.
    click = strike(
        rng, [226, 572, 1175], [0.70, 0.36, 0.17], [0.039, 0.060, 0.048], length=0.31
    )
    place(mix, sec(39), 0.22 * click, 0.03)
    exhale = envelope(
        t,
        [
            (0, 0),
            (sec(39), 0),
            (sec(39) + 0.026, 0.84),
            (1.75, 0.55),
            (1.99, 0.24),
            (2.13, 0),
            (13, 0),
        ],
    )
    place(
        mix,
        0,
        exhale * (0.071 * band(rng, N, 840, 4750) + 0.034 * band(rng, N, 230, 1190)),
        0.1,
    )
    place(mix, sec(49), 0.080 * click, -0.17)


def building(mix, rng):
    # Time-compressed work at distinct places on the river, with short open-air reflections.
    works = [
        (60, 184, -0.41, 0.118),
        (65.4, 369, 0.29, 0.077),
        (71.7, 183, -0.41, 0.104),
        (77.4, 427, 0.47, 0.091),
        (82.3, 244, -0.12, 0.095),
        (87.8, 277, -0.43, 0.079),
        (93.6, 184, -0.41, 0.088),
        (99.3, 318, 0.42, 0.113),
        (102.5, 319, 0.42, 0.051),
        (110.2, 215, 0.06, 0.094),
        (116.8, 375, -0.36, 0.082),
        (123, 368, -0.36, 0.065),
        (131.8, 241, 0.22, 0.103),
        (135.1, 243, 0.22, 0.062),
        (142.5, 152, 0.01, 0.118),
    ]
    for f, freq, pan, gain in works:
        s = strike(
            rng,
            [freq, freq * 1.61, freq * 2.68],
            [0.62, 0.59, 0.27],
            [0.091, 0.16, 0.221],
            (320, 1600),
            0.82,
        )
        place(mix, sec(f), s * gain, pan)
        place(mix, sec(f) + 0.107, s * gain * 0.21, -pan * 0.8)
        place(mix, sec(f) + 0.274, s * gain * 0.07, pan * 0.33)
    # Lowering tackle and a tensioned sheave, across the last two suspended panels.
    for start, duration, center, pan in (
        (3.09, 0.69, 273, -0.26),
        (4.53, 0.55, 204, 0.4),
        (5.36, 0.51, 167, 0.15),
    ):
        n = round(duration * RATE)
        u = np.arange(n) / RATE
        e = np.sin(np.pi * u / duration) ** 1.4
        hz = center * (1 + 0.07 * np.sin(7 * u) + 0.015 * np.sin(29 * u))
        phase = TAU * np.cumsum(hz) / RATE
        rub = (
            0.0054 * np.sin(phase)
            + 0.0034 * np.sin(phase * 2.11)
            + 0.008 * band(rng, n, 280, 1300)
        )
        place(mix, start, rub * e, pan)


def whistle(mix, rng, start):
    duration = 1.68
    n = round(duration * RATE)
    u = np.arange(n) / RATE
    breath = envelope(
        u,
        [
            (0, 0),
            (0.034, 0.24),
            (0.11, 0.91),
            (0.18, 0.87),
            (0.23, 0.23),
            (0.27, 0.01),
            (0.315, 0.19),
            (0.41, 0.94),
            (0.54, 1),
            (1.10, 0.95),
            (1.32, 0.84),
            (1.48, 0.45),
            (1.57, 0.043),
            (duration, 0),
        ],
    )
    freq = (
        527
        + 63 * breath
        + 2.2 * np.sin(TAU * 4.2 * u)
        + 1.75 * np.sin(TAU * 6.1 * u + 0.3)
    )
    phase = TAU * np.cumsum(freq) / RATE
    dark = (
        0.67 * np.sin(phase)
        + 0.095 * np.sin(phase * 2 + 0.3)
        + 0.12 * np.sin(phase * 3 + 0.6)
    )
    air = band(rng, n, 700, 3400)
    edge = (
        0.049 * np.sin(phase * 4 + 0.25) + 0.028 * np.sin(phase * 5 + 0.9) + 0.095 * air
    )
    direct = (dark + edge) * breath
    aperture = envelope(
        start + u, [(0, 1), (sec(191) - 0.08, 1), (sec(191) + 0.15, 0.63), (13, 0.63)]
    )
    place(mix, start, 0.135 * direct * aperture, -0.05)
    place(mix, start + 0.095, 0.021 * direct * aperture, 0.59)
    # Estuary observer ~1.2 km away. Cooler, softer, and lightly stretched in the distance.
    stretch = np.interp(
        np.arange(round(n * 1.018)) / 1.018, np.arange(n), dark * breath
    )
    place(mix, start + 3.38, 0.027 * stretch, 0.12)
    place(mix, start + 3.69, 0.010 * stretch, -0.37)


def railway(mix, rng, t):
    first = sec(145)
    near = envelope(
        t,
        [
            (0, 0),
            (5.56, 0),
            (5.88, 0.065),
            (6.04, 0.93),
            (6.24, 1),
            (sec(191) - 0.05, 1),
            (sec(191) + 0.17, 0.34),
            (9.40, 0.34),
            (9.60, 0.055),
            (9.95, 0.018),
            (13, 0.006),
        ],
    )
    bass = envelope(
        t,
        [
            (0, 0),
            (5.53, 0),
            (5.83, 0.12),
            (6.03, 0.84),
            (6.19, 1),
            (sec(191) - 0.04, 1),
            (sec(191) + 0.20, 0.55),
            (9.42, 0.54),
            (9.74, 0.16),
            (10.25, 0.11),
            (12.17, 0.056),
            (13, 0.024),
        ],
    )
    speed = FPS * 60 / 71
    revs = speed / (TAU * 0.965)
    wheel = (t - first) * revs
    cycles = 4 * wheel
    q = cycles % 1
    sequence = np.array([1, 0.67, 0.85, 0.62])
    accent = sequence[np.floor(cycles).astype(int) % 4]
    chuff = (1 - np.exp(-q / 0.072)) * np.exp(-q / 0.39) * accent
    # A quickly moving two-cylinder locomotive: individual beats fuse into a rasp.
    low = band(rng, N, 50, 248)
    bark = band(rng, N, 220, 1010)
    breath = band(rng, N, 770, 2770)
    place(mix, 0, (0.065 * low + 0.099 * bark) * (0.25 + 0.95 * chuff) * bass, -0.10)
    place(mix, 0, near * (0.116 * bark + 0.126 * breath) * chuff, -0.12)
    sway = 1 + 0.17 * np.cos(TAU * wheel) + 0.07 * np.cos(2 * TAU * wheel + 1.7)
    rail = (0.049 * band(rng, N, 41, 139) + 0.034 * band(rng, N, 138, 392)) * sway
    place(mix, 0, rail * bass, 0.11)
    axle_rub = band(rng, N, 815, 2800) * (
        0.012 + 0.013 * np.maximum(np.sin(TAU * wheel + 0.27), 0) ** 3
    )
    place(mix, 0, axle_rub * near, 0.29)
    # Wheel pairs over staggered rail joints; stitch timing follows distance travelled.
    generator = np.random.default_rng(301)
    moment = first - 0.27
    while moment < 12.86:
        for j, delta in enumerate((0, 0.077, 0.158, 0.259)):
            onset = moment + delta
            gain = near[min(round(onset * RATE), N - 1)]
            far = bass[min(round(onset * RATE), N - 1)]
            f = generator.uniform(142, 166)
            clack = strike(
                rng,
                [f, f * 2.24, f * 5.33],
                [0.81, 0.39, 0.17],
                [0.039, 0.055, 0.039],
                (490, 2650),
                0.31,
            )
            power = (0.113 * gain + 0.046 * far) * (1 if j in (0, 2) else 0.59)
            pan = 0.25 if j >= 2 else -0.22
            place(mix, onset, clack * power, pan)
            place(mix, onset + 0.060, clack * power * 0.10, -pan)
        moment += generator.uniform(8.75, 9.25) / speed
    whistle(mix, rng, sec(179))


def render(path):
    rng = np.random.default_rng(18900304)
    t = np.arange(N) / RATE
    mix = np.zeros((N, 2))
    coast(mix, rng, t)
    building(mix, rng)
    hydraulic(mix, rng, t)
    railway(mix, rng, t)
    fade = envelope(t, [(0, 0), (0.080, 1), (12.45, 1), (13, 0)])
    mix *= fade[:, None]
    # Smooth peak compression leaves enough headroom for the delivery AAC encoder.
    mix = np.tanh(mix * 2.1)
    mix *= 0.864 / np.max(np.abs(mix))
    dither = (rng.random(mix.shape) - rng.random(mix.shape)) * 0.5
    pcm = np.rint(mix * 32767 + dither).clip(-32768, 32767).astype("<i2")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as output:
        output.setnchannels(2)
        output.setsampwidth(2)
        output.setframerate(RATE)
        output.writeframes(pcm.tobytes())
    print(f"{path}  {N} stereo samples  {RATE} Hz  {N / RATE:.3f} s")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    render(parser.parse_args().output)
