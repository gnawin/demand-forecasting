# AGENTS.md — demand-forecasting

Read this file and `docs/spec.md` before doing anything. `docs/spec.md` defines the current work
package; this file holds the rules that apply to all work in this repo.

## What this project is

A comparison of the official Dutch standard gas profiles (code name `NEDU`) against methods that
learn from measured demand, on JRC ENaGaD NL `DIS` (daily, gas day). It reconstructs past years
given the weather and the annual total; it does not forecast levels.
Reference: `docs/technical_reference.md`, `docs/details.md`, `docs/results.md`.

## How to behave when working unattended

1. **Never stop to ask.** If something is not specified, do not decide it yourself either.
   Write the open point to `docs/overnight_report.md` under "Unspecified, skipped", skip that
   item, and continue with the next one.
2. **Two kinds of criteria, never mixed** (full lists in `docs/spec.md`):
   - *Engineering criteria* (tests pass, pipeline runs, baseline reproduces, tables written,
     lint clean): iterate on the code until they pass.
   - *Result gates* (how close new numbers are to the reference numbers; which method is
     better): compute, report, stop. **Never change a model, feature, window, parameter,
     metric or data filter to move a result number.** A number that differs from its
     reference is a finding to report, not a bug to fix.
3. **Work only on the branch named in `docs/spec.md`.** Do not commit to `main`, do not push,
   do not rewrite history, do not delete branches.
4. **One commit per work item**, message starting with the work item id (e.g. `1.5: ...`).
5. **Do not touch `src/demand_forecasting/hand/`.** That directory is reserved for code the
   author writes by hand. Do not create, edit, or generate files in it, and do not copy its
   intended contents anywhere else under that name.
6. Do not add runtime dependencies. `ruff` as a dev tool is allowed.
7. Do not download data. Everything needed is in `data/raw/`.
8. Do not edit or delete an existing test to make it pass. If an existing test must change
   because of the package rename (imports only), say so in the report.

## Conventions that must not change

1. **Whole-year validation.** Leave-one-year-out (train on all other years) or forward-only
   (train on earlier years only), as stated per work item. Never split by random days.
2. **No demand in features.** Inputs are weather and calendar only. No lagged or rolling demand.
3. **Fit every learned transform on training years only**: scaler, ridge penalty, any
   out-of-fold base. No tuning on the held-out year.
4. **Common support.** All methods in one table are scored on the same days.
5. **Rescaling.** Every method is scaled to the held-out year's measured annual total on the
   common support. There is no other rescaling mode in this work package.
6. **Official references are never fitted to measured demand.** They use published profile
   parameters, weather, and the published annual volumes in
   `data/reference/nedu_annual_volumes.csv`. The scope split uses those official annual
   volumes per year; it is never estimated from `DIS`.
7. **Gas day** D = D 06:00 to D+1 06:00 local time. KNMI `HH` is hour ending (UT). Profile
   files are hour ending in continuous CET (UTC+1, no DST).
8. **Weather** = 6 KNMI stations with the official TAC weights, renormalised per hour over the
   stations present.
9. **Indicators are defined on the measurement**: peak week = the 7 consecutive days with the
   highest measured mean; cold spells = fixed windows 24 Feb–4 Mar 2018 and 7–14 Feb 2021.
   Signed error = (rebuilt − measured) / measured. Do not redefine an indicator.
10. **Reproducibility.** Fixed seeds, pinned `requirements.lock`. Same inputs give the same
    numbers.

## Running

Windows, PowerShell, Python 3.13, project `.venv`.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.lock
.\.venv\Scripts\python.exe -m pip install -e . --no-deps
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m demand_forecasting.run_loyo --config config.yaml --carrier heat
```

Before the package rename (work item 0.2) the module path is `src.run_loyo`.
Run the tests after every change; all must pass. New behaviour gets a test.

## Recording results

`results/` is git-ignored. For every work item that produces numbers:

- Append a dated section `## Result N — <title> (<date>)` to `docs/results.md`, continuing the
  existing numbering. State setup, window, validation scheme, and the table.
- Copy the tables used to `docs/tables/result-N/` as CSV.
- Report numbers from the output files of the run you just made, never from memory or from
  the reference numbers in `docs/spec.md`.
- If a result looks surprisingly good, check for leakage before recording it.
