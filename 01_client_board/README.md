# Client board: simulation model, acceptance tests and bench data

The client's single-channel STIM board (bootstrapped Howland current pump, INA149 + TLE2141, MJD340 / MJD350
followers) is the reference the Rev 1 channel is built from. This folder holds its LTspice model, one simulation per
acceptance test, the bench capture scripts, and the raw data of the bench sessions.

## Contents

| Path | What it is |
|---|---|
| `model/client-board-model.asc` | LTspice model of the board; designators match the board |
| `model/*.lib`, `*.inc`, `*.asy` | Model library, electrode load cases, symbols |
| `model/vendor_models/` | Manufacturer SPICE models as downloaded (BAS16, BZX84C5V1, INA149, MJD340, MJD350, TLE2141) |
| `tests/A1-…` to `tests/A7-…` | One LTspice test bench per acceptance test: schematic (`.asc`), raw output (`.raw`, `.log`), result plots (`.png`) |
| `tests/B0-bringup/` | As-built bring-up session B0 (2026-11-06): raw and converted scope data, plots, photos |
| `tests/bench/preflight_*.csv` | Instrument pre-flight checks without a board (probe compensation, generator flatness) |
| `bench/*.py`, `bench/requirements.txt` | Lab-equipment capture scripts (below) |
| `bench/session_log.csv` | Every logged bench number: time, test, quantity, bench value, expected value, tolerance, pass flag |
| `bench/figs/` | Bench wiring and harness drawings |
| `deck/` | Current-pump characterisation deck and the stage design calculator |
| `BENCH-SESSION_30V.docx` | Bench session sheet for the ±30 V acceptance session |
| `BENCH-B0-SUMMARY.pdf` | B0 bring-up session record |

## Acceptance tests

Each row is one simulation and one bench measurement with the same stimulus, load and tolerance. Bench columns are
empty: the client board failed its as-built bring-up (B0), so the rows run on Rev 1 after its bring-up. Tags: [L]
LTspice (generic macromodels, no offset), [B] bench.

| ID | Test | Stimulus | Measure | Sim ±30 V [L] | Sim ±100 V [L] | Tol. |
|---|---|---|---|---|---|---|
| A1 | Bias point / bootstrap window | 2 and 5 mA pk, 300 Hz into 1 kΩ | VP−VN window, node voltages, rail current | window 4.97 V; 5 mA clips at +4.01 / −3.38 mA | window 19.4 V; 2.000 / 4.995 mA | ±2 V, ±20 % I |
| A2 | Accuracy vs command | DC 0.5, 1, 2, −2, 5, −5 mA into 1 kΩ | I_load error % | 0.000 % at 0.5–2 mA; ±5 mA clips | −0.09 % at ±5 mA | ±1 % |
| A3 | Step settling | 0→2 mA step, 1 µs edge, 1 kΩ | time to 1 %, overshoot | 2.75 µs, 18.4 % | 1.65 µs, 10.7 % | ±50 % t, ±10 pts |
| A4 | Frequency response | 2 mA pk, 1 Hz–10 kHz, 1 kΩ | I_load magnitude | flat to 10 kHz; loop peak +6.0 dB at 603 kHz | peak +6.5 dB at 741 kHz | ±0.5 dB |
| A5 | Output impedance | 2 mA DC, 1.0 → 2.2 kΩ | ΔI / ΔV | ΔI +0.015 %, Z 8.1 MΩ | same | bench ΔI < 0.1 % |
| A6 | Load reach | 5 mA DC, sweep R_load | R at 1 % drop | n/a | 13.75 kΩ sink, 14.3 kΩ source | ±10 % |
| A7 | Single-rail loss | 2 mA DC into 1 kΩ, one rail off / on | I_load peak | −5.9 / +6.6 mA | −9.7 / +23.4 mA | ±50 % |

Bench current is read as the voltage across a 1 kΩ 0.1 % load (DMM for DC, scope for AC), never with a series ammeter
above 1 kHz.

## Running the simulations

Open an `.asc` in LTspice 26.x and run it. Every directive is on the sheet; results go to the SPICE error log through
`.meas` (View → SPICE Error Log). Each bench steps the rails between ±30 V and ±100 V, so one run gives both sim
columns. The committed `.raw` / `.log` files are the runs quoted above (LTspice 26.0.2, 2026-10-27).

## Bench scripts

Python 3, `pip install -r bench/requirements.txt` (pyvisa, pyvisa-py, pyusb, pyserial, numpy, matplotlib).

| Script | Use |
|---|---|
| `instruments.py` | Instrument wrappers over pyvisa: Rigol DHO804 scope, DG1022 generator, Fluke 45, Korad supply |
| `bench_rig.py` | Session driver for the DHO804: `check`, `preflight`, `a1` … `a7`; prints bench vs expected, writes CSV and plots to `tests/<ID>/bench/`, appends to `session_log.csv` |
| `bench_tbs.py` | Same commands for the Tektronix TBS1102C (2 channels; handles its LSB-first waveform byte order) |
| `bringup.py` | Staged low-rail bring-up capture with pass / fail against the prediction |
| `b0_window.py` | Timed capture window used in B0 (writes the `_raw`, `_wave`, `_trend` CSVs) |
| `relay.py` | Runs a script with its prompts answered from a file, so operator and script can be on separate machines |

Always pass the measured load: `--rl <RL1> --rl2 <RL2>`. Run A1 first; if it shows no floating window at ±30 V, stop.

B0 data files: `_raw.csv` raw scope counts with the preamble in the `#` header lines, `_wave.csv` converted to volts,
`_startup.csv` the power-up capture, `_trend.csv` per-capture means and peak-to-peak. Conversion:
`V = (counts − YOFF) · YMULT + YZERO`, `t = XZERO + n · XINCR`.

## Authorship and AI-tool use

The test plan, model, test benches, bench work and every engineering decision are the channel designer's. Claude
(Anthropic's AI assistant) ran the LTspice sweeps the designer set up, processed the raw output into the values and
plots, wrote the capture scripts, converted the bench data, and formatted the session documents and the deck. Every
result was verified by the designer against the raw data in this folder.
