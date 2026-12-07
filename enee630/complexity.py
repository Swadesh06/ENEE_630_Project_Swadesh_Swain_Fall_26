"""Operation and memory counts."""
from .params import BAND_LENGTH, DELAY_V2, DELAY_V3, FRAME

TAPS = 31
BRANCH = 16
PAIRS = FRAME // 2 + FRAME // 4 + FRAME // 8
SCALED_SAMPLES = BAND_LENGTH[0] + BAND_LENGTH[1] + BAND_LENGTH[3]


def rx_filter_counts():
    """Real multiplications and additions per frame for each RX form.

    Each form gives the multiplications and the additions for one output pair of a stage,
    and the number of sub-band samples that need a scale multiplication.
    """
    forms = {
        "Direct form": (2 * 2 * TAPS, 2 * 2 * (TAPS - 1) + 2, 0),
        "Polyphase": (2 * TAPS, 2 * (TAPS - 2) + 2, 0),
        "Zero taps skipped": (2 * (BRANCH + 1), 2 * (BRANCH - 1) + 2, 0),
        "One shared branch": (BRANCH + 1, BRANCH - 1 + 2, 0),
        "Symmetric taps": (BRANCH // 2 + 1, BRANCH - 1 + 2, 0),
        "Scale at the inputs": (BRANCH // 2, BRANCH - 1 + 2, SCALED_SAMPLES),
        "Sign and shift for taps 1 and 8": (BRANCH // 2 - 2, BRANCH - 1 + 2, SCALED_SAMPLES),
    }
    return {name: (2 * (PAIRS * m + scaled), 2 * PAIRS * a) for name, (m, a, scaled) in forms.items()}


def rx_memory_words():
    """Complex state words of the RX for each form."""
    balance = DELAY_V2 + DELAY_V3
    return {
        "Direct form": 3 * 2 * (TAPS - 1) + balance,
        "Polyphase, balance at RX": 3 * (BRANCH - 1 + 7) + balance,
        "Polyphase, balance at TX": 3 * (BRANCH - 1 + 7),
    }

