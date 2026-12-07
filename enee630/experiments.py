"""Experiments for Part I, the complete system, and the mini-project."""
import numpy as np

from .channel import add_noise, rotate, unit_noise
from .filters import (analysis_paths, group_delay, modulated, response, stage_transfer,
                      tree_transfer, white_nmse_db)
from .kalman import R_DEFAULT, errors, kalman_predict, steady_gain
from .link import receive, transmit
from .metrics import frame_mse, nmse_db
from .params import FRAME, H, OFFSETS_HZ, SEED, SNR_DB
from .scrambler import pn_sequences
from .signals import bandpass_frames, random_frames
from .stock import daily_returns, load_close, rolling_volatility

CURVES = (("0", OFFSETS_HZ[0]), ("+156.25", OFFSETS_HZ[1]), ("-156.25", OFFSETS_HZ[2]), ("25", OFFSETS_HZ[3]))
Q_VALUES = (1e-6, 1e-5, 1e-4, 1e-3, 1e-2, 1e-1, 1.0)
R_VALUES = (1e-3, 1e-1, 1.0)


def make_signals(n_frames):
    """Return Type I and Type II frames and the PN sequences."""
    return {"I": random_frames(n_frames), "II": bandpass_frames(n_frames)}, pn_sequences(n_frames + 1)


def stage_check():
    """Alias-free and PR answers for one stage of each option."""
    out = {}
    for option in (1, 2):
        t, a = stage_transfer(option)
        out[option] = {"alias_free": not np.any(a), "pr": float(np.ptp(np.abs(response(t)))) < 1e-9}
    return out


def tree_check():
    """Extreme values of the tree transfer functions and the white-input prediction."""
    out = {}
    for option in (1, 2):
        t, alias = tree_transfer(option)
        out[option] = {"alias_max": float(np.abs(alias).max()), "white_nmse_db": float(white_nmse_db(option))}
    return out


def group_delays():
    """Measured group delay of each filter, in samples."""
    filters = {"H0, F0": H, "H1, F1": modulated(H), "T1": stage_transfer(1)[0], "T2": stage_transfer(2)[0]}
    filters.update({f"V{k} path": h for k, h in enumerate(analysis_paths())})
    return {name: float(np.nanmedian(group_delay(h))) for name, h in filters.items()}


def table1(signals):
    """Average MSE of the filter bank, with no scrambler and no channel (Table 1)."""
    out = {}
    for name, x in signals.items():
        plain = transmit(x)
        for option in (1, 2):
            y = receive(plain, option, x.shape[0])
            out[f"{name},{option}"] = {"mse": float(frame_mse(x, y).mean()), "nmse_db": float(nmse_db(x, y))}
    return out


def snr_sweep(signals, pn):
    """Average MSE against SNR for each offset, with the scrambler on (items 2a to 2c)."""
    out = {}
    for name, x in signals.items():
        n = x.shape[0]
        s = transmit(x, pn).ravel()
        noise = unit_noise(s.size, np.random.default_rng(SEED + 1))
        for label, offset in CURVES:
            rotated = rotate(s, offset)
            for option in (1, 2):
                out[f"{name},{option},{label}"] = [
                    float(frame_mse(x, receive(add_noise(rotated, noise, snr), option, n, pn)).mean())
                    for snr in SNR_DB]
    return out


def per_frame_error(signals, pn, n_show=30):
    """Noise-free MSE of the first frames, for Type II and Option 2 (item 2d)."""
    x = signals["II"]
    s = transmit(x, pn).ravel()
    return {label: frame_mse(x, receive(rotate(s, offset), 2, x.shape[0], pn))[:n_show].tolist()
            for label, offset in CURVES if label != "-156.25"}


def floor_model(signals):
    """Predicted noise-free MSE for a large offset, from the input statistics (item 2d)."""
    out = {}
    for name, x in signals.items():
        kappa2 = float(np.mean(np.abs(x) ** 2) * np.mean(1 / np.maximum(np.abs(x) ** 2, 1)))
        out[name] = {"kappa2": kappa2, "floor": float(np.sqrt((1.5 + kappa2 / 2) / FRAME))}
    return out


def stock_study(refresh=False):
    """Tasks 1 to 4 of the mini-project."""
    close = load_close(refresh)
    volatility = rolling_volatility(daily_returns(close)).dropna()
    y = close.loc[volatility.index].to_numpy()
    v = volatility.to_numpy()
    predicted, filtered, _ = kalman_predict(y, v)

    def row(q, r):
        return {"q": q, "r": r, "gain": float(steady_gain(q, r)),
                **errors(y[1:], kalman_predict(y, v, q, r)[0][1:])}

    return {"close": close, "volatility": volatility, "dates": volatility.index, "y": y, "predicted": predicted,
            "kalman": errors(y[1:], predicted[1:]), "last_price": errors(y[1:], y[:-1]),
            "q_sweep": [row(q, R_DEFAULT) for q in Q_VALUES],
            "r_sweep": [row(1e-4, r) for r in R_VALUES],
            "examples": {q: kalman_predict(y, v, q, R_DEFAULT)[0] for q in (1e-5, 1e-4, 1e-2, 1.0)},
            "daily_std": float(np.std(np.diff(y))), "next_day": float(filtered[-1] + v[-1]),
            "steady_gain": float(steady_gain(1e-4, R_DEFAULT)), "mean_volatility": float(v.mean())}
