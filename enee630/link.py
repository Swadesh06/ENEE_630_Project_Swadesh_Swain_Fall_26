"""TX and RX chains."""
import numpy as np

from .channel import demux, mux
from .filterbank import AnalysisTree, SynthesisTree
from .params import FRAME, SYSTEM_DELAY
from .scrambler import scramble


def transmit(x, pn=None):
    """Analysis tree, scrambler, and serial frames, with one flush frame."""
    n_frames = x.shape[0] + 1
    stream = np.concatenate((x.ravel(), np.zeros(FRAME, complex)))
    bands = [v.reshape(n_frames, -1) for v in AnalysisTree()(stream)]
    return mux(*(scramble(bands, pn) if pn is not None else bands))


def receive(s, option, n_frames, pn=None):
    """Descrambler and synthesis tree. Returns aligned frames."""
    bands = demux(s.reshape(-1, FRAME))
    if pn is not None:
        bands = scramble(bands, pn)
    y = SynthesisTree(option)(*(np.ascontiguousarray(v).ravel() for v in bands))
    return y[SYSTEM_DELAY:SYSTEM_DELAY + n_frames * FRAME].reshape(n_frames, FRAME)
