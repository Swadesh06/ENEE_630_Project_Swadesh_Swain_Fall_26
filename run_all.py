"""Run Part I, items 2a to 2d, the RX cost, and the mini-project. Part II runs in MATLAB."""
import argparse
import csv
import time
from pathlib import Path

from enee630 import experiments as ex
from enee630 import figures as fig
from enee630.complexity import rx_filter_counts, rx_memory_words
from enee630.console import Console
from enee630.params import FS, N_FRAMES, SEED, SYSTEM_DELAY
from enee630.tables import write_results

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"


def matlab_check(table, n_frames):
    """Compare MATLAB Table 2 with Table 1, Option 1."""
    path = RESULTS / "part2" / "table2.csv"
    if not path.exists():
        return "Run part2_matlab/run_part2.m"
    with path.open() as handle:
        rows = {row["signal"]: row for row in csv.DictReader(handle)}
    if any(int(row["frames"]) != n_frames for row in rows.values()):
        return "Not checked, the frame counts differ"
    mse = {s: float(rows[s]["mse_with_scrambler"]) for s in ("I", "II")}
    same = all(abs(mse[s] - table[f"{s},1"]["mse"]) <= 1e-9 * table[f"{s},1"]["mse"] for s in ("I", "II"))
    return "Yes" if same else "No"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--frames", type=int, default=N_FRAMES, help="frames for each simulation")
    parser.add_argument("--refresh-prices", action="store_true", help="download the stock prices again")
    args = parser.parse_args(argv)

    start = time.time()
    out = Console()
    r = {"n_frames": args.frames}

    out.line("ENEE 630 Project (Python)")
    out.line(f"{args.frames} frames, seed {SEED}, sample rate {FS / 1000:g} kHz")

    out.heading("Part I: polyphase filters")
    signals, pn = ex.make_signals(args.frames)
    r["group_delay"] = ex.group_delays()
    r["tree"] = ex.tree_check()
    r["table1"] = t = ex.table1(signals)
    check = ex.stage_check()

    def yes(flag):
        return "Yes" if flag else "No"

    out.pair("Group delay of each filter", f"{r['group_delay']['H0, F0']:.0f} samples")
    out.pair("Group delay of T1 and T2", f"{r['group_delay']['T1']:.0f} samples")
    out.pair("Delay of the full tree", f"{SYSTEM_DELAY} samples")
    out.table(["One stage", "Option 1", "Option 2"],
              [["Alias-free", yes(check[1]["alias_free"]), yes(check[2]["alias_free"])],
               ["PR", yes(check[1]["pr"]), yes(check[2]["pr"])]])
    out.table(["Table 1: average MSE", "Option 1", "Option 2"],
              [["Type I: random data", f"{t['I,1']['mse']:.5f}", f"{t['I,2']['mse']:.5f}"],
               ["Type II: band pass", f"{t['II,1']['mse']:.5f}", f"{t['II,2']['mse']:.5f}"]])
    part1 = RESULTS / "part1"
    fig.lpf_hpf_figure(part1)
    fig.bank_figure(part1)
    fig.t1_t2_figure(part1)
    fig.tree_figure(part1)

    out.heading("Part II: data scrambler")
    out.pair("Code", "part2_matlab/run_part2.m (MATLAB)")
    out.pair("Table 2 equals Table 1", matlab_check(t, args.frames))

    out.heading("Items 2a to 2c: MSE against SNR")
    r["sweep"] = s = ex.snr_sweep(signals, pn)
    r["per_frame"] = ex.per_frame_error(signals, pn)
    r["floor_model"] = ex.floor_model(signals)
    names = (("0", "2a: no offset"), ("+156.25", "2b: +156.25 Hz"), ("-156.25", "2b: -156.25 Hz"), ("25", "2c: 25 Hz"))
    out.line("Option 2, average MSE at 0, 10, and 20 dB")
    for signal in ("I", "II"):
        out.table([f"Type {signal}", "0 dB", "10 dB", "20 dB"],
                  [[text] + [f"{s[f'{signal},2,{key}'][i]:.4f}" for i in (0, 10, 20)] for key, text in names])
    system = RESULTS / "system"
    fig.sweep_figures(s, system)
    fig.per_frame_figure(r["per_frame"], system)

    out.heading("RX cost for one frame")
    r["rx_memory"] = memory = rx_memory_words()
    r["rx_ops"] = ops = rx_filter_counts()
    direct, *_, final = ops.values()
    out.table(["Form", "Mult.", "Additions", "Words"],
              [["Direct form", f"{direct[0]:,}", f"{direct[1]:,}", f"{memory['Direct form']}"],
               ["Polyphase", f"{final[0]:,}", f"{final[1]:,}", f"{memory['Polyphase, balance at TX']}"]])

    out.heading("Mini-project: Kalman filter")
    study = ex.stock_study(args.refresh_prices)
    close = study["close"]
    out.pair("Prices", f"AAPL, {len(close)} days to {close.index[-1]:%Y-%m-%d}")
    out.pair("Steady-state gain", f"{study['steady_gain']:.4f}")
    out.pair("RMSE, Kalman", f"{study['kalman']['rmse']:.2f} USD")
    out.pair("RMSE, last price", f"{study['last_price']['rmse']:.2f} USD")
    out.pair("Lag-1 error correlation",
             f"{study['kalman']['lag1']:.2f} (Kalman), {study['last_price']['lag1']:.2f} (last price)")
    out.pair("Next-day prediction", f"{study['next_day']:.2f} USD")
    kalman = RESULTS / "kalman"
    fig.price_figure(study, kalman)
    fig.prediction_figure(study, kalman)
    r["stock"] = study

    write_results(r, RESULTS)
    out.line()
    out.line(f"Finished in {time.time() - start:.0f} s. See results/.")
    (RESULTS / "summary.txt").write_text("\n".join(out.lines) + "\n", encoding="utf-8")
    return r


if __name__ == "__main__":
    main()
