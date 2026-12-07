"""Input signals."""
import numpy as np

from .params import FRAME, SEED


def minstd(count, seed=SEED):
    """MINSTD (Park-Miller) values. The MATLAB code uses the same generator."""
    out = [0] * count
    state = seed
    for i in range(count):
        state = 48271 * state % 2147483647
        out[i] = state
    return np.array(out, float)


def random_frames(n_frames):
    """Type I: 16-bit complex random data."""
    u = np.floor(minstd(2 * n_frames * FRAME) / 32768) - 32768
    return (u[0::2] + 1j * u[1::2]).reshape(n_frames, FRAME)


def bandpass_frames(n_frames):
    """Type II: four-tone signal, rounded to 16-bit words."""
    n = np.arange(n_frames * FRAME)
    tones = ((1344, 0.06), (864, 0.18), (8543, 0.38), (-43, 0.8))
    i = sum(a * np.cos(f * np.pi * n) for a, f in tones)
    q = sum(a * np.sin(f * np.pi * n) for a, f in tones)
    return (np.round(i) + 1j * np.round(q)).reshape(n_frames, FRAME)
