"""Quality measures."""
import numpy as np

from .params import FRAME


def frame_mse(x, x_hat):
    """Project MSE for each frame."""
    power = np.maximum(np.abs(x) ** 2, 1.0)
    return np.sqrt(np.sum(np.abs(x - x_hat) ** 2 / power, axis=1)) / FRAME


def nmse_db(x, x_hat):
    """Total error power over total signal power, in dB."""
    return 10 * np.log10(np.sum(np.abs(x - x_hat) ** 2) / np.sum(np.abs(x) ** 2))
