# Demand profile reconstruction

This project compares official Dutch standard gas profiles (`NEDU`) with methods
that learn from measured daily demand. It reconstructs JRC ENaGaD Netherlands
`DIS` for past years using weather, calendar and the measured annual total,
with whole-year validation. It does not forecast annual demand levels or
validate hourly demand.

**Status:** completed experiments and their scope are recorded in
[docs/results.md](docs/results.md); the current work package is in
[docs/spec.md](docs/spec.md).

## Setup

Python 3.13 and Git are required. Input files are already in `data/raw/`;
do not download additional data for the current work package.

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

For the frozen work package, see the individual commands in
[details](docs/details.md), or run
`python -m demand_forecasting.run_work_package --verify-repeat` after the
baseline. Repeating PDF extraction requires the authorized dev-only tool
`python -m pip install pypdf`.

Existing additional carrier options are `gas_total` and the `electricity`
test bench. Outputs go to `results/<carrier>/`: tables, figures, per-year
predictions and `metrics.json`. Years below the configured minimum coverage
are excluded and identified in the output. See [details](docs/details.md)
for output contracts and the synthetic demo.

## Repository layout

| Path | Purpose |
|---|---|
| `src/demand_forecasting/` | Alignment, features, methods, metrics and runners |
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
| LIN1, LIN2 | Frozen basic/enhanced weather-and-calendar RidgeCV models |
| TREE | Frozen histogram gradient boosting on raw weather and calendar |
| HYB | LIN2 backbone with a tree fitted to inner-year-out residuals |

## Data sources

| File | Format | Notes |
|---|---|---|
| `ENAGAD.csv` | JRC ENaGaD daily gas demand, as downloaded | Measured demand, `NL`, GWh per gas day. Carrier `heat` uses column `DIS` (distribution grid, residential + commercial); carrier `gas_total` uses `TOT` (all gas). Gas day D runs 06:00 to 06:00 the next day (local time). |
| `Profielen-*aardgas-*.zip` | Official Dutch standard gas profiles, zips as downloaded | Reference method `NEDU`: category weights under `nedu.weights` (default `G1A 0.75, G2A 0.25`; add `GXX` once its volume is known). |
| `Warmteprofiel *.xlsx` | WPG export: `time`, `Ruimteverwarming_W`, `Tapwater_W` (hourly, local time) | Not used at the moment (see the backup section in `docs/results.md`). |
| `uurgeg_<station>_*.txt` / `.zip` | KNMI hourly export (`uurgegevens`, the `.txt` or `.zip` as downloaded) with `T`, `FH`, `FF`, `Q` | Averaged to gas days automatically. List the files under `weather.path`. `weather.stations: nedu` uses the 6 official TAC stations and weights (260, 290, 380, 235, 280, 310), renormalised over the stations present. TAC is computed per station, then weighted. Cover up to 1 January after the last year. |
| `electricity.csv` (optional) | `timestamp_utc,value` | Hourly, UTC, e.g. `2018-02-28T23:00:00Z,12345`. Test bench only. |

## Documentation

- [Documentation index](docs/README.md)
- [Details and contracts](docs/details.md)
- [Results log](docs/results.md)
- [Technical reference](docs/technical_reference.md)
- [Work package](docs/spec.md) and [overnight report](docs/overnight_report.md)
- [Presentation](docs/presentation/standard_profiles_vs_learning.html)
- [Technical appendix](docs/presentation/standard_profiles_vs_learning_appendix.html)
