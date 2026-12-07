"""Serial frame format and channel model."""
import numpy as np

from .params import FRAME, FS


def mux(v0, v1, v2, v3):
    """Interleave the four sub-bands into 1024-sample serial frames."""
    s = np.empty((v0.shape[0], FRAME), complex)
    s[:, 0::8], s[:, 4::8], s[:, 2::4], s[:, 1::2] = v0, v1, v2, v3
    return s


def demux(s):
    """Split serial frames into the four sub-bands."""
    return s[:, 0::8], s[:, 4::8], s[:, 2::4], s[:, 1::2]


def unit_noise(n, rng):
    """Complex white Gaussian noise of unit power."""
    return (rng.standard_normal(n) + 1j * rng.standard_normal(n)) / np.sqrt(2)


def rotate(stream, offset_hz):
    """Apply a frequency offset."""
    return stream * np.exp(2j * np.pi * offset_hz / FS * np.arange(stream.size))


def add_noise(stream, noise, snr_db):
    """Add noise at the given channel SNR."""
    power = np.mean(np.abs(stream) ** 2)
    return stream + np.sqrt(power * 10 ** (-snr_db / 10)) * noise
