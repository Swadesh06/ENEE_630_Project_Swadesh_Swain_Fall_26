"""Kalman filter for next-day price prediction."""
import numpy as np

Q_DEFAULT = 1e-4
R_DEFAULT = 1e-2


def kalman_predict(y, v, q=Q_DEFAULT, r=R_DEFAULT):
    """Run the filter on state [P, V]. Returns next-day predictions, estimates, and gains."""
    f = np.array([[1.0, 1.0], [0.0, 0.0]])
    g = np.array([0.0, 1.0])
    h = np.array([1.0, 0.0])
    q_matrix = np.diag([q, 0.0])
    state = np.array([y[0], v[0]])
    cov = np.diag([r, 0.0])
    n = len(y)
    predicted, filtered, gain = np.empty(n), np.empty(n), np.empty(n)
    predicted[0], filtered[0], gain[0] = np.nan, y[0], 1.0
    for t in range(1, n):
        state = f @ state + g * v[t]
        cov = f @ cov @ f.T + q_matrix
        predicted[t] = state[0]
        k = cov @ h / (h @ cov @ h + r)
        state = state + k * (y[t] - h @ state)
        cov = cov - np.outer(k, h @ cov)
        filtered[t], gain[t] = state[0], k[0]
    return predicted, filtered, gain


def steady_gain(q, r):
    """Steady-state Kalman gain of the price state."""
    s = (q + np.sqrt(q * q + 4 * q * r)) / 2
    return s / (s + r)


def errors(actual, predicted):
    """RMSE, MAE, and MAPE of the predictions, and the lag-1 correlation of the prediction errors."""
    e = actual - predicted
    d = e - e.mean()
    return {"rmse": float(np.sqrt(np.mean(e ** 2))),
            "mae": float(np.mean(np.abs(e))),
            "mape": float(100 * np.mean(np.abs(e / actual))),
            "lag1": float(np.sum(d[:-1] * d[1:]) / np.sum(d * d))}
