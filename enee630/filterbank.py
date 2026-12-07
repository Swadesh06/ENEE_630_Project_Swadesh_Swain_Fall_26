"""Polyphase analysis and synthesis trees."""
import numpy as np

from .params import CENTER, DELAY_V2, DELAY_V3, E0, OPTION_SIGN, SCALE

RX_SCALE = (2.0 ** -1.5, 2.0 ** -1.5, 2.0 ** -1.0, 2.0 ** -0.5)


class Delay:
    """Streaming delay line."""

    def __init__(self, length):
        self.buffer = np.zeros(length, complex)

    def __call__(self, x):
        joined = np.concatenate((self.buffer, x))
        self.buffer = joined[len(x):]
        return joined[:len(x)]


class Branch:
    """Streaming polyphase branch E0(z)."""

    def __init__(self):
        self.history = np.zeros(len(E0) - 1, complex)

    def __call__(self, x):
        joined = np.concatenate((self.history, x))
        self.history = joined[len(x):]
        return np.convolve(joined, E0, mode="valid")


class AnalysisStage:
    """H(z) and H(-z), each followed by a decimator."""

    def __init__(self):
        self.branch = Branch()
        self.delay = Delay(8)

    def __call__(self, x):
        p = self.branch(x[0::2])
        q = CENTER * self.delay(x[1::2])
        return SCALE * (p + q), SCALE * (p - q)


class SynthesisStage:
    """Expanders, F0(z) = H(z), and F1(z) = sign * H(-z), with integer taps and no scale."""

    def __init__(self, sign):
        self.sign = sign
        self.branch = Branch()
        self.delay = Delay(7)

    def __call__(self, low, high):
        y = np.empty(2 * len(low), complex)
        y[0::2] = self.branch(low + self.sign * high) / CENTER
        y[1::2] = self.delay(low - self.sign * high)
        return y


class AnalysisTree:
    """TX tree with the delay balance for V2 and V3."""

    def __init__(self):
        self.stages = [AnalysisStage() for _ in range(3)]
        self.delay_v2 = Delay(DELAY_V2)
        self.delay_v3 = Delay(DELAY_V3)

    def __call__(self, x):
        a1, v3 = self.stages[0](x)
        a2, v2 = self.stages[1](a1)
        v0, v1 = self.stages[2](a2)
        return v0, v1, self.delay_v2(v2), self.delay_v3(v3)


class SynthesisTree:
    """RX tree for one synthesis option, with the scale of all stages at the sub-band inputs."""

    def __init__(self, option):
        self.stages = [SynthesisStage(OPTION_SIGN[option]) for _ in range(3)]

    def __call__(self, v0, v1, v2, v3):
        a2 = self.stages[2](RX_SCALE[0] * v0, RX_SCALE[1] * v1)
        a1 = self.stages[1](a2, RX_SCALE[2] * v2)
        return self.stages[0](a1, RX_SCALE[3] * v3)
