"""This file builds the csv result tables used for the report."""
import csv
from pathlib import Path

from .params import SNR_DB, SYSTEM_DELAY


def write_csv(path, header, rows):
    """Write one CSV result table."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)


def write_results(r, results):
    """Write the CSV result tables."""
    t = r["table1"]
    write_csv(Path(results, "part1", "table1.csv"), ["signal", "frames", "mse_option_1", "mse_option_2"],
              [[s, r["n_frames"], f'{t[f"{s},1"]["mse"]:.12f}', f'{t[f"{s},2"]["mse"]:.12f}'] for s in ("I", "II")])
    write_csv(Path(results, "system", "mse_snr.csv"), ["signal", "option", "offset_hz"] + [f"{d} dB" for d in SNR_DB],
              [key.split(",") + [f"{v:.6f}" for v in values] for key, values in r["sweep"].items()])

    tree = r["tree"]
    write_csv(Path(results, "part1", "group_delays.csv"), ["filter", "group_delay_samples"],
              [[name, f"{delay:.1f}"] for name, delay in r["group_delay"].items()]
              + [["Full tree, with balance delays", SYSTEM_DELAY]])
    write_csv(Path(results, "part1", "tree_nmse.csv"),
              ["option", "largest_alias_gain", "nmse_db_white_theory", "nmse_db_type_I", "nmse_db_type_II"],
              [[o, f'{tree[o]["alias_max"]:.4f}', f'{tree[o]["white_nmse_db"]:.3f}',
                f'{t[f"I,{o}"]["nmse_db"]:.3f}', f'{t[f"II,{o}"]["nmse_db"]:.3f}'] for o in (1, 2)])
    write_csv(Path(results, "system", "floor_model.csv"), ["signal", "kappa2", "model_mse_floor"],
              [[s, f'{m["kappa2"]:.4f}', f'{m["floor"]:.6f}'] for s, m in r["floor_model"].items()])

    ops = r["rx_ops"]
    write_csv(Path(results, "system", "rx_ops.csv"), ["rx_form", "multiplications", "additions", "reduction"],
              [[name, m, a, f'{ops["Direct form"][0] / m:.1f}'] for name, (m, a) in ops.items()])
    memory = r["rx_memory"]
    write_csv(Path(results, "system", "rx_memory.csv"), ["rx_structure", "complex_state_words", "saving_percent"],
              [[name, words, f'{100 * (1 - words / memory["Direct form"]):.0f}'] for name, words in memory.items()])

    k = r["stock"]
    write_csv(Path(results, "kalman", "errors.csv"),
              ["predictor", "days", "rmse_usd", "mae_usd", "mape_percent", "lag1_correlation"],
              [[name, len(k["y"]) - 1, f'{e["rmse"]:.4f}', f'{e["mae"]:.4f}', f'{e["mape"]:.4f}', f'{e["lag1"]:.4f}']
               for name, e in (("Kalman, Q = 1e-4, R = 1e-2", k["kalman"]), ("Last price", k["last_price"]))])
    write_csv(Path(results, "kalman", "q_r_sweep.csv"),
              ["q", "r", "steady_gain", "rmse_usd", "mae_usd", "mape_percent", "lag1_correlation",
               "rmse_random_walk_usd"],
              [[f'{row["q"]:g}', f'{row["r"]:g}', f'{row["gain"]:.4f}', f'{row["rmse"]:.4f}', f'{row["mae"]:.4f}',
                f'{row["mape"]:.4f}', f'{row["lag1"]:.4f}',
                f'{k["daily_std"] / (row["gain"] * (2 - row["gain"])) ** 0.5:.4f}']
               for row in k["q_sweep"] + k["r_sweep"]])
    close = k["close"]
    write_csv(Path(results, "kalman", "values.csv"), ["quantity", "value"], [
        ["trading_days", len(close)],
        ["first_day", f"{close.index[0]:%Y-%m-%d}"],
        ["last_day", f"{close.index[-1]:%Y-%m-%d}"],
        ["last_close_usd", f'{k["y"][-1]:.2f}'],
        ["next_day_prediction_usd", f'{k["next_day"]:.4f}'],
        ["steady_gain", f'{k["steady_gain"]:.4f}'],
        ["daily_change_std_usd", f'{k["daily_std"]:.4f}'],
        ["mean_volatility", f'{k["mean_volatility"]:.5f}']])
