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
| 0.7 | done | this item commit | Docs indexed; 45 tests passed, heat baseline PASS, Ruff clean. |

## Engineering criteria

Pending completion. Baseline test count: 45.

## Gate A

Pending computations; reference numbers are not tuning targets.

## Gate B

Pending forward-only computations.

## Volumes table check

Pending extraction from local reports.

## Main window decision

Pending GXX parsing.

## Unspecified, skipped

None recorded yet.

## Existing tests changed

0.2: imports in all seven existing test files changed from `src` to
`demand_forecasting`; no assertions or test behavior changed.
0.3: existing tests also receive the explicitly requested Ruff formatting and
safe lint fixes; no assertions are relaxed or deleted.

## Surprising results and leakage checks

Pending computations.
