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
| 4.3 | done | this item commit | Result 12; hourly CSV and exactly three statements; 60 tests passed including DST conservation; Ruff clean. |

## Engineering criteria

Pending completion. Baseline test count: 45.

## Gate A

Pending computations; reference numbers are not tuning targets.

## Gate B

Pending forward-only computations.

## Volumes table check

All 18 G1A/G2 volume values agree exactly with section 8.1. All fields were
found; no cells were copied from the reference or left empty. MCF/mismatch
values and the 2021-2023 weather-corrected totals also agree with section 8.1.
Physical page 1 supplies every row: Jaarverslag 2017 for 2015-2017,
2018 for 2018, 2019 for 2019, 2021 for 2020-2021, 2022 for 2022, and
2023 for 2023. Archive/member names are retained in the CSV. Repeated
historical rows in later reports agree. Derived TWh, DIS and shares will
be checked separately in item 1.3; rounded reference values are not substituted.
Item 1.3 confirms all derived annual profile TWh, measured DIS TWh and shares
round to the section 8.1 table. Pooled 2015-2021 profile/rest means are
324.535/173.170 GWh/day; slopes are 48.709/11.773 GWh/day/degree.
The approximate scope-slope references (52/10) differ; no parameter was changed.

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

## Existing tests changed

0.2: imports in all seven existing test files changed from `src` to
`demand_forecasting`; no assertions or test behavior changed.
0.3: existing tests also receive the explicitly requested Ruff formatting and
safe lint fixes; no assertions are relaxed or deleted.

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
