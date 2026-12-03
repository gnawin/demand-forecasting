# Overnight report

Run started 21 November 2026. Branch: `phase1-overnight`, created from `main`.
Frozen models, metrics and result gates are defined in [spec.md](spec.md).

## Authorized amendment

21 November 2026: the user permits installing `pypdf` in `.venv` as a dev-only
PDF extraction tool for item 1.2. It must not be added to `requirements.lock`
or runtime dependencies. Extraction, source-page citations, difference reporting
and empty cells for unavailable values remain required. Before this amendment,
the already installed system Python 3.12 `pypdf` was used for read-only inspection.

## Status per work item

| Item | Status | Commit | Evidence |
|---|---|---|---|
| Baseline | done | main | 45 tests passed on Python 3.12.10; heat ran; summary saved to `results/baseline/summary.csv`. |
| 0.1 | done | 9a31479 | Python 3.13.1; all pins unchanged; 45 tests passed; heat baseline identical within absolute 1e-9. |
| 0.2 | done | 2044648 | Standard src layout, git moves; 45 tests passed; heat baseline PASS. |
| 0.3 | done | 4fdcf77 | Ruff 0.17.6 check/format clean; 45 tests passed; heat baseline PASS. |
| 0.4 | done | 4045ae3 | Two zip files renamed with git; 45 tests passed, heat baseline PASS, Ruff clean. |
| 0.5 | done | 4f3c0ff | Ignore entries added; 45 tests passed, heat baseline PASS, Ruff clean. |
| 0.6 | done | b7eb69f | README rewritten; original input table retained; 45 tests passed, heat baseline PASS, Ruff clean. |
| 0.7 | done | 57ea0f8 | Docs indexed; 45 tests passed, heat baseline PASS, Ruff clean. |
| 1.2 | done | 9078a89 | Result 3; all fields found; 46 tests passed; heat baseline PASS; Ruff clean. |
| 1.3 | partly | f050100 | Result 4; split, means and slopes done; weekend effects unspecified; 47 tests passed, baseline PASS, Ruff clean. |
| 1.4 | done | 04c3003 | Result 5; all eight GXX years read; 49 tests passed; baseline PASS; Ruff clean. |
| 1.5 | done | 9665f09 | Result 6; all three windows; 52 tests passed including held-out-demand permutation; baseline PASS; Ruff clean. |
| 1.6 | partly | 9b22bb8 | Result 7; four models and bootstrap done; tied closest-year folds skipped; 55 tests passed; baseline PASS; Ruff clean. |
| 1.7 | done | 3302a1d | Result 8; all six shares and applicable windows; 56 tests passed; R5 unchanged across shares; baseline PASS; Ruff clean. |
| 3 | done | ac869ec | Result 9; all six forward years; training membership retained; 57 tests passed; baseline PASS; Ruff clean. |
| 4.1 | done | 2eb085f | Result 10; publisher MCF, mismatch and corrected volumes; 57 tests passed; baseline PASS; Ruff clean. |
| 4.2 | done | 1f4de67 | Result 11; descriptive coefficients and 121 weather-year totals; 58 tests passed; baseline PASS; Ruff clean. |
| 4.3 | done | 3338de1 | Result 12; 96,288 hours preserve 4,012 daily totals; exactly three statements; 60 tests passed; baseline PASS; Ruff clean. |

## Engineering criteria

All engineering criteria **PASS**. Undefined outputs remain explicitly skipped,
not filled in using invented definitions.

| Criterion (spec section 5) | Status | Evidence |
|---|---|---|
| Tests pass; count not lower than main | PASS | 62 passed; baseline was 45. |
| Heat runs; existing summary matches baseline | PASS | Run after every work item; every numeric cell compared with absolute tolerance 1e-9 and zero relative tolerance. |
| Ruff check and format check clean | PASS | `ruff check src tests` and `ruff format --check src tests`; 40 Python files. |
| Every numeric item has its Result and CSV tables | PASS | Results 3-12 cover 1.2-1.7, 3, 4.1-4.3; Result 13 records gates. |
| New computation tests, including leakage | PASS | New tests cover splits, normalized targets, frozen features, all reconstructions/models, metrics, bootstrap, descriptive OLS, gates and DST energy conservation. Original seven test bodies/assertions are AST-identical to main. |
| Whole package repeated identically | PASS | Two complete runs; 29 outputs byte-identical, including all result CSVs, extracted volume CSV, results log, hourly CSV and its statements. [Paired SHA-256 evidence](tables/result-13/reproducibility.csv). |

Reproduce with `python -m demand_forecasting.run_work_package --verify-repeat`
after running the heat baseline. Python 3.13.1; all original package pins retained.
No runtime dependency added. The reserved `src/demand_forecasting/hand/` directory
was not created or touched. Raw data changes are exactly the two requested
filename renames. Nothing was pushed.

## Gate A

Gate A: percentages and percentage-point differences; PASS requires absolute difference <= 1.0 and the same sign, using unrounded values. The two HYB year counts agree exactly. The reference does not identify the share-sensitivity window: all computed windows are shown explicitly, without selecting one to improve agreement; unavailable R3 2015-2023 counterparts are blank. Closest-year full-window comparisons have no counterpart because the tie-break is unspecified. The reference R4/R5 learner was undocumented; current R4/R5 use the frozen LIN2, with training restricted to other years within each reported window. No difference was used to alter models, windows, metrics or inputs.

PASS: 64, SKIPPED: 6, FAIL: 5.

| comparison | unit | reference | new | difference | status |
| --- | --- | --- | --- | --- | --- |
| 8.2 2020-2023 R1 nrmse_all | percent | 19 | 18.9878 | -0.0122109 | PASS |
| 8.2 2020-2023 R1 peak_week | percent | 12.9 | 12.8764 | -0.0235683 | PASS |
| 8.2 2020-2023 R1 cold_spell_2021 | percent | 15.5 | 15.5119 | 0.0119486 | PASS |
| 8.2 2020-2023 R2 nrmse_all | percent | 15.9 | 15.8597 | -0.0403075 | PASS |
| 8.2 2020-2023 R2 peak_week | percent | -13.4 | -13.3953 | 0.00471535 | PASS |
| 8.2 2020-2023 R2 cold_spell_2021 | percent | -11.9 | -11.8732 | 0.0268431 | PASS |
| 8.2 2020-2023 R3 nrmse_all | percent | 10.4 | 10.4495 | 0.0495224 | PASS |
| 8.2 2020-2023 R3 peak_week | percent | 1.3 | 1.28122 | -0.0187817 | PASS |
| 8.2 2020-2023 R3 cold_spell_2021 | percent | 3.3 | 3.27531 | -0.0246898 | PASS |
| 8.2 2020-2023 R4 nrmse_all | percent | 7.1 | 7.84195 | 0.741954 | PASS |
| 8.2 2020-2023 R4 peak_week | percent | -0.9 | -0.636685 | 0.263315 | PASS |
| 8.2 2020-2023 R4 cold_spell_2021 | percent | -1.5 | 0.3042 | 1.8042 | FAIL |
| 8.2 2020-2023 R5 nrmse_all | percent | 7.2 | 7.9682 | 0.7682 | PASS |
| 8.2 2020-2023 R5 peak_week | percent | -1.7 | -0.969875 | 0.730125 | PASS |
| 8.2 2020-2023 R5 cold_spell_2021 | percent | -3.9 | 2.36567 | 6.26567 | FAIL |
| 8.2 2015-2023 R1 nrmse_all | percent | 18.1 | 18.1174 | 0.0174162 | PASS |
| 8.2 2015-2023 R2 nrmse_all | percent | 15.1 | 15.0542 | -0.0457923 | PASS |
| 8.2 2015-2023 R4 nrmse_all | percent | 6.4 | 6.35411 | -0.0458935 | PASS |
| 8.2 2015-2023 R5 nrmse_all | percent | 5.8 | 5.81134 | 0.0113429 | PASS |
| 8.2 share range [2016-2023] R3 nrmse_all min | percent | 9.6 | 8.53474 | -1.06526 | FAIL |
| 8.2 share range [2016-2023] R3 nrmse_all max | percent | 13.1 | 12.7093 | -0.390748 | PASS |
| 8.2 share range [2016-2023] R3 peak_week min | percent | -1.7 | -1.48065 | 0.219354 | PASS |
| 8.2 share range [2016-2023] R3 peak_week max | percent | 5.9 | 6.33718 | 0.437175 | PASS |
| 8.2 share range [2016-2023] R4 nrmse_all min | percent | 6 | 5.78869 | -0.211312 | PASS |
| 8.2 share range [2016-2023] R4 nrmse_all max | percent | 7 | 6.37295 | -0.627048 | PASS |
| 8.2 share range [2016-2023] R5 unchanged | percent | 0 | 0 | 0 | PASS |
| 8.2 share range [2020-2023] R3 nrmse_all min | percent | 9.6 | 9.74398 | 0.143985 | PASS |
| 8.2 share range [2020-2023] R3 nrmse_all max | percent | 13.1 | 13.9416 | 0.84155 | PASS |
| 8.2 share range [2020-2023] R3 peak_week min | percent | -1.7 | -0.996012 | 0.703988 | PASS |
| 8.2 share range [2020-2023] R3 peak_week max | percent | 5.9 | 6.94467 | 1.04467 | FAIL |
| 8.2 share range [2020-2023] R4 nrmse_all min | percent | 6 | 7.59942 | 1.59942 | FAIL |
| 8.2 share range [2020-2023] R4 nrmse_all max | percent | 7 | 7.93446 | 0.934457 | PASS |
| 8.2 share range [2020-2023] R5 unchanged | percent | 0 | 0 | 0 | PASS |
| 8.2 share range [2015-2023] R3 nrmse_all min | percent | 9.6 |  |  | SKIPPED |
| 8.2 share range [2015-2023] R3 nrmse_all max | percent | 13.1 |  |  | SKIPPED |
| 8.2 share range [2015-2023] R3 peak_week min | percent | -1.7 |  |  | SKIPPED |
| 8.2 share range [2015-2023] R3 peak_week max | percent | 5.9 |  |  | SKIPPED |
| 8.2 share range [2015-2023] R4 nrmse_all min | percent | 6 | 6.11746 | 0.117458 | PASS |
| 8.2 share range [2015-2023] R4 nrmse_all max | percent | 7 | 7.05226 | 0.0522624 | PASS |
| 8.2 share range [2015-2023] R5 unchanged | percent | 0 | 0 | 0 | PASS |
| 8.3 LIN1 nrmse_all | percent | 7.6 | 7.57435 | -0.0256514 | PASS |
| 8.3 LIN1 nrmse_heat | percent | 5.7 | 5.7021 | 0.0020999 | PASS |
| 8.3 LIN1 nrmse_cold10 | percent | 4.9 | 4.87238 | -0.0276169 | PASS |
| 8.3 LIN1 peak_week | percent | -4 | -4.00596 | -0.00596086 | PASS |
| 8.3 LIN1 cold_spell_2018 | percent | -4.2 | -4.10578 | 0.0942203 | PASS |
| 8.3 LIN1 cold_spell_2021 | percent | -5.7 | -5.73972 | -0.0397249 | PASS |
| 8.3 TREE nrmse_all | percent | 6.4 | 6.39973 | -0.000272779 | PASS |
| 8.3 TREE peak_week | percent | -2.6 | -2.78904 | -0.189037 | PASS |
| 8.3 TREE cold_spell_2018 | percent | -7.2 | -7.62704 | -0.42704 | PASS |
| 8.3 TREE cold_spell_2021 | percent | -9.4 | -8.94463 | 0.455373 | PASS |
| 8.3 LIN2 nrmse_all | percent | 5.7 | 5.67622 | -0.0237828 | PASS |
| 8.3 LIN2 nrmse_heat | percent | 4.7 | 4.65378 | -0.0462158 | PASS |
| 8.3 LIN2 nrmse_cold10 | percent | 3.7 | 3.69835 | -0.00164912 | PASS |
| 8.3 LIN2 peak_week | percent | -0.8 | -0.795904 | 0.00409595 | PASS |
| 8.3 LIN2 cold_spell_2018 | percent | -1.2 | -1.0517 | 0.148299 | PASS |
| 8.3 LIN2 cold_spell_2021 | percent | -2.6 | -2.53426 | 0.0657446 | PASS |
| 8.3 HYB nrmse_all | percent | 5.6 | 5.6036 | 0.00360433 | PASS |
| 8.3 HYB nrmse_heat | percent | 4.8 | 4.81517 | 0.0151675 | PASS |
| 8.3 HYB nrmse_cold10 | percent | 4 | 4.05953 | 0.059534 | PASS |
| 8.3 HYB peak_week | percent | -1.1 | -1.20798 | -0.107977 | PASS |
| 8.3 HYB cold_spell_2018 | percent | -1.3 | -1.8154 | -0.515397 | PASS |
| 8.3 HYB cold_spell_2021 | percent | -6.2 | -6.07339 | 0.126613 | PASS |
| 8.3 HYB mean_gain | percent | 1.4 | 1.34994 | -0.0500648 | PASS |
| 8.3 HYB bootstrap_lower | percent | -1.8 | -1.85315 | -0.053152 | PASS |
| 8.3 HYB bootstrap_upper | percent | 4.8 | 4.94629 | 0.146286 | PASS |
| 8.3 HYB positive_years | years (exact agreement) | 7 | 7 | 0 | PASS |
| 8.3 HYB years | years (exact agreement) | 11 | 11 | 0 | PASS |
| 8.3 LIN2 closest 1, full 2015-2025 (ties unspecified) | percent | 6.5 |  |  | SKIPPED |
| 8.3 LIN2 closest 3, full 2015-2025 (ties unspecified) | percent | 5.7 |  |  | SKIPPED |
| 8.3 existing NEDU peak_week_error_pct_mean | percent | 12.1 | 12.0758 | -0.0242396 | PASS |
| 8.3 existing NEDU nrmse_pct_mean | percent | 19.1 | 19.0763 | -0.0237411 | PASS |
| 8.3 existing B peak_week_error_pct_mean | percent | -3.1 | -3.05022 | 0.0497781 | PASS |
| 8.3 existing B nrmse_pct_mean | percent | 8.8 | 8.82613 | 0.0261312 | PASS |
| 8.3 existing C peak_week_error_pct_mean | percent | -1.4 | -1.35959 | 0.0404133 | PASS |
| 8.3 existing C nrmse_pct_mean | percent | 7.7 | 7.65706 | -0.0429445 | PASS |

## Gate B

**B1**: LIN2 using all earlier years beats R3 in 6 of 6 available years.

One prior year minus three prior years: 1.057848 percentage points of mean nRMSE; more than 1.0 pp: **yes**.

Per-year nRMSE in percent (all methods have common daily support):

| year | R3 | R4_all | R5_1 | R5_3 | R5_all |
| --- | --- | --- | --- | --- | --- |
| 2018 | 7.92366 | 6.02487 | 5.43526 | 4.91137 | 4.91137 |
| 2019 | 8.25211 | 4.90838 | 4.88753 | 4.25505 | 4.21316 |
| 2020 | 9.46305 | 5.22235 | 5.23362 | 5.13758 | 5.07509 |
| 2021 | 9.36033 | 5.97137 | 7.62757 | 6.456 | 5.85507 |
| 2022 | 13.2133 | 11.3687 | 10.5191 | 11.2151 | 11.429 |
| 2023 | 9.76145 | 6.15581 | 12.5448 | 7.92572 | 6.24564 |

2022 separately, nRMSE in percent:

| year | R3 | R4_all | R5_1 | R5_3 | R5_all |
| --- | --- | --- | --- | --- | --- |
| 2022 | 13.2133 | 11.3687 | 10.5191 | 11.2151 | 11.429 |

## Volumes table check

All 18 G1A/G2 volume values agree exactly with section 8.1. All fields were
found; no cells were copied from the reference or left empty. MCF/mismatch
values and the 2021-2023 weather-corrected totals also agree with section 8.1.
Physical page 1 supplies every row: Jaarverslag 2017 for 2015-2017,
2018 for 2018, 2019 for 2019, 2021 for 2020-2021, 2022 for 2022, and
2023 for 2023. Archive/member names are retained in the CSV. Repeated
historical rows in later reports agree. Derived TWh, DIS and shares were
checked separately in item 1.3; rounded reference values were not substituted.
Item 1.3 confirms all derived annual profile TWh, measured DIS TWh and shares
round to the section 8.1 table. Pooled 2015-2021 profile/rest means are
324.535/173.170 GWh/day; slopes are 48.709/11.773 GWh/day/degree.
The approximate scope-slope references (52/10) differ; no parameter was changed.

Exact differences from the *rounded* annual reference table are below
(new minus reference). These are rounding-level differences, not extraction
disagreements. The source pages are the physical page-1 citations above;
DIS totals come from the current ENaGaD run, not the publisher PDFs.

| Year | Profile difference (TWh) | DIS difference (TWh) | Share difference (pp) |
|---|---:|---:|---:|
| 2015 | -0.0258306 | 0.00705802 | 0.00413159 |
| 2016 | -0.0103917 | 0.0399779 | 0.0192821 |
| 2017 | -0.0233278 | -0.0467857 | -0.0029188 |
| 2018 | 0.0134444 | 0.0206014 | -0.0128518 |
| 2019 | 0.0167639 | 0.0294540 | 0.00132856 |
| 2020 | 0.00933611 | -0.0417874 | 0.0353998 |
| 2021 | -0.0438444 | 0.0232759 | 0.0284683 |
| 2022 | 0.00128056 | 0.0178773 | 0.00360365 |
| 2023 | 0.000769444 | -0.0249547 | -0.0469465 |

For the approximate 2015-2021 scope descriptions, profile/rest mean differences
are +0.5351/+0.1700 GWh/day and slope differences are -3.2913/+1.7727
GWh/day/degree. Weekend references have no computed counterpart for the reason
under "Unspecified, skipped".

## Main window decision

All GXX profiles for 2016-2023 were read directly, including every expected
hour and complete gas day. Main window: **2016-2023**. Also report 2020-2023.
Legacy files use unpadded day/month fields; 2018-2019 use decimal commas.
These documented layouts are parsed directly; no values were approximated.

## Unspecified, skipped

- 1.3 weekend effect: the spec does not define whether to use an unadjusted
  weekend/weekday mean contrast or a weather-adjusted coefficient, nor its
  percentage denominator. All-year and Jun-Aug weekend effects are skipped;
  the specified daily levels and univariate temperature slopes are computed.
- 1.6 closest-year training: a tie at the one- or three-year selection boundary
  has no specified tie-break. Run uniquely defined subsets and record all tied
  held-out years as skipped; do not choose earlier/later years arbitrarily.
  One-year folds skipped: 2016-2024 (only 2015 and 2025 are unique).
  Three-year folds skipped: 2017-2023 (2015, 2016, 2024 and 2025 are unique).
  Consequently no full eleven-year closest-year mean is claimed.
- 8.2 does not state the share-sensitivity reference window. Gate A displays
  comparisons for every computed window rather than selecting one. R3 has no
  2015-2023 counterpart because GXX is absent in 2015.

## Existing tests changed

0.2: imports in all seven existing test files changed from `src` to
`demand_forecasting`; no assertions or test behavior changed.
0.3: existing tests also receive the explicitly requested Ruff formatting and
safe lint fixes; no assertions are relaxed or deleted.
Specifically, Ruff removed an unused `pytest` import from `test_methods.py`.
An AST comparison of all seven original test bodies against main confirms that
the assertions and executable test logic did not change.

## Surprising results and leakage checks

The reconstruction test permutes the held-out year's daily values, keeping its
annual total fixed, recomputes its residual, and reruns the outer folds.
R1-R5 held-out predictions are unchanged within absolute 1e-9. Feature matrices
exclude demand and residuals; scaling and RidgeCV see only training years.
The low learned errors are conditional annual-total reconstructions, not
forecasts of annual levels. No parameters were changed after inspecting results.
HYB tests also verify disjoint inner training/prediction years and a full-training
backbone for the outer held-out year. LIN1, TREE and HYB predictions are invariant
to held-out daily-demand permutation. The measured mean HYB gain over LIN2 is
1.3499%, with 95% year-bootstrap interval -1.8532% to +4.9463%, positive in 7/11
years; this result was retained without tuning.
