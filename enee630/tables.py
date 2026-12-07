"""This file builds the csv result tables used for the report."""
import csv
from pathlib import Path

from .params import SNR_DB


def write_csv(path, header, rows):
    """Write one CSV result table."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)


def write_results(r, results):
    """Write Table 1 and the MSE against SNR as CSV files."""
    t = r["table1"]
    write_csv(Path(results, "part1", "table1.csv"), ["signal", "frames", "mse_option_1", "mse_option_2"],
              [[s, r["n_frames"], f'{t[f"{s},1"]["mse"]:.12f}', f'{t[f"{s},2"]["mse"]:.12f}'] for s in ("I", "II")])
    write_csv(Path(results, "system", "mse_snr.csv"), ["signal", "option", "offset_hz"] + [f"{d} dB" for d in SNR_DB],
              [key.split(",") + [f"{v:.6f}" for v in values] for key, values in r["sweep"].items()])
