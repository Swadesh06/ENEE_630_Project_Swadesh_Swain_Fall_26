"""Figures."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter, NullFormatter

from .filters import analysis_paths, modulated, omega, response, stage_transfer, tree_transfer
from .params import H, SNR_DB

BLUE, ORANGE, AQUA, YELLOW, VIOLET = "#257de0", "#f47230", "#00b894", "#f2a600", "#6a4ce2"
INK, MUTED, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"

plt.rcParams.update({
    "font.family": "STIXGeneral", "mathtext.fontset": "stix", "font.size": 9,
    "text.color": INK, "axes.labelcolor": INK, "axes.titlecolor": INK,
    "axes.linewidth": 0.6, "axes.edgecolor": AXIS, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.5, "axes.axisbelow": True,
    "xtick.color": MUTED, "ytick.color": MUTED, "xtick.labelcolor": MUTED, "ytick.labelcolor": MUTED,
    "xtick.major.width": 0.5, "ytick.major.width": 0.5, "xtick.direction": "out", "ytick.direction": "out",
    "lines.linewidth": 1.2, "lines.markersize": 3.6, "legend.frameon": False, "legend.fontsize": 8,
    "savefig.bbox": "tight", "savefig.pad_inches": 0.02,
})

OPTION = {1: dict(color=BLUE, marker="o"), 2: dict(color=ORANGE, marker="s")}
REFERENCE = dict(color=MUTED, ls=":", lw=1.0, label=r"Option 2, $\Delta f = 0$ (2a)")


def save(fig, folder, name):
    """Write one figure as PNG."""
    Path(folder).mkdir(parents=True, exist_ok=True)
    fig.savefig(Path(folder) / f"{name}.png", dpi=300)
    plt.close(fig)


def decimal_log_axis(ax, ticks):
    """Label a log axis with plain decimal numbers."""
    ax.yaxis.set_ticks(ticks)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    ax.yaxis.set_minor_formatter(NullFormatter())


def pi_axis(ax, top=1.0):
    """Label a frequency axis in units of pi."""
    ax.set_xlim(0, top)
    ax.set_xlabel(r"$\omega / \pi$")


def db(x, floor=1e-12):
    """Magnitude in dB."""
    return 20 * np.log10(np.maximum(np.abs(x), floor))


def zero_phase(t, delay):
    """Remove a pure delay from a response."""
    return t * np.exp(1j * delay * omega(len(t)))


def lpf_hpf_figure(folder):
    """Part I, item a: magnitude and phase of the LPF and the HPF."""
    w = omega()
    half = w <= np.pi
    x = w[half] / np.pi
    fig, axes = plt.subplots(1, 2, figsize=(6.5, 2.3))
    for h, color, ls, label in ((H, BLUE, "-", r"LPF $H_0(z)$"), (modulated(H), ORANGE, "--", r"HPF $H_1(z)$")):
        r = response(h)[half]
        axes[0].plot(x, db(r / H.sum()), color=color, ls=ls, label=label)
        axes[1].plot(x, np.unwrap(np.angle(r)), color=color, ls=ls, label=label)
    axes[0].set_ylim(-90, 5)
    axes[0].set_ylabel("Magnitude (dB, 0 dB = 2050)")
    axes[1].set_ylabel("Unwrapped phase (rad)")
    axes[0].legend(loc="center right")
    axes[1].legend(loc="upper right")
    for ax in axes:
        pi_axis(ax)
    fig.tight_layout()
    save(fig, folder, "lpf_hpf")


def bank_figure(folder):
    """Part I: equivalent analysis filters, in the 10 log10 scale of project Figure 3."""
    x = omega() / np.pi
    fig, ax = plt.subplots(figsize=(6.5, 2.5))
    for path, color, label in zip(analysis_paths(), (BLUE, ORANGE, AQUA, YELLOW), ("V0", "V1", "V2", "V3")):
        r = np.abs(response(path))
        ax.plot(x, 10 * np.log10(np.maximum(r / r.max(), 1e-9)), color=color, label=label)
    ax.set_ylim(-40, 2)
    ax.set_ylabel(r"$10\,\log_{10}|H|$ (dB)")
    pi_axis(ax, 2.0)
    ax.legend(loc="center left", bbox_to_anchor=(1.0, 0.5))
    fig.tight_layout()
    save(fig, folder, "figure3_filter_bank")


def t1_t2_figure(folder):
    """Part I, Q1 and Q4: T1(z) and T2(z) of one two-channel stage."""
    w = omega()
    half = w <= np.pi
    x = w[half] / np.pi
    fig, axes = plt.subplots(2, 2, figsize=(6.5, 3.0), sharex=True)
    for col, (option, question) in enumerate(((1, "Q1"), (2, "Q4"))):
        z = zero_phase(response(stage_transfer(option)[0]), 30)[half]
        axes[0, col].plot(x, db(z), color=BLUE)
        axes[0, col].set_ylim(-40, 3)
        axes[0, col].set_title(rf"{question}: $T_{option}(z)$, Option {option}", fontsize=9)
        axes[1, col].plot(x, np.angle(z.real + 1e-12j) / np.pi, color=BLUE)
        axes[1, col].set_ylim(-0.1, 1.1)
        pi_axis(axes[1, col])
    axes[0, 0].set_ylabel("Magnitude (dB)")
    axes[1, 0].set_ylabel(r"Phase $+\,30\omega$ (units of $\pi$)")
    fig.tight_layout()
    save(fig, folder, "t1_t2")


def tree_figure(folder):
    """Part I: distortion and alias gain of the three-stage tree."""
    w = omega()
    half = w <= np.pi
    x = w[half] / np.pi
    fig, axes = plt.subplots(2, 2, figsize=(6.5, 3.0), sharex=True)
    for col, option in enumerate((1, 2)):
        t, alias = tree_transfer(option)
        axes[0, col].plot(x, zero_phase(t, 210)[half].real, color=BLUE)
        axes[0, col].set_ylim(-1.2, 1.2)
        axes[0, col].set_title(f"Option {option}", fontsize=9)
        axes[1, col].plot(x, np.abs(alias).max(axis=0)[half], color=BLUE)
        axes[1, col].set_ylim(0, 0.6)
        pi_axis(axes[1, col])
        for edge in (0.125, 0.25, 0.5):
            for row in (0, 1):
                axes[row, col].axvline(edge, color=AXIS, lw=0.6, ls=":")
    axes[0, 0].set_ylabel(r"$T(e^{j\omega})\,e^{j210\omega}$")
    axes[1, 0].set_ylabel("Largest alias gain")
    fig.tight_layout()
    save(fig, folder, "tree_transfer")


def log_ticks(low, high):
    """Decimal ticks of the 1, 2, 5 series inside a range."""
    ticks = [m * 10.0 ** e for e in range(-5, 1) for m in (1, 2, 5)]
    return [t for t in ticks if low <= t <= high]


def sweep_figures(data, folder):
    """Items 2a, 2b, and 2c: average MSE against SNR, one figure for each item."""
    limits = {}
    for signal in ("I", "II"):
        values = [v for key, curve in data.items() if key.startswith(f"{signal},") for v in curve]
        limits[signal] = (min(values) / 1.6, max(values) * 1.25)
    items = (("2a_no_offset", (("0", "-", True, ""),)),
             ("2b_offset_156", (("+156.25", "-", True, r", $+156.25$ Hz"), ("-156.25", "--", False, r", $-156.25$ Hz"))),
             ("2c_offset_25", (("25", "-", True, ""),)))
    for name, curves in items:
        fig, axes = plt.subplots(1, 2, figsize=(6.5, 2.6))
        for ax, signal in zip(axes, ("I", "II")):
            if name != "2a_no_offset":
                ax.semilogy(SNR_DB, data[f"{signal},2,0"], **REFERENCE)
            for option in (1, 2):
                for label, ls, filled, suffix in curves:
                    style = OPTION[option]
                    ax.semilogy(SNR_DB, data[f"{signal},{option},{label}"], ls=ls, color=style["color"],
                                marker=style["marker"], mfc=style["color"] if filled else "white",
                                label=f"Option {option}{suffix}")
            ax.set_ylim(*limits[signal])
            decimal_log_axis(ax, log_ticks(*limits[signal]))
            ax.set_title(f"Type {signal}", fontsize=9)
            ax.set_xticks(range(0, 21, 4))
            ax.set_xlabel("Channel SNR (dB)")
        axes[0].set_ylabel("Average MSE")
        handles, names = axes[0].get_legend_handles_labels()
        if name != "2a_no_offset":
            handles, names = handles[1:] + handles[:1], names[1:] + names[:1]
        rows = 1 if len(handles) <= 3 else 2
        fig.legend(handles, names, loc="lower center", ncol=-(-len(handles) // rows), bbox_to_anchor=(0.5, -0.01))
        fig.tight_layout(rect=(0, 0.03 + 0.07 * rows, 1, 1))
        save(fig, folder, name)


def per_frame_figure(data, folder):
    """Item 2d: noise-free MSE of each frame for Type II, Option 2."""
    styles = {"0": (MUTED, "o", r"$\Delta f = 0$"), "+156.25": (AQUA, "^", r"$\Delta f = 156.25$ Hz"),
              "25": (VIOLET, "s", r"$\Delta f = 25$ Hz")}
    fig, ax = plt.subplots(figsize=(6.5, 2.2))
    for label, (color, marker, text) in styles.items():
        ax.semilogy(data[label], color=color, marker=marker, label=text)
    decimal_log_axis(ax, (0.001, 0.002, 0.005, 0.01, 0.02, 0.05))
    ax.set_xlabel("Frame number")
    ax.set_ylabel("MSE of the frame")
    ax.legend(loc="center left", bbox_to_anchor=(1.0, 0.5))
    fig.tight_layout()
    save(fig, folder, "2d_frames")


def price_figure(study, folder):
    """Mini-project, Tasks 1 and 2: closing price and rolling volatility."""
    fig, axes = plt.subplots(2, 1, figsize=(6.5, 3.0), sharex=True)
    axes[0].plot(study["close"].index, study["close"].to_numpy(), color=BLUE, lw=0.9)
    axes[0].set_ylabel("AAPL close (USD)")
    axes[1].plot(study["volatility"].index, study["volatility"].to_numpy(), color=BLUE, lw=0.8)
    axes[1].set_ylabel("10-day volatility")
    fig.tight_layout()
    save(fig, folder, "task1_task2_prices")


def prediction_figure(study, folder, days=120):
    """Mini-project, Task 4: closing price and Kalman predictions."""
    dates, y = study["dates"], study["y"]
    fig, axes = plt.subplots(2, 1, figsize=(6.5, 3.6))
    axes[0].plot(dates, y, color=INK, lw=0.8, label="Close")
    axes[0].plot(dates, study["predicted"], color=ORANGE, lw=0.9, label=r"Kalman prediction, $Q = 10^{-4}$")
    axes[0].set_ylabel("USD")
    axes[0].legend(loc="upper left")
    window = slice(-days, None)
    axes[1].plot(dates[window], y[window], color=INK, lw=1.2, label="Close")
    colors = {1e-5: (BLUE, ":", "10^{-5}"), 1e-4: (ORANGE, "-", "10^{-4}"), 1e-2: (AQUA, "-.", "10^{-2}"),
              1.0: (YELLOW, "--", "1")}
    for q, (color, ls, text) in colors.items():
        axes[1].plot(dates[window], study["examples"][q][window], color=color, ls=ls, label=rf"$Q = {text}$")
    axes[1].set_ylabel("USD")
    low, high = axes[1].get_ylim()
    axes[1].set_ylim(low, high + 0.2 * (high - low))
    axes[1].legend(loc="upper left", ncol=5, columnspacing=1.0, handlelength=2.0)
    axes[1].tick_params(axis="x", labelsize=7)
    fig.tight_layout()
    save(fig, folder, "task4_predictions")
