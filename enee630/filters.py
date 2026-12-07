"""Prototype filter responses and transfer functions."""
import numpy as np

from .params import BAND_RATIO, DELAY_V2, DELAY_V3, H, OPTION_SIGN, SCALE, SYSTEM_DELAY

GRID = 1 << 15


def modulated(h):
    """Impulse response of H(-z)."""
    return h * (-1.0) ** np.arange(len(h))


def expanded(h, m):
    """Impulse response of H(z^m)."""
    y = np.zeros(m * (len(h) - 1) + 1)
    y[::m] = h
    return y


def omega(n=GRID):
    """Frequency grid on [0, 2 pi)."""
    return 2 * np.pi * np.arange(n) / n


def response(h, n=GRID):
    """Frequency response on the grid."""
    return np.fft.fft(h, n)


def group_delay(h, n=GRID):
    """Group delay in samples, with NaN at zeros of the response."""
    numerator = np.fft.fft(np.arange(len(h)) * h, n)
    denominator = np.fft.fft(h, n)
    valid = np.abs(denominator) > 1e-6 * np.abs(denominator).max()
    gd = np.full(n, np.nan)
    gd[valid] = (numerator[valid] / denominator[valid]).real
    return gd


def stage_transfer(option):
    """Distortion and alias impulse responses of one two-channel stage."""
    s = OPTION_SIGN[option]
    hm = modulated(H)
    t = 0.5 * (np.convolve(H, H) + s * np.convolve(hm, hm)) * SCALE ** 2
    a = 0.5 * (1 + s) * np.convolve(H, hm) * SCALE ** 2
    return t, a


def analysis_paths():
    """Equivalent analysis filters of V0 to V3."""
    hm = modulated(H)
    low2 = np.convolve(H, expanded(H, 2))
    return (SCALE ** 3 * np.convolve(low2, expanded(H, 4)),
            SCALE ** 3 * np.convolve(low2, expanded(hm, 4)),
            SCALE ** 2 * np.convolve(H, expanded(hm, 2)),
            SCALE * hm)


def synthesis_paths(option):
    """Equivalent synthesis filters of V0 to V3, with the delay balance."""
    s = OPTION_SIGN[option]
    v0, v1, v2, v3 = analysis_paths()
    return (v0,
            s * v1,
            s * np.concatenate((np.zeros(4 * DELAY_V2), v2)),
            s * np.concatenate((np.zeros(2 * DELAY_V3), v3)))


def tree_transfer(option, n=GRID):
    """Distortion function and seven alias functions of the three-stage tree."""
    g = [response(h, n) for h in analysis_paths()]
    r = [response(h, n) for h in synthesis_paths(option)]
    t = sum(gk * rk / m for gk, rk, m in zip(g, r, BAND_RATIO))
    alias = np.zeros((7, n), complex)
    for shift in range(1, 8):
        for gk, rk, m in zip(g, r, BAND_RATIO):
            if shift % (8 // m) == 0:
                alias[shift - 1] += np.roll(gk, -shift * n // 8) * rk / m
    return t, alias


def white_nmse_db(option):
    """Predicted error power for a white input, in dB."""
    t, alias = tree_transfer(option)
    w = omega()
    error = np.abs(t - np.exp(-1j * SYSTEM_DELAY * w)) ** 2 + np.sum(np.abs(alias) ** 2, axis=0)
    return 10 * np.log10(error.mean())
