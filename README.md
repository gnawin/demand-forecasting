# Demand profile reconstruction

This project compares official Dutch standard gas profiles (`NEDU`) with methods
that learn from measured daily demand. It reconstructs JRC ENaGaD Netherlands
`DIS` (gas demand on the regional grids) for past years using weather, calendar
and the measured annual total, with whole-year validation. It does not forecast
annual demand levels or validate hourly demand.

## Main findings

- The official standard profiles cover about two thirds of regional-grid demand.
- A model learned from measured demand is more accurate than the best
  reconstruction from official material in every tested year (daily error 6.3%
  against 9.7%, 2018-2023, each year predicted from earlier years only).
- The gain originates in the third of demand that has no standard profile.

Start with the [technical note](docs/technical_note.md) or the
[presentation](docs/presentation/measured_data_vs_standard_profiles.html).
All experiments and their scope are recorded in [docs/results.md](docs/results.md).

The pipeline in `src/` was generated with an AI coding agent from the written
specification in [docs/spec.md](docs/spec.md). Its evaluation chain was
re-implemented by hand in `hand/` and reproduces the generated results year by
year; see section 5 of the technical note for what has and has not been verified.

## Setup

Python 3.13 and Git are required. Input files are already in `data/raw/`.

### Windows (PowerShell)

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.lock
python -m pip install -e . --no-deps
python -m pytest -q
```

### macOS / Linux

```sh
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.lock
python -m pip install -e . --no-deps
python -m pytest -q
```

Pinned runtime versions are in `requirements.lock`. Ruff is an optional
development tool: `python -m pip install ".[dev]"`.

## Run

```sh
python -m demand_forecasting.run_loyo --config config.yaml --carrier heat
```

For the reconstructions, model comparison and forward test, see the individual
commands in [details](docs/details.md), or run
`python -m demand_forecasting.run_work_package --verify-repeat` after the
baseline. Repeating the extraction of annual volumes from the PDF reports
additionally requires `python -m pip install pypdf`.

The independent re-implementation and the attribution analysis are run from the
repository root as scripts with `# %%` cells: `hand/model.py` and
`analysis/ablation.py`.

Existing additional carrier options are `gas_total` and the `electricity`
test bench. Outputs go to `results/<carrier>/`: tables, figures, per-year
predictions and `metrics.json`. Years below the configured minimum coverage
are excluded and identified in the output. See [details](docs/details.md)
for output contracts and the synthetic demo.

## Repository layout

| Path | Purpose |
|---|---|
| `src/demand_forecasting/` | Alignment, features, methods, metrics and runners |
| `hand/` | Independent hand-written re-implementation of data reading, indicators, the 7-term model and the leakage check |
| `analysis/` | Attribution of model terms; build script of the presentation |
| `tests/` | Unit and pipeline tests |
| `data/raw/` | Local source data and official profile archives |
| `data/reference/` | Published annual volumes and source citations |
| `data/processed/` | Generated aligned inputs (ignored by Git) |
| `results/` | Generated run outputs (ignored by Git) |
| `docs/` | Specifications, results, retained tables and documentation |
| `config.yaml` | Input paths, carrier settings and fixed windows |

## Methods

| Method | Description |
|---|---|
| A1 | Weekday-matched reference year |
| NEDU | Published hourly parameters and profile temperature, aggregated to gas days; no demand fit |
| B | Ridge regression on weather and calendar |
| C | Gradient boosting on weather and calendar |
| A* | Supplied external profile; disabled unless configured |
| A*b, A*b22, B+W | Backup external-profile fitting experiments; off by default |
| LIN0, LIN1, LIN2 | Weather-and-calendar RidgeCV models with 7, 24 and 52 terms |
| TREE | Frozen histogram gradient boosting on raw weather and calendar |
| HYB | LIN2 backbone with a tree fitted to inner-year-out residuals |
| R1-R5 | Reconstructions of total regional-grid demand: standard profile applied to all demand (R1), plus a constant remainder (R2), plus the publisher's curve for large users (R3), plus a learned remainder (R4), fully learned (R5) |

## Data sources

| File | Format | Notes |
|---|---|---|
| `ENAGAD.csv` | JRC ENaGaD daily gas demand, as downloaded | Measured demand, `NL`, GWh per gas day. Carrier `heat` uses column `DIS` (regional distribution grids: households, small businesses and larger metered users); carrier `gas_total` uses `TOT` (all gas). Gas day D runs 06:00 to 06:00 the next day (local time). |
| `Profielen-*aardgas-*.zip` | Official Dutch standard gas profiles, zips as downloaded | Reference method `NEDU`: category weights under `nedu.weights` (default `G1A 0.75, G2A 0.25`; add `GXX` once its volume is known). |
| `Warmteprofiel *.xlsx` | WPG export: `time`, `Ruimteverwarming_W`, `Tapwater_W` (hourly, local time) | Not used at the moment (see the backup section in `docs/results.md`). |
| `uurgeg_<station>_*.txt` / `.zip` | KNMI hourly export (`uurgegevens`, the `.txt` or `.zip` as downloaded) with `T`, `FH`, `FF`, `Q` | Averaged to gas days automatically. List the files under `weather.path`. `weather.stations: nedu` uses the 6 official TAC stations and weights (260, 290, 380, 235, 280, 310), renormalised over the stations present. TAC is computed per station, then weighted. Cover up to 1 January after the last year. |
| `electricity.csv` (optional) | `timestamp_utc,value` | Hourly, UTC, e.g. `2018-02-28T23:00:00Z,12345`. Test bench only. |

## Documentation

- [Technical note](docs/technical_note.md): question, method, results and verification status
- [Presentation](docs/presentation/measured_data_vs_standard_profiles.html)
- [Documentation index](docs/README.md)
- [Details and contracts](docs/details.md)
- [Results log](docs/results.md)
- [Specification](docs/spec.md) and [run report](docs/overnight_report.md) of the generated pipeline
- Hackathon (November 2026): [technical reference](docs/technical_reference.md),
  [presentation](docs/presentation/standard_profiles_vs_learning.html) and
  [technical appendix](docs/presentation/standard_profiles_vs_learning_appendix.html)
