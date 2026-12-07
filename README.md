# ENEE 630 Project

Multirate TX/RX system and Kalman stock predictor. Part II is in MATLAB. All other parts are in Python.

## Project Deliverables and their location in the repository

| Item in the project guidelines | Code | Results |
| --- | --- | --- |
| Part I: polyphase filters (Section 2.0) | `enee630/` | `results/part1/` |
| Part II: data scramble (Section 3.0) | `part2_matlab/` | `results/part2/` |
| Mini-project: Kalman filter (Section 4.0) | `enee630/` | `results/kalman/` |
| Items 2a to 2d: MSE against SNR (Section 1.0) | `enee630/` | `results/system/` |

## Requirements

- Python 3.10 or later.
- MATLAB for Part II.

## Run Part I, items 2a to 2d, and the mini-project (Python)

Clone the repository.

```bash
git clone https://github.com/Swadesh06/ENEE_630_Project_Swadesh_Swain_Fall_26.git
```

Go to the repository folder.

```bash
cd ENEE_630_Project_Swadesh_Swain_Fall_26
```

Make a Python environment. On Windows, the second command is `.venv\Scripts\activate`.

```bash
python3 -m venv .venv
```

```bash
source .venv/bin/activate
```

Install the packages.

```bash
pip install -r requirements.txt
```

Run the code. The run takes about 25 seconds. The run prints a summary and writes the figures and tables to `results/`.

```bash
python run_all.py
```

## Run Part II (MATLAB)

In MATLAB, in the Command Window, set the current folder to the repository folder (for example, `cd('/path/to/ENEE_630_Project_Swadesh_Swain_Fall_26')`). Then run this command.

```matlab
run('part2_matlab/run_part2.m')
```

Or alternatively run this terminal command which does the same. This command needs MATLAB on the PATH.

```bash
matlab -batch "run('part2_matlab/run_part2.m')"
```

The run prints Table 2 and writes `results/part2/`.

## Modifiable Arguments (Python)

| Argument | Result |
| --- | --- |
| `--frames N` | Uses N frames. The default is 1000. This option writes over the result files, so run `python run_all.py` again to get the 1000-frame results back. |
| `--refresh-prices` | Downloads the same AAPL prices again (4 January 2021 to 30 October 2026) and writes them to `data/aapl_close.csv`. The default uses this saved file. |

## File tree of this repo and their contents

| File | Content |
| --- | --- |
| `run_all.py` | Runs Part I, items 2a to 2d, the RX cost, and the mini-project |
| `part2_matlab/run_part2.m` | Runs Part II and writes Table 2 |
| `part2_matlab/scrambler.m` | TX scrambler |
| `part2_matlab/descrambler.m` | RX descrambler |
| `part2_matlab/pn_generator.m` | 26-bit LFSR PN generator |
| `part2_matlab/pn_masks.m` | Keys and masks of each sub-band |
| `part2_matlab/analysis_tree.m` | Part I analysis bank |
| `part2_matlab/synthesis_tree.m` | Part I synthesis bank |
| `part2_matlab/input_frames.m` | Type I and Type II frames |
| `part2_matlab/frame_mse.m` | MSE of each frame |
| `part2_matlab/scrambler_ops.m` | Operation count |
| `part2_matlab/project_constants.m` | Constants |
| `enee630/params.py` | Constants |
| `enee630/signals.py` | Type I and Type II frames |
| `enee630/filters.py` | Filter responses, T(z), alias functions |
| `enee630/filterbank.py` | Polyphase analysis and synthesis trees |
| `enee630/scrambler.py` | Python copy of the scrambler, for items 2a to 2d |
| `enee630/channel.py` | Serial frame, noise, frequency offset |
| `enee630/link.py` | TX and RX chains |
| `enee630/metrics.py` | MSE and NMSE |
| `enee630/complexity.py` | RX operation and memory counts |
| `enee630/stock.py` | Prices, returns, volatility |
| `enee630/kalman.py` | Kalman filter |
| `enee630/experiments.py` | All Python experiments |
| `enee630/figures.py` | Figures |
| `enee630/tables.py` | CSV result tables |
| `enee630/console.py` | Terminal layout |
| `data/aapl_close.csv` | Cached AAPL closing prices |
| `results/part1/` | Part I figures, Table 1, group delays, alias gain, and NMSE |
| `results/part2/` | Part II summary, Table 2, and PN masks |
| `results/system/` | Items 2a to 2d, the offset floor model, and the RX cost |
| `results/kalman/` | Mini-project figures, prediction errors, and the Q and R study |
| `results/summary.txt` | Python summary |
