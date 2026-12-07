"""LFSR PN generators and the sub-band scrambler."""
import numpy as np

from .params import BAND_LENGTH, GROUP_ID, LFSR_BITS, PN1_TAPS, PN2_TAPS

MASK = (1 << LFSR_BITS) - 1


def lfsr_bits(keys, taps, n):
    """Return n PN bits for each 26-bit key."""
    state = np.asarray(keys, np.int64) & MASK
    bits = np.empty((state.size, n), np.int8)
    for i in range(n):
        bit = np.zeros_like(state)
        for tap in taps:
            bit ^= (state >> tap) & 1
        bits[:, i] = bit
        state = ((state << 1) | bit) & MASK
    return bits


def keys(frame_numbers, k):
    """Initial LFSR value for sub-band k."""
    return (np.asarray(frame_numbers, np.int64) << (10 + k)) + (2 * k + 1) * GROUP_ID


def pn_sequences(n_frames):
    """Return (PN_i, PN_q) of +1 and -1 values for each sub-band."""
    frames = np.arange(n_frames)
    out = []
    for k, length in enumerate(BAND_LENGTH):
        key = keys(frames, k)
        out.append((1 - 2 * lfsr_bits(key, PN1_TAPS, length).astype(np.int8),
                    1 - 2 * lfsr_bits(key, PN2_TAPS, length).astype(np.int8)))
    return out


def scramble(bands, pn):
    """Apply the PN mask. The same call also removes the mask."""
    return [v.real * i + 1j * v.imag * q for v, (i, q) in zip(bands, pn)]
