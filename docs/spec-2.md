# Work package 2 — model ablation, training-set variants, weekend effect

Continues on branch `phase1-overnight`. Rules of conduct: `AGENTS.md`. Definitions of
targets, features, estimator, metrics, R3/R4/R5, and the forward-only test: `docs/spec.md`.
Nothing in `docs/spec.md` is changed by this file. Everything below is frozen.

**This package only adds reports. It must not change any existing default, method, result
table or Result section.** LIN2 stays the main model. Which model is used later is the
author's decision, not yours.

Commit prefix per item: `5.1`, `5.2`, `5.3`. Results continue the numbering in
`docs/results.md`. Final deliverable: `docs/overnight_report_2.md` (section 5).

---

## 5.1 Ablation of the linear model

Purpose: show which groups of terms carry the difference between LIN1 and LIN2, and how
model size interacts with the amount of training data.

Feature groups added by LIN2 on top of LIN1 (exact terms as defined in `docs/spec.md`):

| Group | Terms |
|---|---|
| G1 curvature | `h(temp_c)²`, `h(T7)²`, `h(temp_c)·h(T7)` |
| G2 weekday | weekday dummies 1..6 |
| G3 season | `sin`, `cos` of day of year, k = 1, 2, 3 |
| G4 wind and sun interactions | `wind_ms²·h(temp_c)`, `ghi_wm2·h(temp_c)` |
| G5 monthly slopes | month dummy × `h(temp_c)`, months 2..12 |

One smaller model below LIN1:

**LIN0** = `h(temp_c)`, `h(T1)`, `h(T7)`, `wind_ms·h(temp_c)`, `ghi_wm2`, `weekend`,
`holiday`. Nothing else.

Variants to run, all with the same estimator as LIN1/LIN2 (`StandardScaler`, then
`RidgeCV(alphas=np.logspace(-3, 2, 12))`, clip at 1e-3, rescale):

- **Ladder (cumulative, this order, do not reorder):**
  `LIN0`, `M0 = LIN1`, `M1 = M0 + G1`, `M2 = M1 + G2`, `M3 = M2 + G3`, `M4 = M3 + G4`,
  `M5 = M4 + G5`. `M5` must be identical to LIN2 (assert predictions equal within 1e-9).
- **Drop-one:** LIN2 without G1, without G2, without G3, without G4, without G5.

For every variant report the number of features and:

- **(a) Leave-one-year-out, 2015–2025**, target `DIS`: all metrics of `docs/spec.md`
  section 1.
- **(b) Forward-only, y = 2018..2023**, three training sets (all earlier years; 3 years
  before; 1 year before): `nrmse_all` and `peak_week` per year and the mean over the six
  years. Include R3 in the same table for reference (from the existing results).

**Selection rule — compute and report only.** Among the ladder models, name the one with
the fewest features that satisfies both, on (a):
`nrmse_all` ≤ LIN2's + 0.3 percentage points, and `nrmse_cold10` ≤ LIN2's + 0.3 percentage
points. Report its name as `ladder_candidate`. The forward-only results (b) are shown next
to it but are **not** used in this rule. Do not apply the rule to the drop-one variants. Do
not try other groupings, orders, thresholds or models, whatever the tables show.

## 5.2 Training-set variants for R4 and R5

In the existing results, when a window is reported, the learner is trained only on the
other years inside that window. Keep those results as they are (label: `within_window`).

Add a second variant (label: `all_other_years`): for each held-out year in the window, train
on every other year for which the needed data exist — for R5 all other years in 2015–2025;
for R4 all other years in 2015–2023 (the `rest` series needs the official volume).
Rescaling and scoring are unchanged.

Report R3, and R4 and R5 in both variants, side by side, for the windows 2016–2023 and
2020–2023, with all metrics of `docs/spec.md` section 1. Do not state which variant is
preferable.

## 5.3 Weekend effect of the two scope series

Definition: `mean(value on Saturdays and Sundays) / mean(value on Mondays to Fridays) − 1`,
not weather-adjusted. Compute for `profile_part` and for `rest`, pooled over 2015–2021:
once for all days, once for June–August only. Add to the scope Result as a new table; do
not edit the existing one.

Reference for comparison only (unreviewed): profile users −4%; rest −17%, June–August −27%.

## 5.4 Closed without action

The "closest one year / closest three years" comparison of `docs/spec.md` item 1.6 is
superseded by the forward-only training-length comparison. Do not implement a tie-break.
Record it in the report as superseded.

---

## 4. Criteria

Engineering criteria as in `docs/spec.md` section 5 (tests pass, baseline `summary.csv`
identical, ruff clean, Result sections and CSV tables written, new computations tested,
repeat run identical). In addition: **every Result table that existed before this package
is byte-identical after it.**

There is no result gate in this package. There are no target numbers. Report what comes out.

## 5. `docs/overnight_report_2.md`

1. Status per item with commit hash.
2. Engineering criteria, pass or fail each.
3. 5.1: ladder table (a), ladder table (b), drop-one table (a), drop-one table (b);
   `ladder_candidate`; and one line per group stating its contribution on (a) as measured by
   the ladder step and by drop-one, numbers only, no interpretation.
4. 5.2: the side-by-side table.
5. 5.3: the weekend table with the reference values next to it.
6. "Unspecified, skipped".
7. Any existing file whose content changed, and why.
