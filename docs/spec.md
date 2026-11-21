# Work package spec — repo tidy, scope split, learned models, forward test, outputs

Branch: `phase1-overnight` (create from `main`; all commits go here).
Rules of conduct: `AGENTS.md`. This file defines what to build, in which order, and how to
judge it. All settings below are frozen. Do not tune any of them.

Final deliverable of the run: `docs/overnight_report.md` (section 9).

---

## 0. Repo tidy (do first)

**Acceptance for every item in this section:** all existing tests pass, and
`results/heat/tables/summary.csv` from `--carrier heat` is identical to the one produced on
`main` before any change (save that file first as the baseline; compare with a tolerance of
1e-9 on every numeric cell).

- **0.1 Python 3.13.** Set `.python-version` to `3.13`, `requires-python = ">=3.13"`, update
  the header of `requirements.lock`, and the commands in `README.md` and `docs/details.md`.
  Keep every pinned package version unchanged (they install on 3.13 as they are). Recreate
  `.venv` with `py -3.13`. Leave the environment note in `docs/technical_reference.md` as a
  historical record.
- **0.2 Package rename.** The package is currently named `src`. Move it to the standard
  layout: `src/demand_forecasting/` (so `src/metrics.py` becomes
  `src/demand_forecasting/metrics.py`, `src/methods/` becomes
  `src/demand_forecasting/methods/`). Update `pyproject.toml` (project name
  `demand-forecasting`, `[tool.setuptools.packages.find] where = ["src"]`), all imports in
  code and tests, and every command in the docs (`python -m demand_forecasting.run_loyo`).
  Use `git mv` so history follows the files.
- **0.3 Lint and format.** Add to `pyproject.toml`: ruff with `line-length = 120`,
  `target-version = "py313"`, lint rules `E, F, I, UP`, ignore `E501`. Run `ruff check --fix`
  and `ruff format` on `src` and `tests`. No behavioural change.
- **0.4 Raw data file names.** Rename the files in `data/raw/` whose names contain a browser
  suffix such as ` (1)` or ` (3)` to the same name without it (`git mv`). Change nothing else
  in `data/raw/`. Adjust `config.yaml` only if a path no longer matches.
- **0.5 `.gitignore`.** Add `.ruff_cache/`, `.DS_Store`, `.vscode/`.
- **0.6 README.** Rewrite `README.md` with: one-paragraph description; status line pointing
  to `docs/results.md`; setup for Windows (PowerShell) and macOS/Linux; how to run; repository
  layout; table of methods; table of data sources (keep the content of the current input
  table); pointers to the docs. **Do not state any result number or conclusion in the
  README.**
- **0.7 Docs index.** Add `docs/README.md` listing each file in `docs/` with one line each.

Not part of this work: licence, removing any data file, CI.

---

## 1. Frozen settings

| Setting | Value |
|---|---|
| Target | ENaGaD, country `NL`, column `DIS`, GWh per gas day |
| Weather | KNMI, 6 stations, TAC weights (existing pipeline input) |
| Years with official volumes | 2015–2023 |
| Main comparison window | 2016–2023 if GXX profiles are readable for all those years (item 1.4); otherwise 2020–2023. Always also report 2020–2023. |
| Learned methods alone | additionally reported on 2015–2025 |
| Rescaling | to the held-out year's measured annual total |
| Heating season | months 10, 11, 12, 1, 2, 3 |
| Cold spells | as in `config.yaml` |
| Heating threshold | 15.5 °C |

### Metrics (per held-out year, then mean over years)

- `nrmse_all`: RMSE of daily values / measured mean daily value of that year.
- `nrmse_heat`: same, heating-season days only.
- `nrmse_cold10`: same, on days with `temp_c` at or below the 10th percentile of `temp_c`
  over the whole evaluated period.
- `peak_week`: signed error of the mean over the 7 consecutive days with the highest measured
  mean. Report mean, mean absolute, min and max over years.
- `cold_spell_2018`, `cold_spell_2021`: signed error of the mean over each fixed window.

### Models

Daily frame `D`: the pipeline's aligned heat frame with `temp_c`, `wind_ms`, `ghi_wm2`, `tac`,
calendar columns. Weather lags are computed on the continuous daily weather series (they may
cross year boundaries; they contain no demand): `T1`, `T2`, `T3` = `temp_c` shifted by 1, 2, 3
days; `T7` = mean of `temp_c` over the current and previous 6 days. Days without a full set of
lags are dropped. Target for fitting: `y = value / mean(value over that calendar year)`.

`h(c) = max(0, 15.5 − c)`.

**LIN1 (basic linear).** Features:
- `h(temp_c)`, `h(T1)`, `h(T2)`, `h(T3)`, `h(T7)`, `h(tac)`
- `wind_ms`; `wind_ms · h(temp_c)`
- `ghi_wm2`; `ghi_wm2 · [h(temp_c) > 0]`
- `weekend` (Sat, Sun); `weekend · h(temp_c)`; `holiday`
- month dummies for months 2..12

**LIN2 (enhanced linear, the main model).** LIN1 plus:
- `h(temp_c)²`; `h(T7)²`; `wind_ms² · h(temp_c)`; `h(temp_c) · h(T7)`
- month dummy × `h(temp_c)` for months 2..12
- weekday dummies for days 1..6 (Tue..Sun, Monday is the base)
- `sin` and `cos` of `2π·k·day_of_year/365.25` for k = 1, 2, 3
- `ghi_wm2 · h(temp_c)`

Estimator for LIN1 and LIN2: `StandardScaler` then `RidgeCV(alphas=np.logspace(-3, 2, 12))`,
fitted on training years only. Predictions are clipped below at 1e-3, then rescaled.

**TREE.** `HistGradientBoostingRegressor(random_state=0, max_iter=300, learning_rate=0.05,
max_depth=4)` on raw features `temp_c, T1, T2, T3, T7, wind_ms, ghi_wm2, tac, day_of_week,
day_of_year`. Target `y`. Rescaled.

**HYB (linear backbone + tree on the residual).**
1. Within the training years, build an out-of-fold LIN2 prediction `ol` by an inner
   leave-one-year-out loop.
2. Fit the TREE estimator (same parameters) on the TREE features plus a column `base = ol`,
   with target `y / ol − 1`.
3. Prediction for the held-out year: `pl · (1 + tree(features, base = pl))`, where `pl` is
   LIN2 fitted on all training years. Rescaled.

These four are new methods next to the existing `A1`, `NEDU`, `B`, `C`. Do not modify the
existing methods or their parameters; the existing `summary.csv` must stay reproducible.

---

## 2. Scope split by official annual volumes

- **1.2 Volumes table.** Create `data/reference/nedu_annual_volumes.csv` with one row per
  year 2015–2023: `g1a_mln_m3`, `g2_mln_m3`, `mcf_year_mean`, `mismatch_pct`,
  `weather_corrected_volume_mln_m3`, plus `source_file` and `source_page` for each row.
  Extract the values from the annual reports ("Jaarverslag profielen aardgas") inside the
  `Profielen-*.zip` files. Conversion: 35.17 MJ/m³, so TWh = mln m³ × 35.17 / 3600.
  Compare what you extract with the table in section 8.1. **If a value differs, keep the
  value you extracted from the report, and list the difference in the report.** If a value
  cannot be found in the reports, leave the cell empty and list it; do not copy it from
  section 8.1.
- **1.3 Scope module.** For each year: official profile volume (G1A + G2, TWh), measured `DIS`
  annual total, share = profile volume / `DIS` total. Build two daily series:
  - `profile_part`: G1A daily profile shape × G1A annual volume + G2A daily profile shape ×
    G2 annual volume. Each profile's daily shape for the year is normalised to sum to 1 over
    the gas days of that year.
  - `rest` = measured `DIS` − `profile_part`.
  Report, for 2015–2021: mean daily level of each series, sensitivity to temperature
  (slope of daily value on `h(temp_c)`), and weekend effect (all year and Jun–Aug).
- **1.4 GXX availability.** Read the GXX profile for every year 2016–2023 (separate files for
  2016–2019 in `data/raw/`, inside the `Profielen-*.zip` from 2020). State per year whether
  it was read. This fixes the main window (section 1). If a year's GXX file has a different
  format that cannot be read with a documented, direct parser, mark that year unreadable; do
  not approximate it.
- **1.5 Five reconstructions of `DIS`.** Leave-one-year-out where something is learned.
  | Id | Profile users | Rest |
  |---|---|---|
  | R1 | official profile shape (existing `NEDU`: G1A 0.75, G2A 0.25) scaled to the full `DIS` annual total | — |
  | R2 | `profile_part` (official volume) | constant: (`DIS` annual − profile volume) / days |
  | R3 | `profile_part` | GXX daily shape scaled to (`DIS` annual − profile volume). All-official, nothing learned |
  | R4 | `profile_part` | LIN2 trained on `rest` of the training years, scaled to (`DIS` annual − profile volume) |
  | R5 | — | LIN2 trained on `DIS`, scaled to the `DIS` annual total |
  All five are scored against measured `DIS` with the section 1 metrics, on the main window
  and on 2020–2023. R1, R2, R4, R5 also on 2015–2023.
- **1.6 Model comparison.** LIN1, LIN2, TREE, HYB on `DIS`, leave-one-year-out, 2015–2025,
  all section 1 metrics. Also: per-year relative gain of HYB over LIN2 on `nrmse_all`
  (`1 − HYB/LIN2`), its mean, the number of years with gain > 0, and a bootstrap 95% interval
  over years (5000 resamples, `np.random.default_rng(0)`).
  Also LIN2 trained on only one other year (the year closest in time to the held-out year)
  and on the three closest years.
- **1.7 Share sensitivity.** Repeat R3, R4, R5 with the official profile volume of every year
  scaled so that the share equals each of 0.56, 0.60, 0.65, 0.70, 0.75, 0.81.

---

## 3. Forward-only test (phase 2)

Predict year `y` using only data from years before `y`. `y` = 2018, …, 2023.

- Learned: LIN2 on `DIS` (as R5) with three training sets: all earlier years from 2015; the
  3 years before `y`; the 1 year before `y`.
- Official: R3 for the same years (no change; year `y`'s profile was published before `y`).
- Also R4 with the forward-only training set "all earlier years".
- Rescaling to the measured annual total of `y`, as everywhere else.
- Report section 1 metrics per year and averaged, and for each learned variant the number of
  years in which its `nrmse_all` is lower than R3's.

If R3 is not available for some of these years (item 1.4), run the comparison on the years
where it is and say which.

---

## 4. Behaviour change and hourly output (phase 4)

- **4.1 Publisher's own figures.** One table from `nedu_annual_volumes.csv`: per year the
  mean MCF, mismatch %, and weather-corrected profile-user volume.
- **4.2 Yearly weather response.** For each year 2015–2025 separately, ordinary least squares
  on that year's days: `value ~ 1 + h(temp_c) + h(T7) + weekend`. Report per year: the
  response per degree (`coef h(temp_c) + coef h(T7)`), and the weather-normalised annual
  total = mean over the 11 weather years 2015–2025 of the annual total predicted by that
  year's coefficients. This is a description of the data. Do not present it as model skill.
- **4.3 Hourly curve as an output.** Hourly value = daily total × intraday share.
  - Daily total: LIN2 leave-one-year-out reconstruction of `DIS` (R5), 2015–2025.
  - Intraday share: from the official hourly profiles, G1A 0.75 + G2A 0.25, the share of each
    hour within its gas day.
  - Write `docs/outputs/hourly_heat_NL.csv` (`timestamp_utc`, `value_gwh`) and
    `docs/outputs/hourly_heat_NL.md` containing exactly these three statements:
    1. The daily totals are validated against measured daily data.
    2. The intraday shares are taken from the official standard profiles. For profile users
       (about two thirds of the volume) the sector monitors them at hourly level itself;
       this project has not validated them independently.
    3. Applying the same shares to non-profile users is an assumption.
  - **Do not compute or write any hourly error, hourly peak comparison, or hourly
    validation table.**

---

## 5. Engineering criteria — iterate until all pass

- `pytest -q` passes; the count of tests is not lower than on `main`.
- `--carrier heat` runs; existing `summary.csv` matches the baseline (section 0).
- `ruff check` and `ruff format --check` are clean.
- Every work item 1.2–1.7, 3, 4.1–4.3 has its Result section in `docs/results.md` and its
  CSV tables in `docs/tables/result-N/`.
- Each new function that computes a metric, a split, a rescaling, or a reconstruction has at
  least one test. Include a leakage test: the held-out year's daily demand must not influence
  its own prediction (changing those values, keeping the annual total, must leave the
  prediction unchanged).
- Running the whole work package twice gives identical tables.

## 6. Result gates — compute and report, never iterate

**Gate A (agreement with the reference numbers in section 8).** For every number in 8.2 and
8.3 that has a counterpart in your results: report reference, new value, difference. Mark
`PASS` if the absolute difference is at most 1.0 percentage point and the sign is the same;
otherwise `FAIL`. A `FAIL` is reported and left alone.

**Gate B (forward-only test).** State which row applies:

| Outcome | Row |
|---|---|
| LIN2 forward ("all earlier years") has lower `nrmse_all` than R3 in at least 5 of the 6 years (or all but one of the available years) | B1 |
| Otherwise | B2 |

Also state separately: whether "1 year before" is worse than "3 years before" by more than
1.0 percentage point of mean `nrmse_all`; and the 2022 values on their own.

Whatever the gates show, finish all remaining computations. Do not change anything in
response to a gate.

## 7. What is out of scope

Other countries; more weather years than 2015–2025; any validation at hourly level; WPG;
conversion of gas to heat demand; predicting annual levels; uncertainty intervals;
electricity. Do not start any of these.

---

## 8. Reference numbers (from an exploratory, unreviewed calculation on 18 Nov 2026)

**These are for Gate A only. They are not targets. They may be wrong.**

### 8.1 Annual volumes as transcribed earlier (check against the reports)

| Year | G1A mln m³ | G2 mln m³ | Profile TWh | DIS TWh | Share |
|---|---|---|---|---|---|
| 2015 | 8856 | 3097 | 116.8 | 183.3 | 63.7% |
| 2016 | 9686 | 3241 | 126.3 | 190.1 | 66.4% |
| 2017 | 9322 | 3184 | 122.2 | 186.3 | 65.6% |
| 2018 | 9368 | 3152 | 122.3 | 184.5 | 66.3% |
| 2019 | 8832 | 3023 | 115.8 | 177.6 | 65.2% |
| 2020 | 8185 | 2748 | 106.8 | 167.1 | 63.9% |
| 2021 | 9288 | 2960 | 119.7 | 183.7 | 65.1% |
| 2022 | 6982 | 2251 | 90.2 | 141.8 | 63.6% |
| 2023 | 6252 | 2029 | 80.9 | 136.1 | 59.5% |

Mean MCF: 0.98–1.01 in 2016–2021, 0.872 in 2022, 0.891 in 2023. Mismatch: 11.7–13.2% in
2016–2021, 19.4% in 2022, 16.9% in 2023. Weather-corrected profile-user volume: 12441 (2021),
10747 (2022), 9165 (2023) mln m³.

Scope features 2015–2021: profile users mean about 324 GWh/d, about 52 GWh/d per degree,
weekend −4%; rest mean about 173 GWh/d, about 10 per degree, weekend −17% (summer −27%).

### 8.2 Reconstructions

2020–2023:

| Id | nrmse_all | peak_week (mean) | cold_spell_2021 |
|---|---|---|---|
| R1 | 19.0% | +12.9% | +15.5% |
| R2 | 15.9% | −13.4% | −11.9% |
| R3 | 10.4% | +1.3% | +3.3% |
| R4 | 7.1% | −0.9% | −1.5% |
| R5 | 7.2% | −1.7% | −3.9% |

2015–2023 `nrmse_all`: R1 18.1%, R2 15.1%, R4 6.4%, R5 5.8%.

The learner used for the "rest" and for R5 in that calculation is not documented. If R4 or
R5 differ from these by more than the Gate A tolerance, report it; that is a plausible cause.

Share sensitivity (0.56 to 0.81): R3 `nrmse_all` 9.6–13.1%, peak week −1.7% to +5.9%;
R4 6.0–7.0%; R5 unchanged.

### 8.3 Models, leave-one-year-out, 2015–2025

| Model | nrmse_all | nrmse_heat | nrmse_cold10 | peak_week (mean) | cold spells 2018, 2021 |
|---|---|---|---|---|---|
| LIN1 | 7.6% | 5.7% | 4.9% | −4.0% | −4.2%, −5.7% |
| TREE | 6.4% | | | −2.6% | −7.2%, −9.4% |
| LIN2 | 5.7% | 4.7% | 3.7% | −0.8% | −1.2%, −2.6% |
| HYB | 5.6% | 4.8% | 4.0% | −1.1% | −1.3%, −6.2% |

HYB gain over LIN2: 1.4%, interval −1.8% to +4.8%, better in 7 of 11 years.
LIN2 trained on one year: 6.5%; on three years: 5.7%.

Existing methods on `main` (must reproduce exactly, section 0): `NEDU` peak week +12.1%,
nRMSE 19.1%; `B` −3.1%, 8.8%; `C` −1.4%, 7.7%.

---

## 9. `docs/overnight_report.md`

Write this last, and keep it updated as you go so that an interrupted run still leaves it.

1. Status per work item: done / partly / skipped, with the commit hash.
2. Engineering criteria (section 5): each one, pass or fail.
3. Gate A table: reference, new, difference, PASS/FAIL, for every number.
4. Gate B: row and the supporting per-year table.
5. Volumes table check (item 1.2): every difference from 8.1, with page references.
6. Main window decision (item 1.4): which years' GXX profiles were read.
7. "Unspecified, skipped": every point where this spec did not say what to do.
8. Any existing test that was changed, and why.
9. Anything that looked surprisingly good, and the leakage check done on it.
