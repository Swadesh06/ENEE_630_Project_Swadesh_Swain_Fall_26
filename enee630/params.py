"""Here parameters and constants are defined for ease of use throughout"""
import numpy as np

FRAME = 1024
N_FRAMES = 1000
SEED = 630

H = np.array([-1, 0, 3, 0, -8, 0, 21, 0, -45, 0, 91, 0, -191, 0, 643, 1024,
              643, 0, -191, 0, 91, 0, -45, 0, 21, 0, -8, 0, 3, 0, -1], float)
E0 = H[0::2]
CENTER = H[15]
SCALE = 2.0 ** -10.5

OPTION_SIGN = {1: -1, 2: +1}
BAND_LENGTH = (128, 128, 256, 512)
BAND_RATIO = (8, 8, 4, 2)
DELAY_V2 = 30
DELAY_V3 = 90
SYSTEM_DELAY = 210

GROUP_ID = 0x2B
LFSR_BITS = 26
PN1_TAPS = (25, 3, 0)
PN2_TAPS = (25, 3, 2, 1, 0)

BIN_HZ = 78.125
FS = FRAME * BIN_HZ
SNR_DB = np.arange(0, 21)
OFFSETS_HZ = (0.0, 2 * BIN_HZ, -2 * BIN_HZ, 25.0)
