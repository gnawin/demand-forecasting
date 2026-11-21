# Results log

## Result 1 — baseline (2 Nov 2026)

**Setup**
- Measured demand: JRC ENaGaD, Netherlands, column `DIS` (residential + commercial gas), GWh per gas day (06:00–06:00 local time).
- Weather: KNMI hourly, De Bilt (260), averaged per gas day.
- Years: 2015–2025, leave-one-year-out. Every method is rescaled to the held-out year's **measured** annual total and scored on the same days (only 31 Dec 2025 is dropped).
- So the held-out year's daily values are never used for fitting, but its annual total is. That total is part of the measured outcome, so these are **conditional** results, not leakage-free forecasts. They answer: *given the correct annual total, how well does each method distribute it over the days?* All methods get the same total, so the comparison between them is fair.
- Methods:
  - A1: reference year (most recent other year, matched by weekday, no weather).
  - B: ridge regression on weather and calendar features.
  - C: gradient boosting on weather and calendar features.
  - A\*: the WPG profile "Eem en Zonnestein", space heating + tap water, used as given.
- Reproduce: `python -m demand_forecasting.run_loyo --config config.yaml --carrier heat` (about 30 s).

**Results** (errors in %, over the 11 held-out years)

| Method | Peak week: mean absolute | Peak week: worst | Top 1%: mean absolute | nRMSE: mean | Cold spells: mean absolute |
|---|---:|---:|---:|---:|---:|
| A1 reference year | 18.9 | −47.8 | 26.7 | 36.1 | 30.7 |
| B regression | **2.5** | −4.3 | **3.9** | 9.2 | **1.9** |
| C boosting | 3.6 | −11.4 | 5.1 | **8.6** | 8.7 |
| A\* WPG | 34.3 | +52.8 | 30.0 | 40.3 | 15.2 |

nRMSE = RMSE / measured mean daily demand of the held-out year, where RMSE = sqrt(mean over days of (rebuilt − measured)²), computed per year after rescaling; the table shows the mean over the 11 years. Example: 9.2% means the typical daily miss is about 9% of an average day, with large misses weighted more heavily.

Figures: `results/heat/figures/` (`fig5_external_<year>.png` shows measured vs. WPG per year).

**Findings**
1. **Weather is essential.** A1 has no weather information and misses peaks by about 19% on average, and by 48% in its worst year.
2. **B (regression) is the most reliable at peaks.** C (boosting) has a slightly lower daily error but is less stable in peak weeks.
3. **A\* overshoots winter peaks by about 34% in every year. This comparison is not like-for-like:**
   - WPG is residential space heating + tap water and is almost flat in summer. Only 7.9% of its 2019 energy falls in May–September, against 18.7% for `DIS`.
   - Measured `DIS` also contains commercial use, cooking and a base that doesn't depend on weather.
   - After scaling to the same annual total, the missing summer base is pushed into winter.
   - The timing of WPG is good: its daily correlation with `DIS` is about 0.9–0.97.
4. **Annual `DIS` drops from about 180 to about 135 TWh from 2022** (gas crisis). Scaling removes the level change; the shape may also have changed.

**Caveats**
- These results apply to daily national residential + commercial gas demand, not to residential space heating alone and not to hourly demand.
- A\* uses a single neighbourhood as a stand-in for the national residential stock.
- B and C use different feature sets (see `docs/details.md`), so the gap between B and C is not only a difference between model types.

## Result 2 — NEDU reference vs learning (3 Nov 2026)

**Question.** How well does the NEDU standard gas profile describe the daily pattern of Dutch regional-grid gas demand, especially peak weeks and cold spells, and how much better do methods that learn from measured data do?

**Data**
- Measured: ENaGaD NL `DIS` (residential + commercial on the regional grids), GWh per gas day (06:00–06:00 local), 2015–2025.
- Weather: KNMI hourly data for the 6 NEDU stations (De Bilt 260, Twente 290, Beek 380, De Kooy 235, Eelde 280, Vlissingen 310): temperature `T`, wind `FH`/`FF`, radiation `Q`. Twente misses 2 × 60 hours (Dec 2021, Mar 2022); those hours use the other 5 stations.
- NEDU: published hourly profile parameters (TST, RER, TOP) per year, 2015–2025.

**Profile temperature (TAC)**, computed by us with protocol 2.2:
`TAC = 0.6(t1+w1) + 0.3(t2+w2) + 0.1(t3+w3) + q1`
- t1 = hourly temperature; t2, t3 = daily mean (00–24 CET) of the previous day and the day before;
- w = −√wind/0.35 (hourly wind `FF`, daily wind the mean of `FH`); q1 = radiation [J/cm²]/40;
- computed per station, then weighted: De Bilt 0.28, Twente 0.16, Beek 0.15, De Kooy 0.15, Eelde 0.14, Vlissingen 0.12;
- the 2015 profile used the old rule (De Bilt daily `T − W/1.5`), so 2015 uses that rule.

**TAC check against NEDU.** NEDU's annual reports give the yearly sum of profile fractions at actual temperatures. Ours (2016–2023):

| | Mean absolute difference |
|---|---:|
| De Bilt only | 0.051 |
| 6 stations | 0.002 |

With 6 stations, 15 of 16 values (G1A and G2, 8 years) match within 0.003. The exception is G1A 2022 (ours 0.872, NEDU 0.853) while G2 2022 matches, so the weather is right; the G1A parameters in our 2022 file (version 1.01) probably differ from the version the report used.

**Evaluation: leave one year out.** Each year 2015–2025 is rebuilt using only the other 10 years of measured demand, plus that year's weather and calendar, and compared day by day with the measurement. Every rebuilt year is scaled to the measured annual total, so we compare how demand is spread over the year, not its level.

**Methods**

| Method | How | Learns from measured demand? |
|---|---|---|
| **NEDU** (reference) | Hourly `PF = max((TST − TAC)·RER + TOP, TOP)` with the year's published parameters; `0.75·G1A + 0.25·G2A` (volume shares, NEDU annual reports 2016–2023; G2C = G2A); summed per gas day | No |
| A1 (floor) | Copies the most recent other year's measured daily demand, weekday-matched | Copies only |
| B (regression) | Linear: heating degrees (also 24 h and 72 h means), wind, wind × heating, radiation, holiday, weekday/weekend, month | Yes, 10 years |
| C (boosting) | Gradient-boosted trees: same weather and calendar inputs plus TAC, day of year, temperature; 10% of training days held back for early stopping | Yes, 10 years |

**Indicators** (relative error (rebuilt − measured)/measured, %): peak week (7 days with the highest measured mean), top 1% (4 highest measured days), cold spells (24 Feb–4 Mar 2018 and 7–14 Feb 2021), nRMSE (daily RMSE / measured mean). Reported as mean over 11 years, worst year, and coldest year (2016 by heating-season temperature).

**Results — `DIS`** (%)

| Method | Peak week signed mean | Peak week mean absolute | Peak week worst | Top 1% signed mean | Top 1% mean absolute | Top 1% worst | Cold spells mean | nRMSE mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A1 | −18.1 | 18.9 | −47.8 | −26.7 | 26.7 | −49.5 | −30.7 | 36.1 |
| **NEDU** | **+12.1** | **12.1** | **+17.5** | **+12.7** | **12.7** | **+19.7** | **+16.2** | **19.1** |
| B | −3.1 | 3.1 | −5.3 | −4.3 | 4.3 | −7.1 | −1.9 | 8.8 |
| C | −1.4 | 3.9 | −11.8 | −2.5 | 5.3 | −16.4 | −8.2 | 7.7 |

Signed means can cancel across years; mean absolute columns show typical error size without cancellation. For example, C's peak-week signed mean is −1.4%, but its mean absolute error is 3.9%, because some years are overestimates and others underestimates. Worst is the signed error with the largest absolute magnitude.

For reference, De Bilt-only TAC gave NEDU +17.0% peak week and 19.9% nRMSE.

**Reading**
- The NEDU small-user profile, applied to all regional-grid gas, overestimates the peak week by about 12% on average (up to 18%) and cold spells by about 16%.
- Learning from measured demand reduces the peak-week error to about 1–3% on average. B is the most stable (worst year −5%); C has the lowest average error but a worse worst year.
- Copying another year (A1) is far worse than both: weather differs too much from year to year.

**Caveats**
1. **Scope mismatch.** NEDU covers households (G1A) and small business (G2). `DIS` also includes GXX and hourly-metered large users with flatter demand, so part of NEDU's overestimate is scope, not profile quality. No published GXX volume was found (searched NEDU documents, MFFBAS, web), so GXX is not added.
2. **B and C learn the full `DIS` shape**, so part of their advantage is scope too.
3. **Reconstruction, not forecast:** actual weather and the measured annual total are used for every method.
4. For context: NEDU itself reports a mismatch (MCF) of about 12% for these profiles before 2022 and 17–19% in 2022–2023.

**`TOT` view (all Dutch gas, learning methods only).** NEDU has no profile for industry and power plants (about half of `TOT`), so it is left out here; with it, the error was dominated by that gap (+52% peak week).

| Method | Peak week mean | Peak week worst | Top 1% mean | Cold spells | nRMSE mean |
|---|---:|---:|---:|---:|---:|
| A1 | −16.1 | −33.0 | −19.8 | −23.4 | 26.8 |
| B | −4.2 | −15.2 | −5.5 | −3.4 | 9.6 |
| C | −2.6 | −12.6 | −3.6 | −7.3 | 9.3 |

## Backup — WPG + fitting (explored 2 Nov 2026; not a result)

**Status.** Explored as a possible next step after Result 1. **Not used as a result**: fitting WPG to measured `DIS` turns the test of WPG into a test of a calibrated model, and it is unclear what that legitimately shows (see "Why not a result"). Kept in the code as a backup and as input for discussion.

**What was tried** (all fitted on the other 10 years only, rescaled to the held-out total like every method):

| Method | Model |
|---|---|
| A\*b | `DIS ≈ a·WPG + b + c·weekend + e·holiday` (WPG + constant base) |
| A\*b22 | as A\*b, but *a* and *b* may change from 2022 (gas crisis) |
| B+W | regression B with WPG as one extra input |

Enable them by adding `A*b`, `A*b22`, `B+W` to `methods:` in `config.yaml` (`crisis_year: 2022` is used by A\*b22). Code: `src/demand_forecasting/methods/m_w_base.py`, `src/demand_forecasting/methods/m_b_regression.py`; definitions in `docs/details.md`.

**Learnings so far** (indicative only; peak-week mean absolute error over 2015–2025: A\* 34%, A\*b 6%, B 2.5%, B+W 1.5%)
1. **About 40% of `DIS` behaves like a base that residential heating doesn't explain** (fitted *b* ≈ 180 GWh/d), with a weekend dip of about −45 GWh/d (commercial use). This is the main reason A\* overshoots.
2. **A constant base is not enough.** Even calibrated, the WPG model is clearly worse than the weather regression B and misses the 2018 and 2021 freezes by 11–17%. The constant sits too high in summer and too low in a freeze: the non-residential part is itself weather-dependent.
3. **The 2022 break is a level change, not a shape change.** Base and heating fall by roughly the same proportion (base share 40% → 41%).
4. **WPG may carry information beyond daily weather** (B+W slightly beats B everywhere). Only valid if WPG for year Y is built from year Y's weather and no measured gas; **to confirm with the WPG owner.**
5. Implementation note: WPG values are about 10⁷ times larger than the 0/1 inputs, so WPG must be standardized before fitting, otherwise the weekend/holiday/crisis terms collapse to zero (fixed and covered by a test).

**Why not a result**
- Fitting *a*, *b*, … on measured `DIS` means the score belongs to "WPG + measured history", not to WPG. "WPG error drops from 34% to 6%" would be a wrong reading.
- All scores (Result 1 included) are conditional on the held-out year's measured annual total. Fine for comparing how methods distribute a known total, but it should be kept in mind. Open question, to think about; no change made.

**Possible ways forward without fitting on `DIS`** (ideas, not done)
- Fix the non-residential share from a published source (e.g. CBS household vs. other small-user gas) *before* looking at results, instead of learning it.
- Compare WPG only against a measured residential-only series, if one becomes available.

## Result 3 — Published annual volumes (1.2) (2026-11-21)

Setup: direct text extraction from the local Jaarverslag PDFs; physical PDF page numbers. Window: 2015-2023. Validation: source transcription, not model validation. Weather-corrected volume is the sum of the two published corrected-allocation columns. Energy conversion for subsequent work: TWh = million m3 * 35.17 / 3600. Repeated annual-report rows agree; the first available report is cited. All G1A/G2 values match spec 8.1; no missing fields.

### annual_volumes

[CSV](tables/result-3/annual_volumes.csv)

| year | g1a_mln_m3 | g2_mln_m3 | mcf_year_mean | mismatch_pct | weather_corrected_volume_mln_m3 | source_file | source_page |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2015 | 8856 | 3097 | 0.983 | 17.2 | 12783 | Profielen-Aardgas-2019-versie-1.00-ALV-NEDU-20180704-011.1.2.zip::Jaarverslag Aardgas 2017.pdf | 1 |
| 2016 | 9686 | 3241 | 0.995 | 11.8 | 13186 | Profielen-Aardgas-2019-versie-1.00-ALV-NEDU-20180704-011.1.2.zip::Jaarverslag Aardgas 2017.pdf | 1 |
| 2017 | 9322 | 3184 | 1.005 | 11.7 | 13231 | Profielen-Aardgas-2019-versie-1.00-ALV-NEDU-20180704-011.1.2.zip::Jaarverslag Aardgas 2017.pdf | 1 |
| 2018 | 9368 | 3152 | 0.995 | 11.7 | 13128 | Profielen-Aardgas-2020-versie-1.00-Platform-Verbruiksprofielen-NEDU-20190703-002.1.2.zip::Jaarverslag profielen aardgas 2018.pdf | 1 |
| 2019 | 8832 | 3023 | 1.006 | 12.1 | 13132 | Profielen-aardgas-2021-versie-1.00-Platform-Verbruiksprofielen-NEDU-20200701-002.1.2.zip::Jaarverslag profielen aardgas 2019.pdf | 1 |
| 2020 | 8185 | 2748 | 0.981 | 13.2 | 12627 | Profielen-aardgas-2023-v1.00-vastgesteld.zip::Jaarverslag profielen aardgas 2021.pdf | 1 |
| 2021 | 9288 | 2960 | 0.98 | 12.1 | 12441 | Profielen-aardgas-2023-v1.00-vastgesteld.zip::Jaarverslag profielen aardgas 2021.pdf | 1 |
| 2022 | 6982 | 2251 | 0.872 | 19.4 | 10747 | Profielen-aardgas-2024-v1.00-vastgesteld.zip::Jaarverslag profielen aardgas 2022.pdf | 1 |
| 2023 | 6252 | 2029 | 0.891 | 16.9 | 9165 | Profielen-aardgas-2025-v1.00.zip::Jaarverslag profielen aardgas 2023.pdf | 1 |

## Result 4 — Official-volume scope split (1.3) (2026-11-21)

Setup: G1A and G2A shapes separately normalized over each complete calendar year's gas days, multiplied by the published category volumes (35.17 MJ/m3). Rest = measured DIS minus profile part. Window: annual shares 2015-2023; descriptive means and OLS slopes on h(temp_c), with intercept, 2015-2021, per year and pooled. Validation: descriptive split, no held-out skill claim. Weekend effects are skipped because the specification does not define their estimator or denominator (raw weekend/weekday contrast versus temperature-adjusted coefficient).

### annual_scope

[CSV](tables/result-4/annual_scope.csv)

| year | profile_twh | dis_twh | share |
| --- | --- | --- | --- |
| 2015 | 116.774 | 183.307 | 0.637041 |
| 2016 | 126.29 | 190.14 | 0.664193 |
| 2017 | 122.177 | 186.253 | 0.655971 |
| 2018 | 122.313 | 184.521 | 0.662871 |
| 2019 | 115.817 | 177.629 | 0.652013 |
| 2020 | 106.809 | 167.058 | 0.639354 |
| 2021 | 119.656 | 183.723 | 0.651285 |
| 2022 | 90.2013 | 141.818 | 0.636036 |
| 2023 | 80.9008 | 136.075 | 0.594531 |

### scope_statistics

[CSV](tables/result-4/scope_statistics.csv)

| period | series | mean_gwh_day | slope_gwh_day_degree |
| --- | --- | --- | --- |
| 2015 | value | 502.211 | 62.5892 |
| 2015 | profile_part | 319.929 | 49.6435 |
| 2015 | rest | 182.282 | 12.9456 |
| 2016 | value | 519.508 | 59.7495 |
| 2016 | profile_part | 345.054 | 48.2931 |
| 2016 | rest | 174.455 | 11.4564 |
| 2017 | value | 510.283 | 62.0712 |
| 2017 | profile_part | 334.731 | 49.3858 |
| 2017 | rest | 175.552 | 12.6854 |
| 2018 | value | 505.536 | 62.7418 |
| 2018 | profile_part | 335.105 | 50.3553 |
| 2018 | rest | 170.431 | 12.3865 |
| 2019 | value | 486.656 | 60.2326 |
| 2019 | profile_part | 317.306 | 48.4128 |
| 2019 | rest | 169.35 | 11.8199 |
| 2020 | value | 456.443 | 58.6583 |
| 2020 | profile_part | 291.829 | 47.63 |
| 2020 | rest | 164.614 | 11.0283 |
| 2021 | value | 503.351 | 57.2468 |
| 2021 | profile_part | 327.825 | 47.0497 |
| 2021 | rest | 175.526 | 10.1971 |
| 2015-2021 | value | 497.705 | 60.4814 |
| 2015-2021 | profile_part | 324.535 | 48.7087 |
| 2015-2021 | rest | 173.17 | 11.7727 |

## Result 5 — GXX availability and main window (1.4) (2026-11-21)

Setup: direct comma/semicolon-delimited parameter parsing with decimal point/comma; day-month-year dates may have unpadded day/month. ISO dates are parsed with an explicit ISO format. Column 1 is hour ending in continuous CET: UTC hour beginning = column 1 minus two hours. All expected hourly rows are required, without interpolation. Window: 2016-2023. Validation: parser and calendar coverage, not model skill. All eight years are readable, so the main comparison window is 2016-2023; 2020-2023 is also reported.

### gxx_availability

[CSV](tables/result-5/gxx_availability.csv)

| year | read | hours | source_file | complete_gas_days |
| --- | --- | --- | --- | --- |
| 2016 | True | 8784 | IC190-GXX-profiel-aardgas-2016-versie-C1.01.txt | 366 |
| 2017 | True | 8760 | GXX-profiel-aardgas-2017-v1.0-ALV-NEDU-20161109-013.2b.zip::013.1.2b - GXX profiel aardgas 2017 v1.0 (ALV NEDU 20161109-013.2b).txt | 365 |
| 2018 | True | 8760 | GXX-profiel-aardgas-2018-v1.00-ALV-NEDU-20170705-011.1.4b.zip::011.1.4b - GXX profiel aardgas 2018 v1.00 (ALV NEDU 20170705-011.1.4b).txt | 365 |
| 2019 | True | 8760 | GXX-profiel-aardgas-2019-v1.0-ALV-NEDU-20180704.011.1.4b.zip::011.1.4b - IC230 bijlage B - GXX profiel aardgas 2019 v1.0 ALV NEDU 20180704.011.1.4b).txt | 365 |
| 2020 | True | 8784 | Profielen-Aardgas-2020-versie-1.00-Platform-Verbruiksprofielen-NEDU-20190703-002.1.2.zip::GXX profiel aardgas 2020 versie 1.00.csv | 366 |
| 2021 | True | 8760 | Profielen-aardgas-2021-versie-1.00-Platform-Verbruiksprofielen-NEDU-20200701-002.1.2.zip::GXX profiel aardgas 2021 versie 1.00.csv | 365 |
| 2022 | True | 8760 | Profielen-aardgas-2022-versie-1.01-ALV-NEDU-20210929-102.1.2.zip::GXX profiel aardgas 2022 versie 1.01.csv | 365 |
| 2023 | True | 8760 | Profielen-aardgas-2023-v1.00-vastgesteld.zip::GXX profiel aardgas 2023 versie 1.00.csv | 365 |

## Result 6 — Five DIS reconstructions (1.5) (2026-11-21)

Setup: fixed official-volume R1/R2/R3, LIN2 on rest (R4), LIN2 on DIS (R5). Validation: leave one calendar year out within each reported window; all other years in that window train the learner. All methods in a window use the same days and measured annual total. Weather lags are continuous across years; the first six days of 2015 lack full lags and are dropped. Official category volumes are distributed over the common-support gas days before constructing rest. Cold10 threshold uses all common-support temperatures in the reported window, not a separate threshold per year. All errors below are fractions, not percentages. No settings were adjusted to match exploratory references.

### summary

[CSV](tables/result-6/summary.csv)

| window | method | nrmse_all | nrmse_heat | nrmse_cold10 | peak_week | cold_spell_2018 | cold_spell_2021 | peak_week_mean_absolute | peak_week_min | peak_week_max | years |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2016-2023 | R1 | 0.179369 | 0.134092 | 0.129378 | 0.122561 | 0.169577 | 0.155119 | 0.122561 | 0.0685001 | 0.174925 | 8 |
| 2016-2023 | R2 | 0.149555 | 0.115008 | 0.12663 | -0.130844 | -0.0979314 | -0.118732 | 0.130844 | -0.183758 | -0.106519 | 8 |
| 2016-2023 | R3 | 0.0934878 | 0.0731468 | 0.0511336 | 0.0117402 | 0.046609 | 0.0327531 | 0.0259166 | -0.0331813 | 0.0470271 | 8 |
| 2016-2023 | R4 | 0.0588533 | 0.0495418 | 0.0422288 | -0.0068491 | -0.0285086 | -0.02182 | 0.017522 | -0.0294935 | 0.0278217 | 8 |
| 2016-2023 | R5 | 0.0605985 | 0.0504479 | 0.0394294 | -0.0144615 | -0.0182192 | -0.0426838 | 0.0161501 | -0.0360023 | 0.00675434 | 8 |
| 2020-2023 | R1 | 0.189878 | 0.142618 | 0.132459 | 0.128764 |  | 0.155119 | 0.128764 | 0.0807174 | 0.174925 | 4 |
| 2020-2023 | R2 | 0.158597 | 0.127677 | 0.135193 | -0.133953 |  | -0.118732 | 0.133953 | -0.183758 | -0.109415 | 4 |
| 2020-2023 | R3 | 0.104495 | 0.0843903 | 0.0566141 | 0.0128122 |  | 0.0327531 | 0.0294028 | -0.0331813 | 0.0457336 | 4 |
| 2020-2023 | R4 | 0.0784195 | 0.06883 | 0.0545435 | -0.00636685 |  | 0.003042 | 0.0132096 | -0.0341306 | 0.00690318 | 4 |
| 2020-2023 | R5 | 0.079682 | 0.0687481 | 0.0508162 | -0.00969875 |  | 0.0236567 | 0.0245586 | -0.0392285 | 0.0297197 | 4 |
| 2015-2023 | R1 | 0.181174 | 0.135288 | 0.129614 | 0.119738 | 0.169577 | 0.155119 | 0.119738 | 0.0685001 | 0.174925 | 9 |
| 2015-2023 | R2 | 0.150542 | 0.115888 | 0.12595 | -0.130864 | -0.0979314 | -0.118732 | 0.130864 | -0.183758 | -0.106519 | 9 |
| 2015-2023 | R4 | 0.0635411 | 0.0533509 | 0.0435377 | -0.00370015 | -0.0254014 | -0.0153091 | 0.0150526 | -0.0252191 | 0.0281722 | 9 |
| 2015-2023 | R5 | 0.0581134 | 0.0481669 | 0.0372041 | -0.0120482 | -0.0146748 | -0.0385366 | 0.0134208 | -0.0317169 | 0.00594589 | 9 |

### by_year

[CSV](tables/result-6/by_year.csv)

| window | method | year | days | cold_threshold_c | nrmse_all | nrmse_heat | nrmse_cold10 | peak_week | cold_spell_2018 | cold_spell_2021 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2016-2023 | R1 | 2016 | 366 | 3.43392 | 0.159985 | 0.113142 | 0.100093 | 0.0856834 |  |  |
| 2016-2023 | R2 | 2016 | 366 | 3.43392 | 0.132639 | 0.0970134 | 0.114186 | -0.131016 |  |  |
| 2016-2023 | R3 | 2016 | 366 | 3.43392 | 0.0847843 | 0.0620143 | 0.03979 | 0.000890376 |  |  |
| 2016-2023 | R4 | 2016 | 366 | 3.43392 | 0.0503125 | 0.0423793 | 0.0371626 | -0.00641399 |  |  |
| 2016-2023 | R5 | 2016 | 366 | 3.43392 | 0.0483587 | 0.0403652 | 0.0362201 | -0.020158 |  |  |
| 2016-2023 | R1 | 2017 | 365 | 3.43392 | 0.166358 | 0.124574 | 0.122755 | 0.0685001 |  |  |
| 2016-2023 | R2 | 2017 | 365 | 3.43392 | 0.145569 | 0.112811 | 0.127967 | -0.157462 |  |  |
| 2016-2023 | R3 | 2017 | 365 | 3.43392 | 0.0833794 | 0.0617795 | 0.0505527 | -0.0235244 |  |  |
| 2016-2023 | R4 | 2017 | 365 | 3.43392 | 0.0413296 | 0.0338197 | 0.0301684 | -0.00779014 |  |  |
| 2016-2023 | R5 | 2017 | 365 | 3.43392 | 0.0461411 | 0.0361884 | 0.0327521 | -0.0135454 |  |  |
| 2016-2023 | R1 | 2018 | 365 | 3.43392 | 0.172777 | 0.130647 | 0.142221 | 0.168393 | 0.169577 |  |
| 2016-2023 | R2 | 2018 | 365 | 3.43392 | 0.148817 | 0.105065 | 0.110397 | -0.106519 | -0.0979314 |  |
| 2016-2023 | R3 | 2018 | 365 | 3.43392 | 0.0792366 | 0.0605213 | 0.0570369 | 0.0470271 | 0.046609 |  |
| 2016-2023 | R4 | 2018 | 365 | 3.43392 | 0.051573 | 0.0402697 | 0.0424808 | -0.0294935 | -0.0285086 |  |
| 2016-2023 | R5 | 2018 | 365 | 3.43392 | 0.0474523 | 0.0372278 | 0.0351191 | -0.0129732 | -0.0182192 |  |
| 2016-2023 | R1 | 2019 | 365 | 3.43392 | 0.17632 | 0.133904 | 0.128309 | 0.142858 |  |  |
| 2016-2023 | R2 | 2019 | 365 | 3.43392 | 0.13503 | 0.0944683 | 0.115067 | -0.115946 |  |  |
| 2016-2023 | R3 | 2019 | 365 | 3.43392 | 0.0825211 | 0.0632984 | 0.0365839 | 0.0182799 |  |  |
| 2016-2023 | R4 | 2019 | 365 | 3.43392 | 0.0465268 | 0.0373745 | 0.0333747 | 0.0278217 |  |  |
| 2016-2023 | R5 | 2019 | 365 | 3.43392 | 0.0519983 | 0.041843 | 0.0238406 | -0.000566539 |  |  |
| 2016-2023 | R1 | 2020 | 366 | 3.43392 | 0.182755 | 0.135409 | 0.124123 | 0.105238 |  |  |
| 2016-2023 | R2 | 2020 | 366 | 3.43392 | 0.13353 | 0.0969175 | 0.128876 | -0.12085 |  |  |
| 2016-2023 | R3 | 2020 | 366 | 3.43392 | 0.0946305 | 0.0703123 | 0.0503762 | 0.0049256 |  |  |
| 2016-2023 | R4 | 2020 | 366 | 3.43392 | 0.0603681 | 0.0477614 | 0.039043 | -0.0194184 |  |  |
| 2016-2023 | R5 | 2020 | 366 | 3.43392 | 0.0575259 | 0.0453752 | 0.0406377 | -0.026068 |  |  |
| 2016-2023 | R1 | 2021 | 365 | 3.43392 | 0.186065 | 0.141462 | 0.137463 | 0.154176 |  | 0.155119 |
| 2016-2023 | R2 | 2021 | 365 | 3.43392 | 0.126761 | 0.100013 | 0.108367 | -0.121789 |  | -0.118732 |
| 2016-2023 | R3 | 2021 | 365 | 3.43392 | 0.0936033 | 0.0726484 | 0.0473168 | 0.0337709 |  | 0.0327531 |
| 2016-2023 | R4 | 2021 | 365 | 3.43392 | 0.0516906 | 0.0422234 | 0.0353894 | -0.0161768 |  | -0.02182 |
| 2016-2023 | R5 | 2021 | 365 | 3.43392 | 0.0561169 | 0.0460448 | 0.0413291 | -0.0360023 |  | -0.0426838 |
| 2016-2023 | R1 | 2022 | 365 | 3.43392 | 0.201402 | 0.158632 | 0.175998 | 0.174925 |  |  |
| 2016-2023 | R2 | 2022 | 365 | 3.43392 | 0.199536 | 0.167816 | 0.139429 | -0.109415 |  |  |
| 2016-2023 | R3 | 2022 | 365 | 3.43392 | 0.132133 | 0.117347 | 0.0886449 | 0.0457336 |  |  |
| 2016-2023 | R4 | 2022 | 365 | 3.43392 | 0.110073 | 0.10071 | 0.0745545 | 0.0148699 |  |  |
| 2016-2023 | R5 | 2022 | 365 | 3.43392 | 0.11435 | 0.103426 | 0.0715693 | 0.00675434 |  |  |
| 2016-2023 | R1 | 2023 | 365 | 3.43392 | 0.18929 | 0.134969 | 0.104065 | 0.0807174 |  |  |
| 2016-2023 | R2 | 2023 | 365 | 3.43392 | 0.174561 | 0.145962 | 0.168751 | -0.183758 |  |  |
| 2016-2023 | R3 | 2023 | 365 | 3.43392 | 0.0976145 | 0.0772533 | 0.0387673 | -0.0331813 |  |  |
| 2016-2023 | R4 | 2023 | 365 | 3.43392 | 0.058953 | 0.0517968 | 0.045657 | -0.0181914 |  |  |
| 2016-2023 | R5 | 2023 | 365 | 3.43392 | 0.0628449 | 0.0531136 | 0.0339667 | -0.0131333 |  |  |
| 2020-2023 | R1 | 2020 | 366 | 3.76163 | 0.182755 | 0.135409 | 0.123591 | 0.105238 |  |  |
| 2020-2023 | R2 | 2020 | 366 | 3.76163 | 0.13353 | 0.0969175 | 0.124264 | -0.12085 |  |  |
| 2020-2023 | R3 | 2020 | 366 | 3.76163 | 0.0946305 | 0.0703123 | 0.0555602 | 0.0049256 |  |  |
| 2020-2023 | R4 | 2020 | 366 | 3.76163 | 0.0788616 | 0.0660766 | 0.0447003 | -0.0341306 |  |  |
| 2020-2023 | R5 | 2020 | 366 | 3.76163 | 0.0767919 | 0.0642796 | 0.043593 | -0.0392285 |  |  |
| 2020-2023 | R1 | 2021 | 365 | 3.76163 | 0.186065 | 0.141462 | 0.135361 | 0.154176 |  | 0.155119 |
| 2020-2023 | R2 | 2021 | 365 | 3.76163 | 0.126761 | 0.100013 | 0.10756 | -0.121789 |  | -0.118732 |
| 2020-2023 | R3 | 2021 | 365 | 3.76163 | 0.0936033 | 0.0726484 | 0.0472288 | 0.0337709 |  | 0.0327531 |
| 2020-2023 | R4 | 2021 | 365 | 3.76163 | 0.0574478 | 0.0470585 | 0.0442411 | 0.00678232 |  | 0.003042 |
| 2020-2023 | R5 | 2021 | 365 | 3.76163 | 0.052331 | 0.0404071 | 0.0378199 | 0.0297197 |  | 0.0236567 |
| 2020-2023 | R1 | 2022 | 365 | 3.76163 | 0.201402 | 0.158632 | 0.167132 | 0.174925 |  |  |
| 2020-2023 | R2 | 2022 | 365 | 3.76163 | 0.199536 | 0.167816 | 0.141471 | -0.109415 |  |  |
| 2020-2023 | R3 | 2022 | 365 | 3.76163 | 0.132133 | 0.117347 | 0.0846638 | 0.0457336 |  |  |
| 2020-2023 | R4 | 2022 | 365 | 3.76163 | 0.105521 | 0.0965432 | 0.0714589 | 0.00690318 |  |  |
| 2020-2023 | R5 | 2022 | 365 | 3.76163 | 0.110348 | 0.0999102 | 0.0733964 | -0.0103329 |  |  |
| 2020-2023 | R1 | 2023 | 365 | 3.76163 | 0.18929 | 0.134969 | 0.103754 | 0.0807174 |  |  |
| 2020-2023 | R2 | 2023 | 365 | 3.76163 | 0.174561 | 0.145962 | 0.167478 | -0.183758 |  |  |
| 2020-2023 | R3 | 2023 | 365 | 3.76163 | 0.0976145 | 0.0772533 | 0.0390037 | -0.0331813 |  |  |
| 2020-2023 | R4 | 2023 | 365 | 3.76163 | 0.0718481 | 0.0656417 | 0.0577738 | -0.00502224 |  |  |
| 2020-2023 | R5 | 2023 | 365 | 3.76163 | 0.0792572 | 0.0703957 | 0.0484555 | -0.0189533 |  |  |
| 2015-2023 | R1 | 2015 | 359 | 3.47096 | 0.195617 | 0.144851 | 0.132402 | 0.0971529 |  |  |
| 2015-2023 | R2 | 2015 | 359 | 3.47096 | 0.158436 | 0.122922 | 0.122693 | -0.131026 |  |  |
| 2015-2023 | R4 | 2015 | 359 | 3.47096 | 0.0971181 | 0.07983 | 0.0563177 | 0.0110034 |  |  |
| 2015-2023 | R5 | 2015 | 359 | 3.47096 | 0.0461476 | 0.035914 | 0.0231194 | -0.000105937 |  |  |
| 2015-2023 | R1 | 2016 | 366 | 3.47096 | 0.159985 | 0.113142 | 0.101215 | 0.0856834 |  |  |
| 2015-2023 | R2 | 2016 | 366 | 3.47096 | 0.132639 | 0.0970134 | 0.113022 | -0.131016 |  |  |
| 2015-2023 | R4 | 2016 | 366 | 3.47096 | 0.0504054 | 0.0422243 | 0.0387357 | -0.00511961 |  |  |
| 2015-2023 | R5 | 2016 | 366 | 3.47096 | 0.0475961 | 0.0396562 | 0.0363298 | -0.0198015 |  |  |
| 2015-2023 | R1 | 2017 | 365 | 3.47096 | 0.166358 | 0.124574 | 0.122755 | 0.0685001 |  |  |
| 2015-2023 | R2 | 2017 | 365 | 3.47096 | 0.145569 | 0.112811 | 0.127967 | -0.157462 |  |  |
| 2015-2023 | R4 | 2017 | 365 | 3.47096 | 0.0413588 | 0.0345497 | 0.0307547 | -0.00576714 |  |  |
| 2015-2023 | R5 | 2017 | 365 | 3.47096 | 0.0448547 | 0.0357354 | 0.0326019 | -0.011894 |  |  |
| 2015-2023 | R1 | 2018 | 365 | 3.47096 | 0.172777 | 0.130647 | 0.141363 | 0.168393 | 0.169577 |  |
| 2015-2023 | R2 | 2018 | 365 | 3.47096 | 0.148817 | 0.105065 | 0.110953 | -0.106519 | -0.0979314 |  |
| 2015-2023 | R4 | 2018 | 365 | 3.47096 | 0.0513705 | 0.0402853 | 0.0418303 | -0.0252191 | -0.0254014 |  |
| 2015-2023 | R5 | 2018 | 365 | 3.47096 | 0.0462775 | 0.0364967 | 0.0354617 | -0.00917607 | -0.0146748 |  |
| 2015-2023 | R1 | 2019 | 365 | 3.47096 | 0.17632 | 0.133904 | 0.125738 | 0.142858 |  |  |
| 2015-2023 | R2 | 2019 | 365 | 3.47096 | 0.13503 | 0.0944683 | 0.116069 | -0.115946 |  |  |
| 2015-2023 | R4 | 2019 | 365 | 3.47096 | 0.0462194 | 0.0375816 | 0.0338906 | 0.0281722 |  |  |
| 2015-2023 | R5 | 2019 | 365 | 3.47096 | 0.0503626 | 0.040463 | 0.0238798 | 0.000230613 |  |  |
| 2015-2023 | R1 | 2020 | 366 | 3.47096 | 0.182755 | 0.135409 | 0.12598 | 0.105238 |  |  |
| 2015-2023 | R2 | 2020 | 366 | 3.47096 | 0.13353 | 0.0969175 | 0.126572 | -0.12085 |  |  |
| 2015-2023 | R4 | 2020 | 366 | 3.47096 | 0.0567291 | 0.0450096 | 0.0367255 | -0.0199597 |  |  |
| 2015-2023 | R5 | 2020 | 366 | 3.47096 | 0.0551493 | 0.0433272 | 0.0392233 | -0.0285659 |  |  |
| 2015-2023 | R1 | 2021 | 365 | 3.47096 | 0.186065 | 0.141462 | 0.137005 | 0.154176 |  | 0.155119 |
| 2015-2023 | R2 | 2021 | 365 | 3.47096 | 0.126761 | 0.100013 | 0.108094 | -0.121789 |  | -0.118732 |
| 2015-2023 | R4 | 2021 | 365 | 3.47096 | 0.0546948 | 0.0437475 | 0.033751 | -0.00957015 |  | -0.0153091 |
| 2015-2023 | R5 | 2021 | 365 | 3.47096 | 0.0558153 | 0.0453985 | 0.0394337 | -0.0317169 |  | -0.0385366 |
| 2015-2023 | R1 | 2022 | 365 | 3.47096 | 0.201402 | 0.158632 | 0.175998 | 0.174925 |  |  |
| 2015-2023 | R2 | 2022 | 365 | 3.47096 | 0.199536 | 0.167816 | 0.139429 | -0.109415 |  |  |
| 2015-2023 | R4 | 2022 | 365 | 3.47096 | 0.112415 | 0.102726 | 0.0743681 | 0.0119104 |  |  |
| 2015-2023 | R5 | 2022 | 365 | 3.47096 | 0.114361 | 0.10345 | 0.0709104 | 0.00594589 |  |  |
| 2015-2023 | R1 | 2023 | 365 | 3.47096 | 0.18929 | 0.134969 | 0.104065 | 0.0807174 |  |  |
| 2015-2023 | R2 | 2023 | 365 | 3.47096 | 0.174561 | 0.145962 | 0.168751 | -0.183758 |  |  |
| 2015-2023 | R4 | 2023 | 365 | 3.47096 | 0.0615581 | 0.0542049 | 0.0454655 | -0.0187516 |  |  |
| 2015-2023 | R5 | 2023 | 365 | 3.47096 | 0.0624564 | 0.0530613 | 0.0338769 | -0.01335 |  |  |

## Result 7 — Learned models on DIS (1.6) (2026-11-21)

Setup: LIN1/LIN2 use StandardScaler and RidgeCV on training years only, TREE has the frozen 300-iteration settings, HYB uses an inner leave-one-year-out LIN2 base. Window/validation: 2015-2025 outer leave-one-year-out, ten training years per fold. Weather lags are continuous; first six 2015 days dropped; missing daily observations excluded for all four models. Predictions are rescaled to the held-out measured total on this common support. Cold10 threshold is over the whole 2015-2025 evaluated period. Errors/gains are fractions. Bootstrap: 5000 year resamples, default_rng(0), percentile 95% interval. Closest-year variants run only when the selected set is unique: ties at the boundary are unspecified and skipped. Their subset means are not full-window counterparts of the references.

### summary

[CSV](tables/result-7/summary.csv)

| method | nrmse_all | nrmse_heat | nrmse_cold10 | peak_week | cold_spell_2018 | cold_spell_2021 | peak_week_mean_absolute | peak_week_min | peak_week_max | years |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LIN1 | 0.0757435 | 0.057021 | 0.0487238 | -0.0400596 | -0.0410578 | -0.0573972 | 0.0400596 | -0.0594235 | -0.0263085 | 11 |
| LIN2 | 0.0567622 | 0.0465378 | 0.0369835 | -0.00795904 | -0.010517 | -0.0253426 | 0.0141629 | -0.0399368 | 0.0133779 | 11 |
| TREE | 0.0639973 | 0.0557569 | 0.0503782 | -0.0278904 | -0.0762704 | -0.0894463 | 0.0330334 | -0.103904 | 0.0244147 | 11 |
| HYB | 0.056036 | 0.0481517 | 0.0405953 | -0.0120798 | -0.018154 | -0.0607339 | 0.0206622 | -0.0582353 | 0.0171915 | 11 |

### by_year

[CSV](tables/result-7/by_year.csv)

| method | year | days | cold_threshold_c | nrmse_all | nrmse_heat | nrmse_cold10 | peak_week | cold_spell_2018 | cold_spell_2021 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LIN1 | 2015 | 359 | 3.47102 | 0.0630838 | 0.0431916 | 0.0325874 | -0.0296922 |  |  |
| LIN2 | 2015 | 359 | 3.47102 | 0.045223 | 0.0349612 | 0.0231969 | 0.00979633 |  |  |
| TREE | 2015 | 359 | 3.47102 | 0.0473801 | 0.0392385 | 0.028143 | -0.00127529 |  |  |
| HYB | 2015 | 359 | 3.47102 | 0.0417696 | 0.0347757 | 0.0266944 | 0.0171915 |  |  |
| LIN1 | 2016 | 366 | 3.47102 | 0.0650211 | 0.0498187 | 0.0495066 | -0.0323037 |  |  |
| LIN2 | 2016 | 366 | 3.47102 | 0.0460979 | 0.0382724 | 0.0349951 | -0.00981581 |  |  |
| TREE | 2016 | 366 | 3.47102 | 0.0527738 | 0.0463698 | 0.0393126 | -0.010773 |  |  |
| HYB | 2016 | 366 | 3.47102 | 0.0490098 | 0.043042 | 0.0390741 | -0.00774138 |  |  |
| LIN1 | 2017 | 365 | 3.47102 | 0.0627351 | 0.0475129 | 0.0444775 | -0.0347318 |  |  |
| LIN2 | 2017 | 365 | 3.47102 | 0.0435754 | 0.0349078 | 0.0326365 | 0.00330255 |  |  |
| TREE | 2017 | 365 | 3.47102 | 0.0486012 | 0.0421162 | 0.0397653 | -0.00102033 |  |  |
| HYB | 2017 | 365 | 3.47102 | 0.0448021 | 0.0380331 | 0.038403 | 0.0116961 |  |  |
| LIN1 | 2018 | 365 | 3.47102 | 0.0661214 | 0.049343 | 0.052612 | -0.0471365 | -0.0410578 |  |
| LIN2 | 2018 | 365 | 3.47102 | 0.0465608 | 0.0366269 | 0.0356276 | -0.00445435 | -0.010517 |  |
| TREE | 2018 | 365 | 3.47102 | 0.0777865 | 0.0683497 | 0.0814707 | -0.103904 | -0.0762704 |  |
| HYB | 2018 | 365 | 3.47102 | 0.0462121 | 0.0388229 | 0.0369275 | -0.0187729 | -0.018154 |  |
| LIN1 | 2019 | 365 | 3.47102 | 0.0678458 | 0.0496633 | 0.0351479 | -0.0273111 |  |  |
| LIN2 | 2019 | 365 | 3.47102 | 0.0489463 | 0.0390326 | 0.0247458 | 0.0133779 |  |  |
| TREE | 2019 | 365 | 3.47102 | 0.0447965 | 0.0377657 | 0.0236808 | 0.00387179 |  |  |
| HYB | 2019 | 365 | 3.47102 | 0.0424459 | 0.0352233 | 0.0245838 | 0.0118655 |  |  |
| LIN1 | 2020 | 366 | 3.47102 | 0.0840156 | 0.0523646 | 0.0457402 | -0.0399106 |  |  |
| LIN2 | 2020 | 366 | 3.47102 | 0.05484 | 0.0434398 | 0.0425343 | -0.0270305 |  |  |
| TREE | 2020 | 366 | 3.47102 | 0.0617893 | 0.0536158 | 0.0491193 | -0.0442338 |  |  |
| HYB | 2020 | 366 | 3.47102 | 0.0509937 | 0.0434315 | 0.0369417 | -0.0312665 |  |  |
| LIN1 | 2021 | 365 | 3.47102 | 0.0644301 | 0.0537564 | 0.0482847 | -0.0594235 |  | -0.0573972 |
| LIN2 | 2021 | 365 | 3.47102 | 0.0545824 | 0.043141 | 0.0372612 | -0.0181396 |  | -0.0253426 |
| TREE | 2021 | 365 | 3.47102 | 0.0662928 | 0.0600848 | 0.0641555 | -0.0892167 |  | -0.0894463 |
| HYB | 2021 | 365 | 3.47102 | 0.0578812 | 0.0488128 | 0.0487063 | -0.0541301 |  | -0.0607339 |
| LIN1 | 2022 | 365 | 3.47102 | 0.119466 | 0.101228 | 0.0704195 | -0.0337097 |  |  |
| LIN2 | 2022 | 365 | 3.47102 | 0.112647 | 0.101692 | 0.0697632 | 0.00764434 |  |  |
| TREE | 2022 | 365 | 3.47102 | 0.11459 | 0.104485 | 0.0817953 | 0.0244147 |  |  |
| HYB | 2022 | 365 | 3.47102 | 0.111675 | 0.101567 | 0.0726632 | 0.00645025 |  |  |
| LIN1 | 2023 | 365 | 3.47102 | 0.0846402 | 0.0675169 | 0.0558629 | -0.0263085 |  |  |
| LIN2 | 2023 | 365 | 3.47102 | 0.0583607 | 0.0498568 | 0.032516 | -0.00381491 |  |  |
| TREE | 2023 | 365 | 3.47102 | 0.0686037 | 0.0598911 | 0.04533 | -0.00638621 |  |  |
| HYB | 2023 | 365 | 3.47102 | 0.0575702 | 0.0499504 | 0.0320824 | -0.0013379 |  |  |
| LIN1 | 2024 | 366 | 3.47102 | 0.0769446 | 0.0549774 | 0.0565986 | -0.0549973 |  |  |
| LIN2 | 2024 | 366 | 3.47102 | 0.0565115 | 0.044843 | 0.0390598 | -0.0399368 |  |  |
| TREE | 2024 | 366 | 3.47102 | 0.0604744 | 0.051079 | 0.0555223 | -0.0577706 |  |  |
| HYB | 2024 | 366 | 3.47102 | 0.0576559 | 0.0487318 | 0.0473272 | -0.0582353 |  |  |
| LIN1 | 2025 | 365 | 3.47102 | 0.0788746 | 0.0578583 | 0.0447247 | -0.0551307 |  |  |
| LIN2 | 2025 | 365 | 3.47102 | 0.0570386 | 0.0451426 | 0.0344822 | -0.0184786 |  |  |
| TREE | 2025 | 365 | 3.47102 | 0.0608812 | 0.0503301 | 0.045866 | -0.0205009 |  |  |
| HYB | 2025 | 365 | 3.47102 | 0.0563811 | 0.0472781 | 0.0431452 | -0.00859682 |  |  |

### hybrid_gain_by_year

[CSV](tables/result-7/hybrid_gain_by_year.csv)

| year | relative_gain |
| --- | --- |
| 2015 | 0.0763638 |
| 2016 | -0.0631695 |
| 2017 | -0.0281512 |
| 2018 | 0.00748942 |
| 2019 | 0.132808 |
| 2020 | 0.0701357 |
| 2021 | -0.0604372 |
| 2022 | 0.0086337 |
| 2023 | 0.0135444 |
| 2024 | -0.0202512 |
| 2025 | 0.0115274 |

### hybrid_gain_summary

[CSV](tables/result-7/hybrid_gain_summary.csv)

| mean_gain | positive_years | years | bootstrap_lower | bootstrap_upper | resamples |
| --- | --- | --- | --- | --- | --- |
| 0.0134994 | 7 | 11 | -0.0185315 | 0.0494629 | 5000 |

### closest_year_selection

[CSV](tables/result-7/closest_year_selection.csv)

| year | training_count | status | training_years |
| --- | --- | --- | --- |
| 2015 | 1 | done | 2016 |
| 2015 | 3 | done | 2016,2017,2018 |
| 2016 | 1 | skipped | Unspecified closest-year tie at the training-set boundary. |
| 2016 | 3 | done | 2015,2017,2018 |
| 2017 | 1 | skipped | Unspecified closest-year tie at the training-set boundary. |
| 2017 | 3 | skipped | Unspecified closest-year tie at the training-set boundary. |
| 2018 | 1 | skipped | Unspecified closest-year tie at the training-set boundary. |
| 2018 | 3 | skipped | Unspecified closest-year tie at the training-set boundary. |
| 2019 | 1 | skipped | Unspecified closest-year tie at the training-set boundary. |
| 2019 | 3 | skipped | Unspecified closest-year tie at the training-set boundary. |
| 2020 | 1 | skipped | Unspecified closest-year tie at the training-set boundary. |
| 2020 | 3 | skipped | Unspecified closest-year tie at the training-set boundary. |
| 2021 | 1 | skipped | Unspecified closest-year tie at the training-set boundary. |
| 2021 | 3 | skipped | Unspecified closest-year tie at the training-set boundary. |
| 2022 | 1 | skipped | Unspecified closest-year tie at the training-set boundary. |
| 2022 | 3 | skipped | Unspecified closest-year tie at the training-set boundary. |
| 2023 | 1 | skipped | Unspecified closest-year tie at the training-set boundary. |
| 2023 | 3 | skipped | Unspecified closest-year tie at the training-set boundary. |
| 2024 | 1 | skipped | Unspecified closest-year tie at the training-set boundary. |
| 2024 | 3 | done | 2022,2023,2025 |
| 2025 | 1 | done | 2024 |
| 2025 | 3 | done | 2022,2023,2024 |

### closest_year_by_year

[CSV](tables/result-7/closest_year_by_year.csv)

| method | year | days | cold_threshold_c | nrmse_all | nrmse_heat | nrmse_cold10 | peak_week | cold_spell_2018 | cold_spell_2021 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LIN2_closest_1 | 2015 | 359 | 3.47102 | 0.0484078 | 0.0385487 | 0.0222418 | -0.00500351 |  |  |
| LIN2_closest_3 | 2015 | 359 | 3.47102 | 0.0405362 | 0.0307572 | 0.0197482 | 0.00135333 |  |  |
| LIN2_closest_3 | 2016 | 366 | 3.47102 | 0.0424128 | 0.0335261 | 0.0317039 | -0.017234 |  |  |
| LIN2_closest_3 | 2024 | 366 | 3.47102 | 0.058114 | 0.0473705 | 0.0304574 | 0.0105258 |  |  |
| LIN2_closest_1 | 2025 | 365 | 3.47102 | 0.0515863 | 0.0402632 | 0.0243642 | -0.000132741 |  |  |
| LIN2_closest_3 | 2025 | 365 | 3.47102 | 0.0565945 | 0.0449687 | 0.0278364 | 0.0216061 |  |  |

### closest_year_summary

[CSV](tables/result-7/closest_year_summary.csv)

| method | nrmse_all | nrmse_heat | nrmse_cold10 | peak_week | cold_spell_2018 | cold_spell_2021 | peak_week_mean_absolute | peak_week_min | peak_week_max | years |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LIN2_closest_1 | 0.049997 | 0.0394059 | 0.023303 | -0.00256812 |  |  | 0.00256812 | -0.00500351 | -0.000132741 | 2 |
| LIN2_closest_3 | 0.0494144 | 0.0391556 | 0.0274365 | 0.00406279 |  |  | 0.0126798 | -0.017234 | 0.0216061 | 4 |

## Result 8 — Official-share sensitivity (1.7) (2026-11-21)

Setup: multiply both published category volumes by the same per-year factor so their sum is exactly the prescribed share of that year's common-support measured DIS total. Keep the official G1A/G2 composition and daily shapes, recompute rest, and refit R4 on training years only. Windows/validation: repeat item 1.5's 2016-2023 and 2020-2023 LOYO comparisons for R3/R4/R5; also 2015-2023 for R4/R5 (GXX unavailable in 2015). Shares: 0.56, 0.60, 0.65, 0.70, 0.75, 0.81. All metrics are fractions. R5 ignores the scope split and is unchanged across shares. No result-driven tuning.

### summary

[CSV](tables/result-8/summary.csv)

| window | share | method | nrmse_all | nrmse_heat | nrmse_cold10 | peak_week | cold_spell_2018 | cold_spell_2021 | peak_week_mean_absolute | peak_week_min | peak_week_max | years |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2016-2023 | 0.56 | R3 | 0.0853474 | 0.0683023 | 0.0492812 | -0.0148065 | 0.00925372 | 0.000401782 | 0.0224313 | -0.0489572 | 0.0184081 | 8 |
| 2016-2023 | 0.56 | R4 | 0.0578869 | 0.0485043 | 0.0404826 | -0.00655193 | -0.0349083 | -0.0228002 | 0.0174792 | -0.0353078 | 0.0237233 | 8 |
| 2016-2023 | 0.56 | R5 | 0.0605985 | 0.0504479 | 0.0394294 | -0.0144615 | -0.0182192 | -0.0426838 | 0.0161501 | -0.0360023 | 0.00675434 | 8 |
| 2020-2023 | 0.56 | R3 | 0.0974398 | 0.0808041 | 0.0550987 | -0.00996012 |  | 0.000401782 | 0.0201317 | -0.0429644 | 0.0184081 | 4 |
| 2020-2023 | 0.56 | R4 | 0.0759942 | 0.066156 | 0.0508643 | -0.00801354 |  | -0.0112086 | 0.0135691 | -0.0358299 | 0.00774724 | 4 |
| 2020-2023 | 0.56 | R5 | 0.079682 | 0.0687481 | 0.0508162 | -0.00969875 |  | 0.0236567 | 0.0245586 | -0.0392285 | 0.0297197 | 4 |
| 2015-2023 | 0.56 | R4 | 0.0611746 | 0.0511987 | 0.041006 | -0.0035079 | -0.0303557 | -0.0162327 | 0.0145295 | -0.0294779 | 0.0244515 | 9 |
| 2015-2023 | 0.56 | R5 | 0.0581134 | 0.0481669 | 0.0372041 | -0.0120482 | -0.0146748 | -0.0385366 | 0.0134208 | -0.0317169 | 0.00594589 | 9 |
| 2016-2023 | 0.6 | R3 | 0.0880727 | 0.0696188 | 0.0481597 | -0.00229794 | 0.0237788 | 0.0145778 | 0.0205882 | -0.038357 | 0.0327831 | 8 |
| 2016-2023 | 0.6 | R4 | 0.0585925 | 0.0490024 | 0.041066 | -0.00602156 | -0.0367045 | -0.0214167 | 0.0176961 | -0.0375175 | 0.0255397 | 8 |
| 2016-2023 | 0.6 | R5 | 0.0605985 | 0.0504479 | 0.0394294 | -0.0144615 | -0.0182192 | -0.0426838 | 0.0161501 | -0.0360023 | 0.00675434 | 8 |
| 2020-2023 | 0.6 | R3 | 0.10072 | 0.0821532 | 0.0542201 | 0.00274497 |  | 0.0145778 | 0.0215892 | -0.0316317 | 0.0327831 | 4 |
| 2020-2023 | 0.6 | R4 | 0.0764167 | 0.0664683 | 0.0513869 | -0.00780555 |  | -0.0135839 | 0.0148969 | -0.0355658 | 0.00917109 | 4 |
| 2020-2023 | 0.6 | R5 | 0.079682 | 0.0687481 | 0.0508162 | -0.00969875 |  | 0.0236567 | 0.0245586 | -0.0392285 | 0.0297197 | 4 |
| 2015-2023 | 0.6 | R4 | 0.0624241 | 0.0521721 | 0.0418201 | -0.00292742 | -0.0320112 | -0.0147086 | 0.0147085 | -0.0314927 | 0.0262511 | 9 |
| 2015-2023 | 0.6 | R5 | 0.0581134 | 0.0481669 | 0.0372041 | -0.0120482 | -0.0146748 | -0.0385366 | 0.0134208 | -0.0317169 | 0.00594589 | 9 |
| 2016-2023 | 0.65 | R3 | 0.0941188 | 0.0732982 | 0.0508266 | 0.0133377 | 0.0419351 | 0.0322978 | 0.024649 | -0.0251067 | 0.0507519 | 8 |
| 2016-2023 | 0.65 | R4 | 0.0596416 | 0.0497448 | 0.0418955 | -0.00538156 | -0.0392859 | -0.0197488 | 0.018031 | -0.0406214 | 0.0278532 | 8 |
| 2016-2023 | 0.65 | R5 | 0.0605985 | 0.0504479 | 0.0394294 | -0.0144615 | -0.0182192 | -0.0426838 | 0.0161501 | -0.0360023 | 0.00675434 | 8 |
| 2020-2023 | 0.65 | R3 | 0.107069 | 0.0855993 | 0.0568132 | 0.0186263 |  | 0.0322978 | 0.0273593 | -0.0174659 | 0.0507519 | 4 |
| 2020-2023 | 0.65 | R4 | 0.0770677 | 0.0669432 | 0.0521298 | -0.00757078 |  | -0.016747 | 0.0166209 | -0.0352243 | 0.0110205 | 4 |
| 2020-2023 | 0.65 | R5 | 0.079682 | 0.0687481 | 0.0508162 | -0.00969875 |  | 0.0236567 | 0.0245586 | -0.0392285 | 0.0297197 | 4 |
| 2015-2023 | 0.65 | R4 | 0.0641478 | 0.0535056 | 0.0429311 | -0.00222032 | -0.0343876 | -0.0128733 | 0.014987 | -0.034321 | 0.0285375 | 9 |
| 2015-2023 | 0.65 | R5 | 0.0581134 | 0.0481669 | 0.0372041 | -0.0120482 | -0.0146748 | -0.0385366 | 0.0134208 | -0.0317169 | 0.00594589 | 9 |
| 2016-2023 | 0.7 | R3 | 0.102585 | 0.0788943 | 0.057442 | 0.0289733 | 0.0600914 | 0.0500178 | 0.0327624 | -0.0118563 | 0.0687206 | 8 |
| 2016-2023 | 0.7 | R4 | 0.0608812 | 0.0506243 | 0.0428484 | -0.00478113 | -0.0424269 | -0.0181817 | 0.0184709 | -0.0442943 | 0.0302365 | 8 |
| 2016-2023 | 0.7 | R5 | 0.0605985 | 0.0504479 | 0.0394294 | -0.0144615 | -0.0182192 | -0.0426838 | 0.0161501 | -0.0360023 | 0.00675434 | 8 |
| 2020-2023 | 0.7 | R3 | 0.115503 | 0.0907487 | 0.0630184 | 0.0345077 |  | 0.0500178 | 0.0361577 | -0.00330001 | 0.0687206 | 4 |
| 2020-2023 | 0.7 | R4 | 0.0778525 | 0.0675084 | 0.0529757 | -0.00737845 |  | -0.020231 | 0.0184509 | -0.0348642 | 0.0129825 | 4 |
| 2020-2023 | 0.7 | R5 | 0.079682 | 0.0687481 | 0.0508162 | -0.00969875 |  | 0.0236567 | 0.0245586 | -0.0392285 | 0.0297197 | 4 |
| 2015-2023 | 0.7 | R4 | 0.0660406 | 0.0549479 | 0.044116 | -0.00147706 | -0.0372748 | -0.01045 | 0.0152877 | -0.0376645 | 0.0308837 | 9 |
| 2015-2023 | 0.7 | R5 | 0.0581134 | 0.0481669 | 0.0372041 | -0.0120482 | -0.0146748 | -0.0385366 | 0.0134208 | -0.0317169 | 0.00594589 | 9 |
| 2016-2023 | 0.75 | R3 | 0.112909 | 0.0860002 | 0.0667934 | 0.044609 | 0.0782477 | 0.0677378 | 0.044609 | 0.00139396 | 0.0866894 | 8 |
| 2016-2023 | 0.75 | R4 | 0.0623301 | 0.0516548 | 0.0439531 | -0.00424901 | -0.0464917 | -0.016777 | 0.0190826 | -0.0489067 | 0.0327305 | 8 |
| 2016-2023 | 0.75 | R5 | 0.0605985 | 0.0504479 | 0.0394294 | -0.0144615 | -0.0182192 | -0.0426838 | 0.0161501 | -0.0360023 | 0.00675434 | 8 |
| 2020-2023 | 0.75 | R3 | 0.125602 | 0.0973095 | 0.0718808 | 0.0503891 |  | 0.0677378 | 0.0503891 | 0.0108658 | 0.0866894 | 4 |
| 2020-2023 | 0.75 | R4 | 0.0787602 | 0.0681514 | 0.0539351 | -0.00725928 |  | -0.0242392 | 0.0204547 | -0.0344833 | 0.0151231 | 4 |
| 2020-2023 | 0.75 | R5 | 0.079682 | 0.0687481 | 0.0508162 | -0.00969875 |  | 0.0236567 | 0.0245586 | -0.0392285 | 0.0297197 | 4 |
| 2015-2023 | 0.75 | R4 | 0.0681379 | 0.0565479 | 0.0454729 | -0.000857529 | -0.0410035 | -0.00891338 | 0.0158043 | -0.0418568 | 0.0333249 | 9 |
| 2015-2023 | 0.75 | R5 | 0.0581134 | 0.0481669 | 0.0372041 | -0.0120482 | -0.0146748 | -0.0385366 | 0.0134208 | -0.0317169 | 0.00594589 | 9 |
| 2016-2023 | 0.81 | R3 | 0.127093 | 0.0960219 | 0.080204 | 0.0633718 | 0.100035 | 0.0890019 | 0.0633718 | 0.0172943 | 0.108252 | 8 |
| 2016-2023 | 0.81 | R4 | 0.0637295 | 0.0524372 | 0.0442931 | -0.001665 | -0.0394645 | -0.0151381 | 0.0181437 | -0.0396126 | 0.0359303 | 8 |
| 2016-2023 | 0.81 | R5 | 0.0605985 | 0.0504479 | 0.0394294 | -0.0144615 | -0.0182192 | -0.0426838 | 0.0161501 | -0.0360023 | 0.00675434 | 8 |
| 2020-2023 | 0.81 | R3 | 0.139416 | 0.106669 | 0.0847917 | 0.0694467 |  | 0.0890019 | 0.0694467 | 0.0278649 | 0.108252 | 4 |
| 2020-2023 | 0.81 | R4 | 0.0793446 | 0.0683566 | 0.054411 | -0.00711893 |  | -0.0288097 | 0.0227797 | -0.0343238 | 0.0180893 | 4 |
| 2020-2023 | 0.81 | R5 | 0.079682 | 0.0687481 | 0.0508162 | -0.00969875 |  | 0.0236567 | 0.0245586 | -0.0392285 | 0.0297197 | 4 |
| 2015-2023 | 0.81 | R4 | 0.0705226 | 0.058225 | 0.0465488 | 0.000787593 | -0.0388179 | -0.00755881 | 0.0156553 | -0.0384178 | 0.0363906 | 9 |
| 2015-2023 | 0.81 | R5 | 0.0581134 | 0.0481669 | 0.0372041 | -0.0120482 | -0.0146748 | -0.0385366 | 0.0134208 | -0.0317169 | 0.00594589 | 9 |

### by_year

[CSV](tables/result-8/by_year.csv)

| method | year | days | cold_threshold_c | nrmse_all | nrmse_heat | nrmse_cold10 | peak_week | cold_spell_2018 | cold_spell_2021 | share | window |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R3 | 2016 | 366 | 3.43392 | 0.0725481 | 0.0549445 | 0.0377894 | -0.0252661 |  |  | 0.56 | 2016-2023 |
| R4 | 2016 | 366 | 3.43392 | 0.0496909 | 0.0417504 | 0.037859 | -0.0118396 |  |  | 0.56 | 2016-2023 |
| R5 | 2016 | 366 | 3.43392 | 0.0483587 | 0.0403652 | 0.0362201 | -0.020158 |  |  | 0.56 | 2016-2023 |
| R3 | 2017 | 365 | 3.43392 | 0.0753659 | 0.0573228 | 0.0492265 | -0.0489572 |  |  | 0.56 | 2016-2023 |
| R4 | 2017 | 365 | 3.43392 | 0.0405875 | 0.0332088 | 0.0300658 | -0.00909302 |  |  | 0.56 | 2016-2023 |
| R5 | 2017 | 365 | 3.43392 | 0.0461411 | 0.0361884 | 0.0327521 | -0.0135454 |  |  | 0.56 | 2016-2023 |
| R3 | 2018 | 365 | 3.43392 | 0.0712413 | 0.0539812 | 0.0493215 | 0.010156 | 0.00925372 |  | 0.56 | 2016-2023 |
| R4 | 2018 | 365 | 3.43392 | 0.051549 | 0.0401356 | 0.042502 | -0.0353078 | -0.0349083 |  | 0.56 | 2016-2023 |
| R5 | 2018 | 365 | 3.43392 | 0.0474523 | 0.0372278 | 0.0351191 | -0.0129732 | -0.0182192 |  | 0.56 | 2016-2023 |
| R3 | 2019 | 365 | 3.43392 | 0.0738642 | 0.0569531 | 0.0403574 | -0.0145439 |  |  | 0.56 | 2016-2023 |
| R4 | 2019 | 365 | 3.43392 | 0.0444151 | 0.0357219 | 0.0313008 | 0.0237233 |  |  | 0.56 | 2016-2023 |
| R5 | 2019 | 365 | 3.43392 | 0.0519983 | 0.041843 | 0.0238406 | -0.000566539 |  |  | 0.56 | 2016-2023 |
| R3 | 2020 | 366 | 3.43392 | 0.0849948 | 0.063387 | 0.0508019 | -0.0172193 |  |  | 0.56 | 2016-2023 |
| R4 | 2020 | 366 | 3.43392 | 0.0595491 | 0.0475738 | 0.0396012 | -0.0182891 |  |  | 0.56 | 2016-2023 |
| R5 | 2020 | 366 | 3.43392 | 0.0575259 | 0.0453752 | 0.0406377 | -0.026068 |  |  | 0.56 | 2016-2023 |
| R3 | 2021 | 365 | 3.43392 | 0.0801873 | 0.0652773 | 0.041924 | 0.00193509 |  | 0.000401782 | 0.56 | 2016-2023 |
| R4 | 2021 | 365 | 3.43392 | 0.0487579 | 0.0395797 | 0.033706 | -0.0170283 |  | -0.0228002 | 0.56 | 2016-2023 |
| R5 | 2021 | 365 | 3.43392 | 0.0561169 | 0.0460448 | 0.0413291 | -0.0360023 |  | -0.0426838 | 0.56 | 2016-2023 |
| R3 | 2022 | 365 | 3.43392 | 0.130427 | 0.118325 | 0.0826408 | 0.0184081 |  |  | 0.56 | 2016-2023 |
| R4 | 2022 | 365 | 3.43392 | 0.108998 | 0.100118 | 0.0746802 | 0.0199856 |  |  | 0.56 | 2016-2023 |
| R5 | 2022 | 365 | 3.43392 | 0.11435 | 0.103426 | 0.0715693 | 0.00675434 |  |  | 0.56 | 2016-2023 |
| R3 | 2023 | 365 | 3.43392 | 0.0941506 | 0.0762271 | 0.0421884 | -0.0429644 |  |  | 0.56 | 2016-2023 |
| R4 | 2023 | 365 | 3.43392 | 0.0595471 | 0.049946 | 0.0341456 | -0.00456654 |  |  | 0.56 | 2016-2023 |
| R5 | 2023 | 365 | 3.43392 | 0.0628449 | 0.0531136 | 0.0339667 | -0.0131333 |  |  | 0.56 | 2016-2023 |
| R3 | 2020 | 366 | 3.76163 | 0.0849948 | 0.063387 | 0.0561957 | -0.0172193 |  |  | 0.56 | 2020-2023 |
| R4 | 2020 | 366 | 3.76163 | 0.0777383 | 0.0651842 | 0.0441499 | -0.0358299 |  |  | 0.56 | 2020-2023 |
| R5 | 2020 | 366 | 3.76163 | 0.0767919 | 0.0642796 | 0.043593 | -0.0392285 |  |  | 0.56 | 2020-2023 |
| R3 | 2021 | 365 | 3.76163 | 0.0801873 | 0.0652773 | 0.0414662 | 0.00193509 |  | 0.000401782 | 0.56 | 2020-2023 |
| R4 | 2021 | 365 | 3.76163 | 0.0523067 | 0.0419267 | 0.0407473 | -0.00733547 |  | -0.0112086 | 0.56 | 2020-2023 |
| R5 | 2021 | 365 | 3.76163 | 0.052331 | 0.0404071 | 0.0378199 | 0.0297197 |  | 0.0236567 | 0.56 | 2020-2023 |
| R3 | 2022 | 365 | 3.76163 | 0.130427 | 0.118325 | 0.0803162 | 0.0184081 |  |  | 0.56 | 2020-2023 |
| R4 | 2022 | 365 | 3.76163 | 0.105606 | 0.0967519 | 0.0716539 | 0.00774724 |  |  | 0.56 | 2020-2023 |
| R5 | 2022 | 365 | 3.76163 | 0.110348 | 0.0999102 | 0.0733964 | -0.0103329 |  |  | 0.56 | 2020-2023 |
| R3 | 2023 | 365 | 3.76163 | 0.0941506 | 0.0762271 | 0.0424167 | -0.0429644 |  |  | 0.56 | 2020-2023 |
| R4 | 2023 | 365 | 3.76163 | 0.0683254 | 0.0607613 | 0.0469061 | 0.00336394 |  |  | 0.56 | 2020-2023 |
| R5 | 2023 | 365 | 3.76163 | 0.0792572 | 0.0703957 | 0.0484555 | -0.0189533 |  |  | 0.56 | 2020-2023 |
| R4 | 2015 | 359 | 3.47096 | 0.087023 | 0.0719065 | 0.0493925 | 0.00815329 |  |  | 0.56 | 2015-2023 |
| R5 | 2015 | 359 | 3.47096 | 0.0461476 | 0.035914 | 0.0231194 | -0.000105937 |  |  | 0.56 | 2015-2023 |
| R4 | 2016 | 366 | 3.47096 | 0.0495099 | 0.0411905 | 0.0395293 | -0.0101974 |  |  | 0.56 | 2015-2023 |
| R5 | 2016 | 366 | 3.47096 | 0.0475961 | 0.0396562 | 0.0363298 | -0.0198015 |  |  | 0.56 | 2015-2023 |
| R4 | 2017 | 365 | 3.47096 | 0.0402661 | 0.0334967 | 0.0305312 | -0.00676366 |  |  | 0.56 | 2015-2023 |
| R5 | 2017 | 365 | 3.47096 | 0.0448547 | 0.0357354 | 0.0326019 | -0.011894 |  |  | 0.56 | 2015-2023 |
| R4 | 2018 | 365 | 3.47096 | 0.0503835 | 0.0392768 | 0.041474 | -0.0294779 | -0.0303557 |  | 0.56 | 2015-2023 |
| R5 | 2018 | 365 | 3.47096 | 0.0462775 | 0.0364967 | 0.0354617 | -0.00917607 | -0.0146748 |  | 0.56 | 2015-2023 |
| R4 | 2019 | 365 | 3.47096 | 0.0435813 | 0.0353479 | 0.0320891 | 0.0244515 |  |  | 0.56 | 2015-2023 |
| R5 | 2019 | 365 | 3.47096 | 0.0503626 | 0.040463 | 0.0238798 | 0.000230613 |  |  | 0.56 | 2015-2023 |
| R4 | 2020 | 366 | 3.47096 | 0.0556542 | 0.0445266 | 0.0373138 | -0.0192971 |  |  | 0.56 | 2015-2023 |
| R5 | 2020 | 366 | 3.47096 | 0.0551493 | 0.0433272 | 0.0392233 | -0.0285659 |  |  | 0.56 | 2015-2023 |
| R4 | 2021 | 365 | 3.47096 | 0.0515151 | 0.0408635 | 0.0319161 | -0.0103476 |  | -0.0162327 | 0.56 | 2015-2023 |
| R5 | 2021 | 365 | 3.47096 | 0.0558153 | 0.0453985 | 0.0394337 | -0.0317169 |  | -0.0385366 | 0.56 | 2015-2023 |
| R4 | 2022 | 365 | 3.47096 | 0.110744 | 0.101634 | 0.0740972 | 0.0169925 |  |  | 0.56 | 2015-2023 |
| R5 | 2022 | 365 | 3.47096 | 0.114361 | 0.10345 | 0.0709104 | 0.00594589 |  |  | 0.56 | 2015-2023 |
| R4 | 2023 | 365 | 3.47096 | 0.061894 | 0.0525454 | 0.0327106 | -0.0050846 |  |  | 0.56 | 2015-2023 |
| R5 | 2023 | 365 | 3.47096 | 0.0624564 | 0.0530613 | 0.0338769 | -0.01335 |  |  | 0.56 | 2015-2023 |
| R3 | 2016 | 366 | 3.43392 | 0.0761236 | 0.0568252 | 0.0367626 | -0.0152245 |  |  | 0.6 | 2016-2023 |
| R4 | 2016 | 366 | 3.43392 | 0.0504653 | 0.0422397 | 0.0382799 | -0.0113202 |  |  | 0.6 | 2016-2023 |
| R5 | 2016 | 366 | 3.43392 | 0.0483587 | 0.0403652 | 0.0362201 | -0.020158 |  |  | 0.6 | 2016-2023 |
| R3 | 2017 | 365 | 3.43392 | 0.0773037 | 0.058009 | 0.0479955 | -0.038357 |  |  | 0.6 | 2016-2023 |
| R4 | 2017 | 365 | 3.43392 | 0.0409677 | 0.0334539 | 0.030095 | -0.0087845 |  |  | 0.6 | 2016-2023 |
| R5 | 2017 | 365 | 3.43392 | 0.0461411 | 0.0361884 | 0.0327521 | -0.0135454 |  |  | 0.6 | 2016-2023 |
| R3 | 2018 | 365 | 3.43392 | 0.0722049 | 0.0549661 | 0.0501166 | 0.0244928 | 0.0237788 |  | 0.6 | 2016-2023 |
| R4 | 2018 | 365 | 3.43392 | 0.0532029 | 0.0414048 | 0.0442273 | -0.0375175 | -0.0367045 |  | 0.6 | 2016-2023 |
| R5 | 2018 | 365 | 3.43392 | 0.0474523 | 0.0372278 | 0.0351191 | -0.0129732 | -0.0182192 |  | 0.6 | 2016-2023 |
| R3 | 2019 | 365 | 3.43392 | 0.076068 | 0.0585375 | 0.0358253 | -0.000274714 |  |  | 0.6 | 2016-2023 |
| R4 | 2019 | 365 | 3.43392 | 0.0453373 | 0.0364016 | 0.0323836 | 0.0255397 |  |  | 0.6 | 2016-2023 |
| R5 | 2019 | 365 | 3.43392 | 0.0519983 | 0.041843 | 0.0238406 | -0.000566539 |  |  | 0.6 | 2016-2023 |
| R3 | 2020 | 366 | 3.43392 | 0.089056 | 0.0662788 | 0.0492827 | -0.00605672 |  |  | 0.6 | 2016-2023 |
| R4 | 2020 | 366 | 3.43392 | 0.0604791 | 0.0482639 | 0.0399814 | -0.0176285 |  |  | 0.6 | 2016-2023 |
| R5 | 2020 | 366 | 3.43392 | 0.0575259 | 0.0453752 | 0.0406377 | -0.026068 |  |  | 0.6 | 2016-2023 |
| R3 | 2021 | 365 | 3.43392 | 0.0849666 | 0.0675136 | 0.0420288 | 0.0158852 |  | 0.0145778 | 0.6 | 2016-2023 |
| R4 | 2021 | 365 | 3.43392 | 0.0492823 | 0.0400049 | 0.0339309 | -0.0157071 |  | -0.0214167 | 0.6 | 2016-2023 |
| R5 | 2021 | 365 | 3.43392 | 0.0561169 | 0.0460448 | 0.0413291 | -0.0360023 |  | -0.0426838 | 0.6 | 2016-2023 |
| R3 | 2022 | 365 | 3.43392 | 0.130589 | 0.117322 | 0.0848648 | 0.0327831 |  |  | 0.6 | 2016-2023 |
| R4 | 2022 | 365 | 3.43392 | 0.10904 | 0.10012 | 0.075196 | 0.0211586 |  |  | 0.6 | 2016-2023 |
| R5 | 2022 | 365 | 3.43392 | 0.11435 | 0.103426 | 0.0715693 | 0.00675434 |  |  | 0.6 | 2016-2023 |
| R3 | 2023 | 365 | 3.43392 | 0.0982697 | 0.0774984 | 0.0384014 | -0.0316317 |  |  | 0.6 | 2016-2023 |
| R4 | 2023 | 365 | 3.43392 | 0.0599656 | 0.0501307 | 0.0344336 | -0.00391301 |  |  | 0.6 | 2016-2023 |
| R5 | 2023 | 365 | 3.43392 | 0.0628449 | 0.0531136 | 0.0339667 | -0.0131333 |  |  | 0.6 | 2016-2023 |
| R3 | 2020 | 366 | 3.76163 | 0.089056 | 0.0662788 | 0.0547483 | -0.00605672 |  |  | 0.6 | 2020-2023 |
| R4 | 2020 | 366 | 3.76163 | 0.0783891 | 0.0655905 | 0.0444752 | -0.0355658 |  |  | 0.6 | 2020-2023 |
| R5 | 2020 | 366 | 3.76163 | 0.0767919 | 0.0642796 | 0.043593 | -0.0392285 |  |  | 0.6 | 2020-2023 |
| R3 | 2021 | 365 | 3.76163 | 0.0849666 | 0.0675136 | 0.041839 | 0.0158852 |  | 0.0145778 | 0.6 | 2020-2023 |
| R4 | 2021 | 365 | 3.76163 | 0.0533425 | 0.0429689 | 0.042152 | -0.00983904 |  | -0.0135839 | 0.6 | 2020-2023 |
| R5 | 2021 | 365 | 3.76163 | 0.052331 | 0.0404071 | 0.0378199 | 0.0297197 |  | 0.0236567 | 0.6 | 2020-2023 |
| R3 | 2022 | 365 | 3.76163 | 0.130589 | 0.117322 | 0.0816561 | 0.0327831 |  |  | 0.6 | 2020-2023 |
| R4 | 2022 | 365 | 3.76163 | 0.105784 | 0.096847 | 0.0718614 | 0.00917109 |  |  | 0.6 | 2020-2023 |
| R5 | 2022 | 365 | 3.76163 | 0.110348 | 0.0999102 | 0.0733964 | -0.0103329 |  |  | 0.6 | 2020-2023 |
| R3 | 2023 | 365 | 3.76163 | 0.0982697 | 0.0774984 | 0.038637 | -0.0316317 |  |  | 0.6 | 2020-2023 |
| R4 | 2023 | 365 | 3.76163 | 0.0681511 | 0.0604669 | 0.047059 | 0.00501154 |  |  | 0.6 | 2020-2023 |
| R5 | 2023 | 365 | 3.76163 | 0.0792572 | 0.0703957 | 0.0484555 | -0.0189533 |  |  | 0.6 | 2020-2023 |
| R4 | 2015 | 359 | 3.47096 | 0.0917326 | 0.0758759 | 0.0520987 | 0.00876653 |  |  | 0.6 | 2015-2023 |
| R5 | 2015 | 359 | 3.47096 | 0.0461476 | 0.035914 | 0.0231194 | -0.000105937 |  |  | 0.6 | 2015-2023 |
| R4 | 2016 | 366 | 3.47096 | 0.0503729 | 0.0417334 | 0.0400898 | -0.00962685 |  |  | 0.6 | 2015-2023 |
| R5 | 2016 | 366 | 3.47096 | 0.0475961 | 0.0396562 | 0.0363298 | -0.0198015 |  |  | 0.6 | 2015-2023 |
| R4 | 2017 | 365 | 3.47096 | 0.0407678 | 0.0338437 | 0.0306339 | -0.0063963 |  |  | 0.6 | 2015-2023 |
| R5 | 2017 | 365 | 3.47096 | 0.0448547 | 0.0357354 | 0.0326019 | -0.011894 |  |  | 0.6 | 2015-2023 |
| R4 | 2018 | 365 | 3.47096 | 0.051996 | 0.0405085 | 0.0430302 | -0.0314927 | -0.0320112 |  | 0.6 | 2015-2023 |
| R5 | 2018 | 365 | 3.47096 | 0.0462775 | 0.0364967 | 0.0354617 | -0.00917607 | -0.0146748 |  | 0.6 | 2015-2023 |
| R4 | 2019 | 365 | 3.47096 | 0.0446942 | 0.0362172 | 0.0331728 | 0.0262511 |  |  | 0.6 | 2015-2023 |
| R5 | 2019 | 365 | 3.47096 | 0.0503626 | 0.040463 | 0.0238798 | 0.000230613 |  |  | 0.6 | 2015-2023 |
| R4 | 2020 | 366 | 3.47096 | 0.0565306 | 0.0451652 | 0.0376786 | -0.0185329 |  |  | 0.6 | 2015-2023 |
| R5 | 2020 | 366 | 3.47096 | 0.0551493 | 0.0433272 | 0.0392233 | -0.0285659 |  |  | 0.6 | 2015-2023 |
| R4 | 2021 | 365 | 3.47096 | 0.0522651 | 0.041465 | 0.0322822 | -0.00888818 |  | -0.0147086 | 0.6 | 2015-2023 |
| R5 | 2021 | 365 | 3.47096 | 0.0558153 | 0.0453985 | 0.0394337 | -0.0317169 |  | -0.0385366 | 0.6 | 2015-2023 |
| R4 | 2022 | 365 | 3.47096 | 0.110951 | 0.101793 | 0.0745719 | 0.0179974 |  |  | 0.6 | 2015-2023 |
| R5 | 2022 | 365 | 3.47096 | 0.114361 | 0.10345 | 0.0709104 | 0.00594589 |  |  | 0.6 | 2015-2023 |
| R4 | 2023 | 365 | 3.47096 | 0.0625065 | 0.052947 | 0.0328224 | -0.00442482 |  |  | 0.6 | 2015-2023 |
| R5 | 2023 | 365 | 3.47096 | 0.0624564 | 0.0530613 | 0.0338769 | -0.01335 |  |  | 0.6 | 2015-2023 |
| R3 | 2016 | 366 | 3.43392 | 0.0826009 | 0.0606613 | 0.0386572 | -0.00267258 |  |  | 0.65 | 2016-2023 |
| R4 | 2016 | 366 | 3.43392 | 0.0515547 | 0.0429216 | 0.0388656 | -0.0107114 |  |  | 0.65 | 2016-2023 |
| R5 | 2016 | 366 | 3.43392 | 0.0483587 | 0.0403652 | 0.0362201 | -0.020158 |  |  | 0.65 | 2016-2023 |
| R3 | 2017 | 365 | 3.43392 | 0.0825635 | 0.0612338 | 0.0500538 | -0.0251067 |  |  | 0.65 | 2016-2023 |
| R4 | 2017 | 365 | 3.43392 | 0.0415869 | 0.0338444 | 0.0301745 | -0.00840395 |  |  | 0.65 | 2016-2023 |
| R5 | 2017 | 365 | 3.43392 | 0.0461411 | 0.0361884 | 0.0327521 | -0.0135454 |  |  | 0.65 | 2016-2023 |
| R3 | 2018 | 365 | 3.43392 | 0.0773052 | 0.059029 | 0.055136 | 0.0424137 | 0.0419351 |  | 0.65 | 2016-2023 |
| R4 | 2018 | 365 | 3.43392 | 0.0555671 | 0.0432198 | 0.0466429 | -0.0406214 | -0.0392859 |  | 0.65 | 2016-2023 |
| R5 | 2018 | 365 | 3.43392 | 0.0474523 | 0.0372278 | 0.0351191 | -0.0129732 | -0.0182192 |  | 0.65 | 2016-2023 |
| R3 | 2019 | 365 | 3.43392 | 0.0822048 | 0.0630638 | 0.0364096 | 0.0175617 |  |  | 0.65 | 2016-2023 |
| R4 | 2019 | 365 | 3.43392 | 0.0467407 | 0.0374515 | 0.0338107 | 0.0278532 |  |  | 0.65 | 2016-2023 |
| R5 | 2019 | 365 | 3.43392 | 0.0519983 | 0.041843 | 0.0238406 | -0.000566539 |  |  | 0.65 | 2016-2023 |
| R3 | 2020 | 366 | 3.43392 | 0.0963738 | 0.0715813 | 0.051101 | 0.00789653 |  |  | 0.65 | 2016-2023 |
| R4 | 2020 | 366 | 3.43392 | 0.0617728 | 0.0492218 | 0.0405557 | -0.0167339 |  |  | 0.65 | 2016-2023 |
| R5 | 2020 | 366 | 3.43392 | 0.0575259 | 0.0453752 | 0.0406377 | -0.026068 |  |  | 0.65 | 2016-2023 |
| R3 | 2021 | 365 | 3.43392 | 0.0933577 | 0.0724922 | 0.0471245 | 0.0333228 |  | 0.0322978 | 0.65 | 2016-2023 |
| R4 | 2021 | 365 | 3.43392 | 0.0501214 | 0.0406918 | 0.0343691 | -0.0141148 |  | -0.0197488 | 0.65 | 2016-2023 |
| R5 | 2021 | 365 | 3.43392 | 0.0561169 | 0.0460448 | 0.0413291 | -0.0360023 |  | -0.0426838 | 0.65 | 2016-2023 |
| R3 | 2022 | 365 | 3.43392 | 0.133078 | 0.117594 | 0.0905189 | 0.0507519 |  |  | 0.65 | 2016-2023 |
| R4 | 2022 | 365 | 3.43392 | 0.109169 | 0.100165 | 0.0759155 | 0.0227444 |  |  | 0.65 | 2016-2023 |
| R5 | 2022 | 365 | 3.43392 | 0.11435 | 0.103426 | 0.0715693 | 0.00675434 |  |  | 0.65 | 2016-2023 |
| R3 | 2023 | 365 | 3.43392 | 0.105466 | 0.0807298 | 0.037612 | -0.0174659 |  |  | 0.65 | 2016-2023 |
| R4 | 2023 | 365 | 3.43392 | 0.0606202 | 0.0504431 | 0.0348297 | -0.00306479 |  |  | 0.65 | 2016-2023 |
| R5 | 2023 | 365 | 3.43392 | 0.0628449 | 0.0531136 | 0.0339667 | -0.0131333 |  |  | 0.65 | 2016-2023 |
| R3 | 2020 | 366 | 3.76163 | 0.0963738 | 0.0715813 | 0.0561548 | 0.00789653 |  |  | 0.65 | 2020-2023 |
| R4 | 2020 | 366 | 3.76163 | 0.0793013 | 0.0661576 | 0.0449317 | -0.0352243 |  |  | 0.65 | 2020-2023 |
| R5 | 2020 | 366 | 3.76163 | 0.0767919 | 0.0642796 | 0.043593 | -0.0392285 |  |  | 0.65 | 2020-2023 |
| R3 | 2021 | 365 | 3.76163 | 0.0933577 | 0.0724922 | 0.0470372 | 0.0333228 |  | 0.0322978 | 0.65 | 2020-2023 |
| R4 | 2021 | 365 | 3.76163 | 0.0548086 | 0.044408 | 0.0441055 | -0.0131591 |  | -0.016747 | 0.65 | 2020-2023 |
| R5 | 2021 | 365 | 3.76163 | 0.052331 | 0.0404071 | 0.0378199 | 0.0297197 |  | 0.0236567 | 0.65 | 2020-2023 |
| R3 | 2022 | 365 | 3.76163 | 0.133078 | 0.117594 | 0.0862522 | 0.0507519 |  |  | 0.65 | 2020-2023 |
| R4 | 2022 | 365 | 3.76163 | 0.106097 | 0.0970239 | 0.0721875 | 0.0110205 |  |  | 0.65 | 2020-2023 |
| R5 | 2022 | 365 | 3.76163 | 0.110348 | 0.0999102 | 0.0733964 | -0.0103329 |  |  | 0.65 | 2020-2023 |
| R3 | 2023 | 365 | 3.76163 | 0.105466 | 0.0807298 | 0.0378084 | -0.0174659 |  |  | 0.65 | 2020-2023 |
| R4 | 2023 | 365 | 3.76163 | 0.0680644 | 0.0601831 | 0.0472948 | 0.00707983 |  |  | 0.65 | 2020-2023 |
| R5 | 2023 | 365 | 3.76163 | 0.0792572 | 0.0703957 | 0.0484555 | -0.0189533 |  |  | 0.65 | 2020-2023 |
| R4 | 2015 | 359 | 3.47096 | 0.0977316 | 0.080918 | 0.0555322 | 0.00954552 |  |  | 0.65 | 2015-2023 |
| R5 | 2015 | 359 | 3.47096 | 0.0461476 | 0.035914 | 0.0231194 | -0.000105937 |  |  | 0.65 | 2015-2023 |
| R4 | 2016 | 366 | 3.47096 | 0.0515869 | 0.0424891 | 0.0408633 | -0.0089766 |  |  | 0.65 | 2015-2023 |
| R5 | 2016 | 366 | 3.47096 | 0.0475961 | 0.0396562 | 0.0363298 | -0.0198015 |  |  | 0.65 | 2015-2023 |
| R4 | 2017 | 365 | 3.47096 | 0.0415412 | 0.0343668 | 0.0308093 | -0.00593661 |  |  | 0.65 | 2015-2023 |
| R5 | 2017 | 365 | 3.47096 | 0.0448547 | 0.0357354 | 0.0326019 | -0.011894 |  |  | 0.65 | 2015-2023 |
| R4 | 2018 | 365 | 3.47096 | 0.0542871 | 0.0422602 | 0.0452236 | -0.034321 | -0.0343876 |  | 0.65 | 2015-2023 |
| R5 | 2018 | 365 | 3.47096 | 0.0462775 | 0.0364967 | 0.0354617 | -0.00917607 | -0.0146748 |  | 0.65 | 2015-2023 |
| R4 | 2019 | 365 | 3.47096 | 0.0463443 | 0.0375106 | 0.0345898 | 0.0285375 |  |  | 0.65 | 2015-2023 |
| R5 | 2019 | 365 | 3.47096 | 0.0503626 | 0.040463 | 0.0238798 | 0.000230613 |  |  | 0.65 | 2015-2023 |
| R4 | 2020 | 366 | 3.47096 | 0.057771 | 0.046066 | 0.0382412 | -0.0175116 |  |  | 0.65 | 2015-2023 |
| R5 | 2020 | 366 | 3.47096 | 0.0551493 | 0.0433272 | 0.0392233 | -0.0285659 |  |  | 0.65 | 2015-2023 |
| R4 | 2021 | 365 | 3.47096 | 0.0533733 | 0.0423652 | 0.0329145 | -0.00713097 |  | -0.0128733 | 0.65 | 2015-2023 |
| R5 | 2021 | 365 | 3.47096 | 0.0558153 | 0.0453985 | 0.0394337 | -0.0317169 |  | -0.0385366 | 0.65 | 2015-2023 |
| R4 | 2022 | 365 | 3.47096 | 0.111292 | 0.102041 | 0.075227 | 0.0193669 |  |  | 0.65 | 2015-2023 |
| R5 | 2022 | 365 | 3.47096 | 0.114361 | 0.10345 | 0.0709104 | 0.00594589 |  |  | 0.65 | 2015-2023 |
| R4 | 2023 | 365 | 3.47096 | 0.0634025 | 0.0535338 | 0.0329794 | -0.00355605 |  |  | 0.65 | 2015-2023 |
| R5 | 2023 | 365 | 3.47096 | 0.0624564 | 0.0530613 | 0.0338769 | -0.01335 |  |  | 0.65 | 2015-2023 |
| R3 | 2016 | 366 | 3.43392 | 0.0908575 | 0.0658733 | 0.0436161 | 0.00987938 |  |  | 0.7 | 2016-2023 |
| R4 | 2016 | 366 | 3.43392 | 0.0527828 | 0.043683 | 0.0395227 | -0.0101689 |  |  | 0.7 | 2016-2023 |
| R5 | 2016 | 366 | 3.43392 | 0.0483587 | 0.0403652 | 0.0362201 | -0.020158 |  |  | 0.7 | 2016-2023 |
| R3 | 2017 | 365 | 3.43392 | 0.0904489 | 0.0667191 | 0.0556565 | -0.0118563 |  |  | 0.7 | 2016-2023 |
| R4 | 2017 | 365 | 3.43392 | 0.0423606 | 0.0343257 | 0.0303016 | -0.00803171 |  |  | 0.7 | 2016-2023 |
| R5 | 2017 | 365 | 3.43392 | 0.0461411 | 0.0361884 | 0.0327521 | -0.0135454 |  |  | 0.7 | 2016-2023 |
| R3 | 2018 | 365 | 3.43392 | 0.0859878 | 0.0656748 | 0.0636039 | 0.0603346 | 0.0600914 |  | 0.7 | 2016-2023 |
| R4 | 2018 | 365 | 3.43392 | 0.0583331 | 0.0453412 | 0.0494201 | -0.0442943 | -0.0424269 |  | 0.7 | 2016-2023 |
| R5 | 2018 | 365 | 3.43392 | 0.0474523 | 0.0372278 | 0.0351191 | -0.0129732 | -0.0182192 |  | 0.7 | 2016-2023 |
| R3 | 2019 | 365 | 3.43392 | 0.0913742 | 0.0698919 | 0.0435236 | 0.0353982 |  |  | 0.7 | 2016-2023 |
| R4 | 2019 | 365 | 3.43392 | 0.0484044 | 0.0387144 | 0.03532 | 0.0302365 |  |  | 0.7 | 2016-2023 |
| R5 | 2019 | 365 | 3.43392 | 0.0519983 | 0.041843 | 0.0238406 | -0.000566539 |  |  | 0.7 | 2016-2023 |
| R3 | 2020 | 366 | 3.43392 | 0.105692 | 0.0783987 | 0.0566379 | 0.0218498 |  |  | 0.7 | 2016-2023 |
| R4 | 2020 | 366 | 3.43392 | 0.063211 | 0.0502888 | 0.0412512 | -0.0157278 |  |  | 0.7 | 2016-2023 |
| R5 | 2020 | 366 | 3.43392 | 0.0575259 | 0.0453752 | 0.0406377 | -0.026068 |  |  | 0.7 | 2016-2023 |
| R3 | 2021 | 365 | 3.43392 | 0.103819 | 0.0794619 | 0.0562814 | 0.0507605 |  | 0.0500178 | 0.7 | 2016-2023 |
| R4 | 2021 | 365 | 3.43392 | 0.0511472 | 0.0415355 | 0.0349778 | -0.0126196 |  | -0.0181817 | 0.7 | 2016-2023 |
| R5 | 2021 | 365 | 3.43392 | 0.0561169 | 0.0460448 | 0.0413291 | -0.0360023 |  | -0.0426838 | 0.7 | 2016-2023 |
| R3 | 2022 | 365 | 3.43392 | 0.137971 | 0.119546 | 0.0988419 | 0.0687206 |  |  | 0.7 | 2016-2023 |
| R4 | 2022 | 365 | 3.43392 | 0.109384 | 0.100257 | 0.0767363 | 0.0245227 |  |  | 0.7 | 2016-2023 |
| R5 | 2022 | 365 | 3.43392 | 0.11435 | 0.103426 | 0.0715693 | 0.00675434 |  |  | 0.7 | 2016-2023 |
| R3 | 2023 | 365 | 3.43392 | 0.114532 | 0.085588 | 0.0413747 | -0.00330001 |  |  | 0.7 | 2016-2023 |
| R4 | 2023 | 365 | 3.43392 | 0.0614268 | 0.0508484 | 0.0352578 | -0.00216588 |  |  | 0.7 | 2016-2023 |
| R5 | 2023 | 365 | 3.43392 | 0.0628449 | 0.0531136 | 0.0339667 | -0.0131333 |  |  | 0.7 | 2016-2023 |
| R3 | 2020 | 366 | 3.76163 | 0.105692 | 0.0783987 | 0.0608745 | 0.0218498 |  |  | 0.7 | 2020-2023 |
| R4 | 2020 | 366 | 3.76163 | 0.0803183 | 0.0667886 | 0.0454423 | -0.0348642 |  |  | 0.7 | 2020-2023 |
| R5 | 2020 | 366 | 3.76163 | 0.0767919 | 0.0642796 | 0.043593 | -0.0392285 |  |  | 0.7 | 2020-2023 |
| R3 | 2021 | 365 | 3.76163 | 0.103819 | 0.0794619 | 0.0560774 | 0.0507605 |  | 0.0500178 | 0.7 | 2020-2023 |
| R4 | 2021 | 365 | 3.76163 | 0.0564635 | 0.0459903 | 0.0462936 | -0.0167945 |  | -0.020231 | 0.7 | 2020-2023 |
| R5 | 2021 | 365 | 3.76163 | 0.052331 | 0.0404071 | 0.0378199 | 0.0297197 |  | 0.0236567 | 0.7 | 2020-2023 |
| R3 | 2022 | 365 | 3.76163 | 0.137971 | 0.119546 | 0.0936335 | 0.0687206 |  |  | 0.7 | 2020-2023 |
| R4 | 2022 | 365 | 3.76163 | 0.106504 | 0.0972623 | 0.0725918 | 0.0129825 |  |  | 0.7 | 2020-2023 |
| R5 | 2022 | 365 | 3.76163 | 0.110348 | 0.0999102 | 0.0733964 | -0.0103329 |  |  | 0.7 | 2020-2023 |
| R3 | 2023 | 365 | 3.76163 | 0.114532 | 0.085588 | 0.0414883 | -0.00330001 |  |  | 0.7 | 2020-2023 |
| R4 | 2023 | 365 | 3.76163 | 0.068124 | 0.0599924 | 0.047575 | 0.00916242 |  |  | 0.7 | 2020-2023 |
| R5 | 2023 | 365 | 3.76163 | 0.0792572 | 0.0703957 | 0.0484555 | -0.0189533 |  |  | 0.7 | 2020-2023 |
| R4 | 2015 | 359 | 3.47096 | 0.103832 | 0.0860316 | 0.0590142 | 0.0103447 |  |  | 0.7 | 2015-2023 |
| R5 | 2015 | 359 | 3.47096 | 0.0461476 | 0.035914 | 0.0231194 | -0.000105937 |  |  | 0.7 | 2015-2023 |
| R4 | 2016 | 366 | 3.47096 | 0.0529614 | 0.0433325 | 0.0417318 | -0.00843 |  |  | 0.7 | 2015-2023 |
| R5 | 2016 | 366 | 3.47096 | 0.0475961 | 0.0396562 | 0.0363298 | -0.0198015 |  |  | 0.7 | 2015-2023 |
| R4 | 2017 | 365 | 3.47096 | 0.0424687 | 0.0349846 | 0.0310361 | -0.00547614 |  |  | 0.7 | 2015-2023 |
| R5 | 2017 | 365 | 3.47096 | 0.0448547 | 0.0357354 | 0.0326019 | -0.011894 |  |  | 0.7 | 2015-2023 |
| R4 | 2018 | 365 | 3.47096 | 0.0569442 | 0.0442904 | 0.0477608 | -0.0376645 | -0.0372748 |  | 0.7 | 2015-2023 |
| R5 | 2018 | 365 | 3.47096 | 0.0462775 | 0.0364967 | 0.0354617 | -0.00917607 | -0.0146748 |  | 0.7 | 2015-2023 |
| R4 | 2019 | 365 | 3.47096 | 0.0482588 | 0.0390199 | 0.0360741 | 0.0308837 |  |  | 0.7 | 2015-2023 |
| R5 | 2019 | 365 | 3.47096 | 0.0503626 | 0.040463 | 0.0238798 | 0.000230613 |  |  | 0.7 | 2015-2023 |
| R4 | 2020 | 366 | 3.47096 | 0.0591728 | 0.047086 | 0.0389313 | -0.0163838 |  |  | 0.7 | 2015-2023 |
| R5 | 2020 | 366 | 3.47096 | 0.0551493 | 0.0433272 | 0.0392233 | -0.0285659 |  |  | 0.7 | 2015-2023 |
| R4 | 2021 | 365 | 3.47096 | 0.0545522 | 0.0432245 | 0.0333872 | -0.00487072 |  | -0.01045 | 0.7 | 2015-2023 |
| R5 | 2021 | 365 | 3.47096 | 0.0558153 | 0.0453985 | 0.0394337 | -0.0317169 |  | -0.0385366 | 0.7 | 2015-2023 |
| R4 | 2022 | 365 | 3.47096 | 0.111724 | 0.102344 | 0.0759651 | 0.0209192 |  |  | 0.7 | 2015-2023 |
| R5 | 2022 | 365 | 3.47096 | 0.114361 | 0.10345 | 0.0709104 | 0.00594589 |  |  | 0.7 | 2015-2023 |
| R4 | 2023 | 365 | 3.47096 | 0.0644518 | 0.0542184 | 0.0331431 | -0.00261608 |  |  | 0.7 | 2015-2023 |
| R5 | 2023 | 365 | 3.47096 | 0.0624564 | 0.0530613 | 0.0338769 | -0.01335 |  |  | 0.7 | 2015-2023 |
| R3 | 2016 | 366 | 3.43392 | 0.100456 | 0.0721639 | 0.0507489 | 0.0224313 |  |  | 0.75 | 2016-2023 |
| R4 | 2016 | 366 | 3.43392 | 0.0541628 | 0.0445302 | 0.0402633 | -0.00973368 |  |  | 0.75 | 2016-2023 |
| R5 | 2016 | 366 | 3.43392 | 0.0483587 | 0.0403652 | 0.0362201 | -0.020158 |  |  | 0.75 | 2016-2023 |
| R3 | 2017 | 365 | 3.43392 | 0.100343 | 0.0739638 | 0.0638778 | 0.00139396 |  |  | 0.75 | 2016-2023 |
| R4 | 2017 | 365 | 3.43392 | 0.0432823 | 0.0348949 | 0.0304759 | -0.00767281 |  |  | 0.75 | 2016-2023 |
| R5 | 2017 | 365 | 3.43392 | 0.0461411 | 0.0361884 | 0.0327521 | -0.0135454 |  |  | 0.75 | 2016-2023 |
| R3 | 2018 | 365 | 3.43392 | 0.0972985 | 0.0742128 | 0.0743513 | 0.0782556 | 0.0782477 |  | 0.75 | 2016-2023 |
| R4 | 2018 | 365 | 3.43392 | 0.061667 | 0.047892 | 0.0527244 | -0.0489067 | -0.0464917 |  | 0.75 | 2016-2023 |
| R5 | 2018 | 365 | 3.43392 | 0.0474523 | 0.0372278 | 0.0351191 | -0.0129732 | -0.0182192 |  | 0.75 | 2016-2023 |
| R3 | 2019 | 365 | 3.43392 | 0.102768 | 0.0784228 | 0.0546752 | 0.0532347 |  |  | 0.75 | 2016-2023 |
| R4 | 2019 | 365 | 3.43392 | 0.0503117 | 0.0401848 | 0.0369199 | 0.0327305 |  |  | 0.75 | 2016-2023 |
| R5 | 2019 | 365 | 3.43392 | 0.0519983 | 0.041843 | 0.0238406 | -0.000566539 |  |  | 0.75 | 2016-2023 |
| R3 | 2020 | 366 | 3.43392 | 0.116532 | 0.086373 | 0.0649491 | 0.035803 |  |  | 0.75 | 2016-2023 |
| R4 | 2020 | 366 | 3.43392 | 0.064799 | 0.0514753 | 0.0420904 | -0.0145457 |  |  | 0.75 | 2016-2023 |
| R5 | 2020 | 366 | 3.43392 | 0.0575259 | 0.0453752 | 0.0406377 | -0.026068 |  |  | 0.75 | 2016-2023 |
| R3 | 2021 | 365 | 3.43392 | 0.11579 | 0.0879506 | 0.0678752 | 0.0681981 |  | 0.0677378 | 0.75 | 2016-2023 |
| R4 | 2021 | 365 | 3.43392 | 0.0523358 | 0.0425129 | 0.0357533 | -0.0112808 |  | -0.016777 | 0.75 | 2016-2023 |
| R5 | 2021 | 365 | 3.43392 | 0.0561169 | 0.0460448 | 0.0413291 | -0.0360023 |  | -0.0426838 | 0.75 | 2016-2023 |
| R3 | 2022 | 365 | 3.43392 | 0.145025 | 0.123099 | 0.109225 | 0.0866894 |  |  | 0.75 | 2016-2023 |
| R4 | 2022 | 365 | 3.43392 | 0.109683 | 0.100396 | 0.0776936 | 0.0266037 |  |  | 0.75 | 2016-2023 |
| R5 | 2022 | 365 | 3.43392 | 0.11435 | 0.103426 | 0.0715693 | 0.00675434 |  |  | 0.75 | 2016-2023 |
| R3 | 2023 | 365 | 3.43392 | 0.125062 | 0.0918151 | 0.0486444 | 0.0108658 |  |  | 0.75 | 2016-2023 |
| R4 | 2023 | 365 | 3.43392 | 0.062399 | 0.0513524 | 0.0357043 | -0.00118651 |  |  | 0.75 | 2016-2023 |
| R5 | 2023 | 365 | 3.43392 | 0.0628449 | 0.0531136 | 0.0339667 | -0.0131333 |  |  | 0.75 | 2016-2023 |
| R3 | 2020 | 366 | 3.76163 | 0.116532 | 0.086373 | 0.0682232 | 0.035803 |  |  | 0.75 | 2020-2023 |
| R4 | 2020 | 366 | 3.76163 | 0.0813932 | 0.0674393 | 0.046001 | -0.0344833 |  |  | 0.75 | 2020-2023 |
| R5 | 2020 | 366 | 3.76163 | 0.0767919 | 0.0642796 | 0.043593 | -0.0392285 |  |  | 0.75 | 2020-2023 |
| R3 | 2021 | 365 | 3.76163 | 0.11579 | 0.0879506 | 0.0674317 | 0.0681981 |  | 0.0677378 | 0.75 | 2020-2023 |
| R4 | 2021 | 365 | 3.76163 | 0.0583213 | 0.0477158 | 0.0487661 | -0.0209447 |  | -0.0242392 | 0.75 | 2020-2023 |
| R5 | 2021 | 365 | 3.76163 | 0.052331 | 0.0404071 | 0.0378199 | 0.0297197 |  | 0.0236567 | 0.75 | 2020-2023 |
| R3 | 2022 | 365 | 3.76163 | 0.145025 | 0.123099 | 0.103204 | 0.0866894 |  |  | 0.75 | 2020-2023 |
| R4 | 2022 | 365 | 3.76163 | 0.106996 | 0.0975573 | 0.0730828 | 0.0151231 |  |  | 0.75 | 2020-2023 |
| R5 | 2022 | 365 | 3.76163 | 0.110348 | 0.0999102 | 0.0733964 | -0.0103329 |  |  | 0.75 | 2020-2023 |
| R3 | 2023 | 365 | 3.76163 | 0.125062 | 0.0918151 | 0.0486642 | 0.0108658 |  |  | 0.75 | 2020-2023 |
| R4 | 2023 | 365 | 3.76163 | 0.0683301 | 0.0598931 | 0.0478906 | 0.0112678 |  |  | 0.75 | 2020-2023 |
| R5 | 2023 | 365 | 3.76163 | 0.0792572 | 0.0703957 | 0.0484555 | -0.0189533 |  |  | 0.75 | 2020-2023 |
| R4 | 2015 | 359 | 3.47096 | 0.110013 | 0.0911989 | 0.0625396 | 0.0111762 |  |  | 0.75 | 2015-2023 |
| R5 | 2015 | 359 | 3.47096 | 0.0461476 | 0.035914 | 0.0231194 | -0.000105937 |  |  | 0.75 | 2015-2023 |
| R4 | 2016 | 366 | 3.47096 | 0.0545248 | 0.0442727 | 0.0427249 | -0.00805167 |  |  | 0.75 | 2015-2023 |
| R5 | 2016 | 366 | 3.47096 | 0.0475961 | 0.0396562 | 0.0363298 | -0.0198015 |  |  | 0.75 | 2015-2023 |
| R4 | 2017 | 365 | 3.47096 | 0.0435404 | 0.0356924 | 0.0313133 | -0.0050144 |  |  | 0.75 | 2015-2023 |
| R5 | 2017 | 365 | 3.47096 | 0.0448547 | 0.0357354 | 0.0326019 | -0.011894 |  |  | 0.75 | 2015-2023 |
| R4 | 2018 | 365 | 3.47096 | 0.060109 | 0.0467019 | 0.0507948 | -0.0418568 | -0.0410035 |  | 0.75 | 2015-2023 |
| R5 | 2018 | 365 | 3.47096 | 0.0462775 | 0.0364967 | 0.0354617 | -0.00917607 | -0.0146748 |  | 0.75 | 2015-2023 |
| R4 | 2019 | 365 | 3.47096 | 0.0504165 | 0.0407355 | 0.0376287 | 0.0333249 |  |  | 0.75 | 2015-2023 |
| R5 | 2019 | 365 | 3.47096 | 0.0503626 | 0.040463 | 0.0238798 | 0.000230613 |  |  | 0.75 | 2015-2023 |
| R4 | 2020 | 366 | 3.47096 | 0.0607442 | 0.0482391 | 0.0397689 | -0.0150875 |  |  | 0.75 | 2015-2023 |
| R5 | 2020 | 366 | 3.47096 | 0.0551493 | 0.0433272 | 0.0392233 | -0.0285659 |  |  | 0.75 | 2015-2023 |
| R4 | 2021 | 365 | 3.47096 | 0.0559764 | 0.0443837 | 0.0343796 | -0.00340449 |  | -0.00891338 | 0.75 | 2015-2023 |
| R5 | 2021 | 365 | 3.47096 | 0.0558153 | 0.0453985 | 0.0394337 | -0.0317169 |  | -0.0385366 | 0.75 | 2015-2023 |
| R4 | 2022 | 365 | 3.47096 | 0.112242 | 0.102697 | 0.0768145 | 0.0227594 |  |  | 0.75 | 2015-2023 |
| R5 | 2022 | 365 | 3.47096 | 0.114361 | 0.10345 | 0.0709104 | 0.00594589 |  |  | 0.75 | 2015-2023 |
| R4 | 2023 | 365 | 3.47096 | 0.0656748 | 0.0550097 | 0.033292 | -0.00156347 |  |  | 0.75 | 2015-2023 |
| R5 | 2023 | 365 | 3.47096 | 0.0624564 | 0.0530613 | 0.0338769 | -0.01335 |  |  | 0.75 | 2015-2023 |
| R3 | 2016 | 366 | 3.43392 | 0.113262 | 0.0807791 | 0.0610988 | 0.0374937 |  |  | 0.81 | 2016-2023 |
| R4 | 2016 | 366 | 3.43392 | 0.0560676 | 0.0456836 | 0.0413035 | -0.00949411 |  |  | 0.81 | 2016-2023 |
| R5 | 2016 | 366 | 3.43392 | 0.0483587 | 0.0403652 | 0.0362201 | -0.020158 |  |  | 0.81 | 2016-2023 |
| R3 | 2017 | 365 | 3.43392 | 0.114126 | 0.084336 | 0.0759936 | 0.0172943 |  |  | 0.81 | 2016-2023 |
| R4 | 2017 | 365 | 3.43392 | 0.044586 | 0.0357036 | 0.0307474 | -0.00728877 |  |  | 0.81 | 2016-2023 |
| R5 | 2017 | 365 | 3.43392 | 0.0461411 | 0.0361884 | 0.0327521 | -0.0135454 |  |  | 0.81 | 2016-2023 |
| R3 | 2018 | 365 | 3.43392 | 0.113224 | 0.0861589 | 0.0890909 | 0.0997607 | 0.100035 |  | 0.81 | 2016-2023 |
| R4 | 2018 | 365 | 3.43392 | 0.0616244 | 0.0463613 | 0.0480353 | -0.0396126 | -0.0394645 |  | 0.81 | 2016-2023 |
| R5 | 2018 | 365 | 3.43392 | 0.0474523 | 0.0372278 | 0.0351191 | -0.0129732 | -0.0182192 |  | 0.81 | 2016-2023 |
| R3 | 2019 | 365 | 3.43392 | 0.118466 | 0.0902234 | 0.0706992 | 0.0746384 |  |  | 0.81 | 2016-2023 |
| R4 | 2019 | 365 | 3.43392 | 0.0528475 | 0.0422373 | 0.0389597 | 0.0359303 |  |  | 0.81 | 2016-2023 |
| R5 | 2019 | 365 | 3.43392 | 0.0519983 | 0.041843 | 0.0238406 | -0.000566539 |  |  | 0.81 | 2016-2023 |
| R3 | 2020 | 366 | 3.43392 | 0.131013 | 0.0970656 | 0.0773143 | 0.0525469 |  |  | 0.81 | 2016-2023 |
| R4 | 2020 | 366 | 3.43392 | 0.0669026 | 0.0530675 | 0.0433266 | -0.0127626 |  |  | 0.81 | 2016-2023 |
| R5 | 2020 | 366 | 3.43392 | 0.0575259 | 0.0453752 | 0.0406377 | -0.026068 |  |  | 0.81 | 2016-2023 |
| R3 | 2021 | 365 | 3.43392 | 0.131566 | 0.0995919 | 0.0835737 | 0.0891232 |  | 0.0890019 | 0.81 | 2016-2023 |
| R4 | 2021 | 365 | 3.43392 | 0.0538276 | 0.0437342 | 0.036609 | -0.0100768 |  | -0.0151381 | 0.81 | 2016-2023 |
| R5 | 2021 | 365 | 3.43392 | 0.0561169 | 0.0460448 | 0.0413291 | -0.0360023 |  | -0.0426838 | 0.81 | 2016-2023 |
| R3 | 2022 | 365 | 3.43392 | 0.155924 | 0.129286 | 0.123669 | 0.108252 |  |  | 0.81 | 2016-2023 |
| R4 | 2022 | 365 | 3.43392 | 0.110165 | 0.100628 | 0.0791321 | 0.0298174 |  |  | 0.81 | 2016-2023 |
| R5 | 2022 | 365 | 3.43392 | 0.11435 | 0.103426 | 0.0715693 | 0.00675434 |  |  | 0.81 | 2016-2023 |
| R3 | 2023 | 365 | 3.43392 | 0.139159 | 0.100734 | 0.060192 | 0.0278649 |  |  | 0.81 | 2016-2023 |
| R4 | 2023 | 365 | 3.43392 | 0.0638156 | 0.0520824 | 0.0362311 | 0.000167185 |  |  | 0.81 | 2016-2023 |
| R5 | 2023 | 365 | 3.43392 | 0.0628449 | 0.0531136 | 0.0339667 | -0.0131333 |  |  | 0.81 | 2016-2023 |
| R3 | 2020 | 366 | 3.76163 | 0.131013 | 0.0970656 | 0.0794735 | 0.0525469 |  |  | 0.81 | 2020-2023 |
| R4 | 2020 | 366 | 3.76163 | 0.0816618 | 0.0672187 | 0.046445 | -0.0343238 |  |  | 0.81 | 2020-2023 |
| R5 | 2020 | 366 | 3.76163 | 0.0767919 | 0.0642796 | 0.043593 | -0.0392285 |  |  | 0.81 | 2020-2023 |
| R3 | 2021 | 365 | 3.76163 | 0.131566 | 0.0995919 | 0.0827678 | 0.0891232 |  | 0.0890019 | 0.81 | 2020-2023 |
| R4 | 2021 | 365 | 3.76163 | 0.0598315 | 0.0490799 | 0.0500506 | -0.0254735 |  | -0.0288097 | 0.81 | 2020-2023 |
| R5 | 2021 | 365 | 3.76163 | 0.052331 | 0.0404071 | 0.0378199 | 0.0297197 |  | 0.0236567 | 0.81 | 2020-2023 |
| R3 | 2022 | 365 | 3.76163 | 0.155924 | 0.129286 | 0.116815 | 0.108252 |  |  | 0.81 | 2020-2023 |
| R4 | 2022 | 365 | 3.76163 | 0.107699 | 0.0980074 | 0.0738247 | 0.0180893 |  |  | 0.81 | 2020-2023 |
| R5 | 2022 | 365 | 3.76163 | 0.110348 | 0.0999102 | 0.0733964 | -0.0103329 |  |  | 0.81 | 2020-2023 |
| R3 | 2023 | 365 | 3.76163 | 0.139159 | 0.100734 | 0.0601108 | 0.0278649 |  |  | 0.81 | 2020-2023 |
| R4 | 2023 | 365 | 3.76163 | 0.068186 | 0.0591202 | 0.0473236 | 0.0132323 |  |  | 0.81 | 2020-2023 |
| R5 | 2023 | 365 | 3.76163 | 0.0792572 | 0.0703957 | 0.0484555 | -0.0189533 |  |  | 0.81 | 2020-2023 |
| R4 | 2015 | 359 | 3.47096 | 0.117334 | 0.0972574 | 0.0667899 | 0.0121838 |  |  | 0.81 | 2015-2023 |
| R5 | 2015 | 359 | 3.47096 | 0.0461476 | 0.035914 | 0.0231194 | -0.000105937 |  |  | 0.81 | 2015-2023 |
| R4 | 2016 | 366 | 3.47096 | 0.056841 | 0.0455587 | 0.04401 | -0.00803692 |  |  | 0.81 | 2015-2023 |
| R5 | 2016 | 366 | 3.47096 | 0.0475961 | 0.0396562 | 0.0363298 | -0.0198015 |  |  | 0.81 | 2015-2023 |
| R4 | 2017 | 365 | 3.47096 | 0.0449197 | 0.0365622 | 0.0316748 | -0.00494731 |  |  | 0.81 | 2015-2023 |
| R5 | 2017 | 365 | 3.47096 | 0.0448547 | 0.0357354 | 0.0326019 | -0.011894 |  |  | 0.81 | 2015-2023 |
| R4 | 2018 | 365 | 3.47096 | 0.0613237 | 0.0465676 | 0.0487923 | -0.0384178 | -0.0388179 |  | 0.81 | 2015-2023 |
| R5 | 2018 | 365 | 3.47096 | 0.0462775 | 0.0364967 | 0.0354617 | -0.00917607 | -0.0146748 |  | 0.81 | 2015-2023 |
| R4 | 2019 | 365 | 3.47096 | 0.0532098 | 0.0430742 | 0.0395643 | 0.0363906 |  |  | 0.81 | 2015-2023 |
| R5 | 2019 | 365 | 3.47096 | 0.0503626 | 0.040463 | 0.0238798 | 0.000230613 |  |  | 0.81 | 2015-2023 |
| R4 | 2020 | 366 | 3.47096 | 0.0628445 | 0.0497566 | 0.0409105 | -0.0133495 |  |  | 0.81 | 2015-2023 |
| R5 | 2020 | 366 | 3.47096 | 0.0551493 | 0.0433272 | 0.0392233 | -0.0285659 |  |  | 0.81 | 2015-2023 |
| R4 | 2021 | 365 | 3.47096 | 0.0577407 | 0.0458681 | 0.035649 | -0.00212188 |  | -0.00755881 | 0.81 | 2015-2023 |
| R5 | 2021 | 365 | 3.47096 | 0.0558153 | 0.0453985 | 0.0394337 | -0.0317169 |  | -0.0385366 | 0.81 | 2015-2023 |
| R4 | 2022 | 365 | 3.47096 | 0.113049 | 0.103248 | 0.0781525 | 0.0254187 |  |  | 0.81 | 2015-2023 |
| R5 | 2022 | 365 | 3.47096 | 0.114361 | 0.10345 | 0.0709104 | 0.00594589 |  |  | 0.81 | 2015-2023 |
| R4 | 2023 | 365 | 3.47096 | 0.0674415 | 0.0561327 | 0.0333958 | -3.1355e-05 |  |  | 0.81 | 2015-2023 |
| R5 | 2023 | 365 | 3.47096 | 0.0624564 | 0.0530613 | 0.0338769 | -0.01335 |  |  | 0.81 | 2015-2023 |

## Result 9 — Forward-only test (3) (2026-11-21)

Setup: R3 is unchanged and all-official; R5_all and R4_all train on every earlier year from 2015. R5_3 and R5_1 train on exactly the three and one calendar years immediately before the held-out year. Window/validation: 2018-2023, strictly forward-only, all six GXX years available. All variants are rescaled to the same measured annual total on common daily support. Cold10 threshold is computed over the evaluated 2018-2023 temperatures. Metrics are fractions; per-year training membership is retained. Win counts use strict lower nrmse_all than R3, without rounding.

### summary

[CSV](tables/result-9/summary.csv)

| method | nrmse_all | nrmse_heat | nrmse_cold10 | peak_week | cold_spell_2018 | cold_spell_2021 | peak_week_mean_absolute | peak_week_min | peak_week_max | years |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R3 | 0.0966231 | 0.0768968 | 0.0532271 | 0.019426 | 0.046609 | 0.0327531 | 0.0304864 | -0.0331813 | 0.0470271 | 6 |
| R4_all | 0.0660857 | 0.0558299 | 0.0450557 | -0.00259148 | -0.0221986 | -0.00378703 | 0.0137737 | -0.023027 | 0.0248353 | 6 |
| R5_all | 0.0628822 | 0.0521903 | 0.0416287 | -0.00109949 | 0.0221588 | -0.022965 | 0.014739 | -0.0191766 | 0.0275072 | 6 |
| R5_3 | 0.0665014 | 0.0558566 | 0.0460214 | -0.0075937 | 0.0221588 | -0.0390879 | 0.0222512 | -0.0297784 | 0.0275072 | 6 |
| R5_1 | 0.0770799 | 0.0644906 | 0.054172 | 0.0314868 | 0.0257677 | 0.0222044 | 0.0384592 | -0.0209171 | 0.120409 | 6 |

### by_year

[CSV](tables/result-9/by_year.csv)

| method | training_years | year | days | cold_threshold_c | nrmse_all | nrmse_heat | nrmse_cold10 | peak_week | cold_spell_2018 | cold_spell_2021 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R3 |  | 2018 | 365 | 3.57012 | 0.0792366 | 0.0605213 | 0.0565068 | 0.0470271 | 0.046609 |  |
| R4_all | 2015,2016,2017 | 2018 | 365 | 3.57012 | 0.0602487 | 0.0482255 | 0.0486409 | -0.023027 | -0.0221986 |  |
| R5_all | 2015,2016,2017 | 2018 | 365 | 3.57012 | 0.0491137 | 0.0383758 | 0.0396486 | 0.0275072 | 0.0221588 |  |
| R5_3 | 2015,2016,2017 | 2018 | 365 | 3.57012 | 0.0491137 | 0.0383758 | 0.0396486 | 0.0275072 | 0.0221588 |  |
| R5_1 | 2017 | 2018 | 365 | 3.57012 | 0.0543526 | 0.0437727 | 0.0422547 | 0.0291442 | 0.0257677 |  |
| R3 |  | 2019 | 365 | 3.57012 | 0.0825211 | 0.0632984 | 0.0370913 | 0.0182799 |  |  |
| R4_all | 2015,2016,2017,2018 | 2019 | 365 | 3.57012 | 0.0490838 | 0.040553 | 0.0333246 | 0.0248353 |  |  |
| R5_all | 2015,2016,2017,2018 | 2019 | 365 | 3.57012 | 0.0421316 | 0.033307 | 0.0254108 | 0.0120148 |  |  |
| R5_3 | 2016,2017,2018 | 2019 | 365 | 3.57012 | 0.0425505 | 0.0346626 | 0.0271204 | 0.0164654 |  |  |
| R5_1 | 2018 | 2019 | 365 | 3.57012 | 0.0488753 | 0.0389054 | 0.0263769 | 0.0118736 |  |  |
| R3 |  | 2020 | 366 | 3.57012 | 0.0946305 | 0.0703123 | 0.0548464 | 0.0049256 |  |  |
| R4_all | 2015,2016,2017,2018,2019 | 2020 | 366 | 3.57012 | 0.0522235 | 0.0401591 | 0.0354238 | -0.00731695 |  |  |
| R5_all | 2015,2016,2017,2018,2019 | 2020 | 366 | 3.57012 | 0.0507509 | 0.0387238 | 0.0406297 | -0.0191766 |  |  |
| R5_3 | 2017,2018,2019 | 2020 | 366 | 3.57012 | 0.0513758 | 0.0387744 | 0.0416857 | -0.0156712 |  |  |
| R5_1 | 2019 | 2020 | 366 | 3.57012 | 0.0523362 | 0.0386577 | 0.0446894 | -0.0209171 |  |  |
| R3 |  | 2021 | 365 | 3.57012 | 0.0936033 | 0.0726484 | 0.0469272 | 0.0337709 |  | 0.0327531 |
| R4_all | 2015,2016,2017,2018,2019,2020 | 2021 | 365 | 3.57012 | 0.0597137 | 0.0480131 | 0.0328051 | 0.00282348 |  | -0.00378703 |
| R5_all | 2015,2016,2017,2018,2019,2020 | 2021 | 365 | 3.57012 | 0.0585507 | 0.0467424 | 0.0394165 | -0.0149888 |  | -0.022965 |
| R5_3 | 2018,2019,2020 | 2021 | 365 | 3.57012 | 0.06456 | 0.0521717 | 0.0482681 | -0.0297784 |  | -0.0390879 |
| R5_1 | 2020 | 2021 | 365 | 3.57012 | 0.0762757 | 0.0539985 | 0.0483012 | 0.0319935 |  | 0.0222044 |
| R3 |  | 2022 | 365 | 3.57012 | 0.132133 | 0.117347 | 0.0852237 | 0.0457336 |  |  |
| R4_all | 2015,2016,2017,2018,2019,2020,2021 | 2022 | 365 | 3.57012 | 0.113687 | 0.103824 | 0.0746744 | 0.00588783 |  |  |
| R5_all | 2015,2016,2017,2018,2019,2020,2021 | 2022 | 365 | 3.57012 | 0.11429 | 0.102932 | 0.0707894 | 0.00139655 |  |  |
| R5_3 | 2019,2020,2021 | 2022 | 365 | 3.57012 | 0.112151 | 0.100759 | 0.0704691 | -0.0251318 |  |  |
| R5_1 | 2021 | 2022 | 365 | 3.57012 | 0.105191 | 0.0943657 | 0.0641915 | 0.0164174 |  |  |
| R3 |  | 2023 | 365 | 3.57012 | 0.0976145 | 0.0772533 | 0.0387673 | -0.0331813 |  |  |
| R4_all | 2015,2016,2017,2018,2019,2020,2021,2022 | 2023 | 365 | 3.57012 | 0.0615581 | 0.0542049 | 0.0454655 | -0.0187516 |  |  |
| R5_all | 2015,2016,2017,2018,2019,2020,2021,2022 | 2023 | 365 | 3.57012 | 0.0624564 | 0.0530613 | 0.0338769 | -0.01335 |  |  |
| R5_3 | 2020,2021,2022 | 2023 | 365 | 3.57012 | 0.0792572 | 0.0703957 | 0.0489363 | -0.0189533 |  |  |
| R5_1 | 2022 | 2023 | 365 | 3.57012 | 0.125448 | 0.117243 | 0.099218 | 0.120409 |  |  |

### wins

[CSV](tables/result-9/wins.csv)

| method | years_better_than_R3 | years |
| --- | --- | --- |
| R4_all | 6 | 6 |
| R5_1 | 5 | 6 |
| R5_3 | 6 | 6 |
| R5_all | 6 | 6 |

## Result 10 — Publisher's own figures (4.1) (2026-11-21)

Setup: direct selection from the extracted annual-volume table, retaining source file/page. Window: 2015-2023. Validation: the publisher's figures, not independently measured model skill. MCF is dimensionless; mismatch is percent; weather-corrected volume is million m3.

### publisher_figures

[CSV](tables/result-10/publisher_figures.csv)

| year | mcf_year_mean | mismatch_pct | weather_corrected_volume_mln_m3 | source_file | source_page |
| --- | --- | --- | --- | --- | --- |
| 2015 | 0.983 | 17.2 | 12783 | Profielen-Aardgas-2019-versie-1.00-ALV-NEDU-20180704-011.1.2.zip::Jaarverslag Aardgas 2017.pdf | 1 |
| 2016 | 0.995 | 11.8 | 13186 | Profielen-Aardgas-2019-versie-1.00-ALV-NEDU-20180704-011.1.2.zip::Jaarverslag Aardgas 2017.pdf | 1 |
| 2017 | 1.005 | 11.7 | 13231 | Profielen-Aardgas-2019-versie-1.00-ALV-NEDU-20180704-011.1.2.zip::Jaarverslag Aardgas 2017.pdf | 1 |
| 2018 | 0.995 | 11.7 | 13128 | Profielen-Aardgas-2020-versie-1.00-Platform-Verbruiksprofielen-NEDU-20190703-002.1.2.zip::Jaarverslag profielen aardgas 2018.pdf | 1 |
| 2019 | 1.006 | 12.1 | 13132 | Profielen-aardgas-2021-versie-1.00-Platform-Verbruiksprofielen-NEDU-20200701-002.1.2.zip::Jaarverslag profielen aardgas 2019.pdf | 1 |
| 2020 | 0.981 | 13.2 | 12627 | Profielen-aardgas-2023-v1.00-vastgesteld.zip::Jaarverslag profielen aardgas 2021.pdf | 1 |
| 2021 | 0.98 | 12.1 | 12441 | Profielen-aardgas-2023-v1.00-vastgesteld.zip::Jaarverslag profielen aardgas 2021.pdf | 1 |
| 2022 | 0.872 | 19.4 | 10747 | Profielen-aardgas-2024-v1.00-vastgesteld.zip::Jaarverslag profielen aardgas 2022.pdf | 1 |
| 2023 | 0.891 | 16.9 | 9165 | Profielen-aardgas-2025-v1.00.zip::Jaarverslag profielen aardgas 2023.pdf | 1 |

## Result 11 — Yearly descriptive weather response (4.2) (2026-11-21)

Setup: each year's OLS value ~ 1 + h(temp_c) + h(T7) + weekend, with h(c)=max(0,15.5-c). Window: coefficient and weather years 2015-2025. Validation: descriptive, in-sample fits; these figures are not held-out model skill or causal effects. Response is the sum of the two heating coefficients. Weather-normalized annual GWh is the unweighted mean of eleven annual totals predicted using each coefficient vector on each weather year's actual calendar and weather. No annual rescaling is applied to this descriptive statistic. The first six days of 2015 lack full T7 history and are excluded, as required by the lag definition; missing days are not extrapolated.

### yearly_response

[CSV](tables/result-11/yearly_response.csv)

| year | observed_days | intercept_gwh_day | temp_response | T7_response | weekend_coefficient_gwh_day | response_gwh_day_degree | weather_normalized_annual_gwh |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2015 | 359 | 170.095 | 35.8028 | 29.5536 | -44.8676 | 65.3564 | 179035 |
| 2016 | 366 | 182.164 | 38.857 | 23.9048 | -51.6532 | 62.7618 | 178050 |
| 2017 | 365 | 183.534 | 41.8107 | 22.077 | -43.7318 | 63.8877 | 181550 |
| 2018 | 365 | 169.409 | 43.4803 | 21.423 | -38.8282 | 64.9032 | 178837 |
| 2019 | 365 | 172.087 | 36.4434 | 27.4071 | -43.5152 | 63.8505 | 177148 |
| 2020 | 366 | 172.863 | 35.105 | 27.4954 | -36.1653 | 62.6005 | 175847 |
| 2021 | 365 | 170.702 | 39.1879 | 20.8789 | -40.1597 | 60.0669 | 170111 |
| 2022 | 365 | 133.522 | 33.0255 | 22.0557 | -41.9049 | 55.0812 | 146971 |
| 2023 | 365 | 153.576 | 28.883 | 19.8936 | -45.9268 | 48.7766 | 142106 |
| 2024 | 366 | 142.104 | 30.058 | 22.3691 | -43.2305 | 52.4271 | 144971 |
| 2025 | 365 | 134.002 | 31.0875 | 18.3671 | -46.3326 | 49.4546 | 136249 |

### weather_year_totals

[CSV](tables/result-11/weather_year_totals.csv)

| coefficient_year | weather_year | predicted_annual_gwh |
| --- | --- | --- |
| 2015 | 2015 | 177599 |
| 2015 | 2016 | 191490 |
| 2015 | 2017 | 183974 |
| 2015 | 2018 | 184513 |
| 2015 | 2019 | 179515 |
| 2015 | 2020 | 169846 |
| 2015 | 2021 | 194042 |
| 2015 | 2022 | 172965 |
| 2015 | 2023 | 170985 |
| 2015 | 2024 | 167605 |
| 2015 | 2025 | 176846 |
| 2016 | 2015 | 176544 |
| 2016 | 2016 | 190140 |
| 2016 | 2017 | 182706 |
| 2016 | 2018 | 183456 |
| 2016 | 2019 | 178551 |
| 2016 | 2020 | 169256 |
| 2016 | 2021 | 192337 |
| 2016 | 2022 | 172170 |
| 2016 | 2023 | 170275 |
| 2016 | 2024 | 167138 |
| 2016 | 2025 | 175979 |
| 2017 | 2015 | 179988 |
| 2017 | 2016 | 193918 |
| 2017 | 2017 | 186253 |
| 2017 | 2018 | 187120 |
| 2017 | 2019 | 182075 |
| 2017 | 2020 | 172595 |
| 2017 | 2021 | 196025 |
| 2017 | 2022 | 175545 |
| 2017 | 2023 | 173621 |
| 2017 | 2024 | 170456 |
| 2017 | 2025 | 179451 |
| 2018 | 2015 | 177327 |
| 2018 | 2016 | 191410 |
| 2018 | 2017 | 183596 |
| 2018 | 2018 | 184521 |
| 2018 | 2019 | 179372 |
| 2018 | 2020 | 169718 |
| 2018 | 2021 | 193507 |
| 2018 | 2022 | 172726 |
| 2018 | 2023 | 170772 |
| 2018 | 2024 | 167553 |
| 2018 | 2025 | 176705 |
| 2019 | 2015 | 175698 |
| 2019 | 2016 | 189361 |
| 2019 | 2017 | 181948 |
| 2019 | 2018 | 182547 |
| 2019 | 2019 | 177629 |
| 2019 | 2020 | 168180 |
| 2019 | 2021 | 191768 |
| 2019 | 2022 | 171204 |
| 2019 | 2023 | 169271 |
| 2019 | 2024 | 166002 |
| 2019 | 2025 | 175019 |
| 2020 | 2015 | 174393 |
| 2020 | 2016 | 187816 |
| 2020 | 2017 | 180571 |
| 2020 | 2018 | 181122 |
| 2020 | 2019 | 176315 |
| 2020 | 2020 | 167058 |
| 2020 | 2021 | 190200 |
| 2020 | 2022 | 170033 |
| 2020 | 2023 | 168137 |
| 2020 | 2024 | 164918 |
| 2020 | 2025 | 173757 |
| 2021 | 2015 | 168652 |
| 2021 | 2016 | 181734 |
| 2021 | 2017 | 174535 |
| 2021 | 2018 | 175343 |
| 2021 | 2019 | 170602 |
| 2021 | 2020 | 161689 |
| 2021 | 2021 | 183723 |
| 2021 | 2022 | 164467 |
| 2021 | 2023 | 162657 |
| 2021 | 2024 | 159677 |
| 2021 | 2025 | 168136 |
| 2022 | 2015 | 145802 |
| 2022 | 2016 | 157524 |
| 2022 | 2017 | 151074 |
| 2022 | 2018 | 151674 |
| 2022 | 2019 | 147395 |
| 2022 | 2020 | 139218 |
| 2022 | 2021 | 159534 |
| 2022 | 2022 | 141818 |
| 2022 | 2023 | 140154 |
| 2022 | 2024 | 137351 |
| 2022 | 2025 | 145140 |
| 2023 | 2015 | 140891 |
| 2023 | 2016 | 151480 |
| 2023 | 2017 | 145749 |
| 2023 | 2018 | 146271 |
| 2023 | 2019 | 142490 |
| 2023 | 2020 | 135287 |
| 2023 | 2021 | 153253 |
| 2023 | 2022 | 137549 |
| 2023 | 2023 | 136075 |
| 2023 | 2024 | 133631 |
| 2023 | 2025 | 140494 |
| 2024 | 2015 | 143791 |
| 2024 | 2016 | 154997 |
| 2024 | 2017 | 148904 |
| 2024 | 2018 | 149410 |
| 2024 | 2019 | 145369 |
| 2024 | 2020 | 137610 |
| 2024 | 2021 | 156973 |
| 2024 | 2022 | 140083 |
| 2024 | 2023 | 138496 |
| 2024 | 2024 | 135822 |
| 2024 | 2025 | 143226 |
| 2025 | 2015 | 135125 |
| 2025 | 2016 | 145770 |
| 2025 | 2017 | 139902 |
| 2025 | 2018 | 140521 |
| 2025 | 2019 | 136645 |
| 2025 | 2020 | 129308 |
| 2025 | 2021 | 147491 |
| 2025 | 2022 | 131603 |
| 2025 | 2023 | 130111 |
| 2025 | 2024 | 127643 |
| 2025 | 2025 | 134618 |

## Result 12 — Hourly curve as an output (4.3) (2026-11-21)

Setup: item 1.6's LIN2 leave-one-year-out DIS daily totals, multiplied by the intraday shares of the official 0.75 G1A + 0.25 G2A hourly shape within each local 06:00-06:00 gas day. Window: 2015-2025 on the validated daily support; first six 2015 days have no full weather lags and are omitted. Spring/autumn DST gas days contain 23/25 hours. The table is file coverage only, not hourly validation. No hourly errors or peak comparisons are computed. Files: [hourly CSV](outputs/hourly_heat_NL.csv), [three required statements](outputs/hourly_heat_NL.md).

### output_coverage

[CSV](tables/result-12/output_coverage.csv)

| year | daily_totals_supplied | output_hours | first_timestamp_utc | last_timestamp_utc |
| --- | --- | --- | --- | --- |
| 2015 | 359 | 8616 | 2015-01-07T05:00:00+00:00 | 2016-01-01T04:00:00+00:00 |
| 2016 | 366 | 8784 | 2016-01-01T05:00:00+00:00 | 2017-01-01T04:00:00+00:00 |
| 2017 | 365 | 8760 | 2017-01-01T05:00:00+00:00 | 2018-01-01T04:00:00+00:00 |
| 2018 | 365 | 8760 | 2018-01-01T05:00:00+00:00 | 2019-01-01T04:00:00+00:00 |
| 2019 | 365 | 8760 | 2019-01-01T05:00:00+00:00 | 2020-01-01T04:00:00+00:00 |
| 2020 | 366 | 8784 | 2020-01-01T05:00:00+00:00 | 2021-01-01T04:00:00+00:00 |
| 2021 | 365 | 8760 | 2021-01-01T05:00:00+00:00 | 2022-01-01T04:00:00+00:00 |
| 2022 | 365 | 8760 | 2022-01-01T05:00:00+00:00 | 2023-01-01T04:00:00+00:00 |
| 2023 | 365 | 8760 | 2023-01-01T05:00:00+00:00 | 2024-01-01T04:00:00+00:00 |
| 2024 | 366 | 8784 | 2024-01-01T05:00:00+00:00 | 2025-01-01T04:00:00+00:00 |
| 2025 | 365 | 8760 | 2025-01-01T05:00:00+00:00 | 2026-01-01T04:00:00+00:00 |

## Result 13 — Result gates (9) (2026-11-21)

Gate A: percentages and percentage-point differences; PASS requires absolute difference <= 1.0 and the same sign, using unrounded values. The two HYB year counts agree exactly. The reference does not identify the share-sensitivity window: all computed windows are shown explicitly, without selecting one to improve agreement; unavailable R3 2015-2023 counterparts are blank. Closest-year full-window comparisons have no counterpart because the tie-break is unspecified. The reference R4/R5 learner was undocumented; current R4/R5 use the frozen LIN2, with training restricted to other years within each reported window. No difference was used to alter models, windows, metrics or inputs.

### gate_a

[CSV](tables/result-13/gate_a.csv)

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

### gate_b_by_year_pct

[CSV](tables/result-13/gate_b_by_year_pct.csv)

| year | R3 | R4_all | R5_1 | R5_3 | R5_all |
| --- | --- | --- | --- | --- | --- |
| 2018 | 7.92366 | 6.02487 | 5.43526 | 4.91137 | 4.91137 |
| 2019 | 8.25211 | 4.90838 | 4.88753 | 4.25505 | 4.21316 |
| 2020 | 9.46305 | 5.22235 | 5.23362 | 5.13758 | 5.07509 |
| 2021 | 9.36033 | 5.97137 | 7.62757 | 6.456 | 5.85507 |
| 2022 | 13.2133 | 11.3687 | 10.5191 | 11.2151 | 11.429 |
| 2023 | 9.76145 | 6.15581 | 12.5448 | 7.92572 | 6.24564 |

### gate_b

[CSV](tables/result-13/gate_b.csv)

| gate_b | lin2_all_wins | available_years | one_minus_three_year_mean_nrmse_pp | one_year_worse_by_more_than_1pp |
| --- | --- | --- | --- | --- |
| B1 | 6 | 6 | 1.05785 | True |

## Result 14 — Linear-model ablation (5.1) (2026-11-21)

Setup: exactly LIN0, M0-M5, then LIN2 without G1-G5, in that order; feature definitions in spec-2 section 5.1. StandardScaler then RidgeCV(logspace(-3,2,12)), trained on training years only; clip at 1e-3 and rescale to the held-out measured annual total on common support. (a) DIS, 2015-2025 leave-one-year-out. (b) 2018-2023 forward-only, all earlier years from 2015, then three prior years, then one prior year. R3 rows are copied from existing Result 9. The first six 2015 days have no full weather lags. Errors are fractions, except group deltas in percentage points. Group deltas: ladder = M_i minus M_(i-1); drop-one = LIN2_without_Gi minus M5, for each reported metric. ladder_candidate uses only (a), the two prescribed +0.003 limits, and minimum feature count. M5 predictions are asserted equal to unchanged LIN2 within absolute 1e-9 in all 29 folds. Existing defaults, methods, Results and tables are unchanged.

### ladder_loyo

[CSV](tables/result-14/ladder_loyo.csv)

| variant | features | nrmse_all | nrmse_heat | nrmse_cold10 | peak_week | cold_spell_2018 | cold_spell_2021 | peak_week_mean_absolute | peak_week_min | peak_week_max | years |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LIN0 | 7 | 0.100265 | 0.0694274 | 0.0659256 | -0.0628741 | -0.00544955 | -0.0660087 | 0.0628741 | -0.0952552 | -0.0136907 | 11 |
| M0 | 24 | 0.0757435 | 0.057021 | 0.0487238 | -0.0400596 | -0.0410578 | -0.0573972 | 0.0400596 | -0.0594235 | -0.0263085 | 11 |
| M1 | 27 | 0.0663142 | 0.0520122 | 0.0410367 | -0.00616995 | 0.0278808 | 0.00872639 | 0.0195192 | -0.0411099 | 0.0370447 | 11 |
| M2 | 33 | 0.0660418 | 0.0517749 | 0.0408966 | -0.00612266 | 0.0279658 | 0.00880575 | 0.0195275 | -0.041085 | 0.0371732 | 11 |
| M3 | 39 | 0.0648183 | 0.0517068 | 0.0401924 | -0.00745846 | 0.0266516 | 0.0118163 | 0.0204227 | -0.0423376 | 0.0353318 | 11 |
| M4 | 41 | 0.0581364 | 0.0469015 | 0.0375556 | -0.00640053 | -0.0113689 | -0.00266939 | 0.0138522 | -0.0429174 | 0.0212556 | 11 |
| M5 | 52 | 0.0567622 | 0.0465378 | 0.0369835 | -0.00795904 | -0.010517 | -0.0253426 | 0.0141629 | -0.0399368 | 0.0133779 | 11 |

### ladder_forward

[CSV](tables/result-14/ladder_forward.csv)

| variant | features | training | nrmse_all_2018 | peak_week_2018 | nrmse_all_2019 | peak_week_2019 | nrmse_all_2020 | peak_week_2020 | nrmse_all_2021 | peak_week_2021 | nrmse_all_2022 | peak_week_2022 | nrmse_all_2023 | peak_week_2023 | nrmse_all_mean | peak_week_mean |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LIN0 | 7 | all_earlier_years | 0.086667 | -0.0115966 | 0.0919959 | -0.0546263 | 0.10375 | -0.0339073 | 0.0873181 | -0.0740044 | 0.157291 | -0.0199954 | 0.0988364 | -0.0724645 | 0.10431 | -0.0444324 |
| LIN0 | 7 | 3_years_before | 0.086667 | -0.0115966 | 0.0927883 | -0.0535127 | 0.105732 | -0.0359108 | 0.0894442 | -0.0847129 | 0.160019 | -0.0363717 | 0.100776 | -0.0825672 | 0.105904 | -0.0507787 |
| LIN0 | 7 | 1_year_before | 0.0844391 | -0.0134407 | 0.0945278 | -0.05689 | 0.10199 | -0.042502 | 0.0976537 | -0.104864 | 0.155681 | -0.013885 | 0.110675 | -0.0679775 | 0.107495 | -0.0499265 |
| M0 | 24 | all_earlier_years | 0.0666096 | -0.0450029 | 0.0663126 | -0.0298319 | 0.0811097 | -0.0317423 | 0.0686885 | -0.064977 | 0.120516 | -0.0389716 | 0.0861049 | -0.031413 | 0.0815568 | -0.0403231 |
| M0 | 24 | 3_years_before | 0.0666096 | -0.0450029 | 0.0678014 | -0.0269597 | 0.0825195 | -0.0318115 | 0.0713355 | -0.0719414 | 0.122595 | -0.0612776 | 0.0970104 | -0.0242667 | 0.0846452 | -0.0435433 |
| M0 | 24 | 1_year_before | 0.0706809 | -0.033496 | 0.0718474 | -0.0330091 | 0.082353 | -0.0381579 | 0.0966399 | -0.0960656 | 0.109851 | -0.0269675 | 0.137092 | 0.0644226 | 0.0947441 | -0.0272122 |
| M1 | 27 | all_earlier_years | 0.0592497 | 0.0547681 | 0.0515533 | 0.00102618 | 0.067799 | -0.0222208 | 0.061123 | 0.00183146 | 0.121782 | 0.00115552 | 0.0765973 | -0.021282 | 0.0730174 | 0.00254641 |
| M1 | 27 | 3_years_before | 0.0592497 | 0.0547681 | 0.0515304 | 0.0041573 | 0.0691416 | -0.0220432 | 0.0650928 | -0.0132385 | 0.121592 | -0.0228352 | 0.0893377 | -0.0128039 | 0.0759907 | -0.00199924 |
| M1 | 27 | 1_year_before | 0.0643405 | 0.0601526 | 0.0586745 | 0.0028229 | 0.0667229 | -0.0241108 | 0.0824492 | 0.0657296 | 0.108593 | -0.00141857 | 0.131113 | 0.093617 | 0.0853156 | 0.0327988 |
| M2 | 33 | all_earlier_years | 0.0592176 | 0.0551662 | 0.0514585 | 0.00103588 | 0.0676822 | -0.0221899 | 0.0602126 | 0.00180614 | 0.121569 | 0.00122377 | 0.0766225 | -0.0212463 | 0.0727937 | 0.00263263 |
| M2 | 33 | 3_years_before | 0.0592176 | 0.0551662 | 0.051415 | 0.00419474 | 0.0689597 | -0.021983 | 0.0642903 | -0.0132984 | 0.121287 | -0.0225746 | 0.0898199 | -0.0128677 | 0.0758315 | -0.00189378 |
| M2 | 33 | 1_year_before | 0.0645007 | 0.0605661 | 0.0588025 | 0.00272806 | 0.0667206 | -0.0243532 | 0.0816795 | 0.0650559 | 0.108352 | -0.00043645 | 0.131087 | 0.0930818 | 0.0851903 | 0.0327737 |
| M3 | 39 | all_earlier_years | 0.0581751 | 0.0568461 | 0.0488747 | 0.00262259 | 0.063765 | -0.0333863 | 0.0612747 | 0.0051503 | 0.119612 | -0.00544296 | 0.0768102 | -0.0201856 | 0.0714186 | 0.000934043 |
| M3 | 39 | 3_years_before | 0.0581751 | 0.0568461 | 0.0487236 | 0.00583754 | 0.0644529 | -0.0322876 | 0.0659182 | -0.00898533 | 0.119727 | -0.0304147 | 0.090778 | -0.0114839 | 0.0746291 | -0.00341463 |
| M3 | 39 | 1_year_before | 0.0620769 | 0.0565698 | 0.0567377 | 0.00203938 | 0.063751 | -0.027693 | 0.0856843 | 0.0772645 | 0.107287 | -0.00333666 | 0.133397 | 0.0998458 | 0.0848224 | 0.034115 |
| M4 | 41 | all_earlier_years | 0.0472372 | 0.0142856 | 0.0420829 | 0.00786483 | 0.0521371 | -0.0144414 | 0.0610838 | -0.0058627 | 0.116537 | 0.00957447 | 0.064976 | -0.00874557 | 0.064009 | 0.000445862 |
| M4 | 41 | 3_years_before | 0.0472372 | 0.0142856 | 0.0423046 | 0.0145165 | 0.0529948 | -0.0131982 | 0.0666176 | -0.0138128 | 0.115169 | -0.0183494 | 0.0783216 | -0.000227729 | 0.0671075 | -0.00279769 |
| M4 | 41 | 1_year_before | 0.0528379 | 0.0153245 | 0.0480195 | 0.0174927 | 0.0544051 | -0.0126416 | 0.0797051 | 0.021307 | 0.109602 | 0.0194583 | 0.127974 | 0.108692 | 0.0787572 | 0.0282721 |
| M5 | 52 | all_earlier_years | 0.0491137 | 0.0275072 | 0.0421316 | 0.0120148 | 0.0507509 | -0.0191766 | 0.0585507 | -0.0149888 | 0.11429 | 0.00139655 | 0.0624564 | -0.01335 | 0.0628822 | -0.00109949 |
| M5 | 52 | 3_years_before | 0.0491137 | 0.0275072 | 0.0425505 | 0.0164654 | 0.0513758 | -0.0156712 | 0.06456 | -0.0297784 | 0.112151 | -0.0251318 | 0.0792572 | -0.0189533 | 0.0665014 | -0.0075937 |
| M5 | 52 | 1_year_before | 0.0543526 | 0.0291442 | 0.0488753 | 0.0118736 | 0.0523362 | -0.0209171 | 0.0762757 | 0.0319935 | 0.105191 | 0.0164174 | 0.125448 | 0.120409 | 0.0770799 | 0.0314868 |
| R3 |  | official | 0.0792366 | 0.0470271 | 0.0825211 | 0.0182799 | 0.0946305 | 0.0049256 | 0.0936033 | 0.0337709 | 0.132133 | 0.0457336 | 0.0976145 | -0.0331813 | 0.0966231 | 0.019426 |

### drop_one_loyo

[CSV](tables/result-14/drop_one_loyo.csv)

| variant | features | nrmse_all | nrmse_heat | nrmse_cold10 | peak_week | cold_spell_2018 | cold_spell_2021 | peak_week_mean_absolute | peak_week_min | peak_week_max | years |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LIN2_without_G1 | 49 | 0.0594427 | 0.0480078 | 0.0396853 | -0.0183567 | -0.0384986 | -0.0460415 | 0.0208714 | -0.0447122 | 0.00862413 | 11 |
| LIN2_without_G2 | 46 | 0.0571931 | 0.0468756 | 0.0372428 | -0.00794329 | -0.00997211 | -0.0250324 | 0.0141214 | -0.0400618 | 0.0132831 | 11 |
| LIN2_without_G3 | 46 | 0.0572587 | 0.0464704 | 0.0369082 | -0.00768272 | -0.0105481 | -0.0277168 | 0.0129479 | -0.033523 | 0.0108266 | 11 |
| LIN2_without_G4 | 50 | 0.0636691 | 0.0509133 | 0.0406389 | -0.00926821 | 0.00639659 | -0.0290143 | 0.0177452 | -0.0376108 | 0.0136043 | 11 |
| LIN2_without_G5 | 41 | 0.0581364 | 0.0469015 | 0.0375556 | -0.00640053 | -0.0113689 | -0.00266939 | 0.0138522 | -0.0429174 | 0.0212556 | 11 |

### drop_one_forward

[CSV](tables/result-14/drop_one_forward.csv)

| variant | features | training | nrmse_all_2018 | peak_week_2018 | nrmse_all_2019 | peak_week_2019 | nrmse_all_2020 | peak_week_2020 | nrmse_all_2021 | peak_week_2021 | nrmse_all_2022 | peak_week_2022 | nrmse_all_2023 | peak_week_2023 | nrmse_all_mean | peak_week_mean |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LIN2_without_G1 | 49 | all_earlier_years | 0.053494 | -0.0285465 | 0.0453282 | 0.00716861 | 0.0541206 | -0.0210971 | 0.0630097 | -0.0356614 | 0.113899 | -0.0218115 | 0.062462 | -0.0143325 | 0.0653855 | -0.0190467 |
| LIN2_without_G1 | 49 | 3_years_before | 0.053494 | -0.0285465 | 0.0453429 | 0.0118092 | 0.0548244 | -0.0150099 | 0.0680777 | -0.0465528 | 0.112237 | -0.038933 | 0.0802016 | -0.0226717 | 0.0690297 | -0.0233174 |
| LIN2_without_G1 | 49 | 1_year_before | 0.0578439 | -0.0255327 | 0.0503788 | -0.00878024 | 0.0567033 | -0.0214791 | 0.0816605 | -0.0376052 | 0.0995127 | -0.0133288 | 0.123756 | 0.0938918 | 0.0783093 | -0.00213906 |
| LIN2_without_G2 | 46 | all_earlier_years | 0.0497313 | 0.0274257 | 0.0424663 | 0.0120084 | 0.0513869 | -0.0194074 | 0.0593237 | -0.0146812 | 0.114689 | 0.00155557 | 0.0627098 | -0.0133966 | 0.0633844 | -0.00108259 |
| LIN2_without_G2 | 46 | 3_years_before | 0.0497313 | 0.0274257 | 0.0428011 | 0.0163523 | 0.0518218 | -0.0159701 | 0.0652935 | -0.0298297 | 0.112612 | -0.0243792 | 0.078875 | -0.0186082 | 0.0668558 | -0.00750153 |
| LIN2_without_G2 | 46 | 1_year_before | 0.0551398 | 0.0300442 | 0.0487743 | 0.0101705 | 0.0522281 | -0.0208016 | 0.077 | 0.0350599 | 0.106386 | 0.0180511 | 0.12579 | 0.122396 | 0.0775531 | 0.0324868 |
| LIN2_without_G3 | 46 | all_earlier_years | 0.0496568 | 0.0259405 | 0.0424424 | 0.00886733 | 0.051975 | -0.0145852 | 0.0577621 | -0.0160936 | 0.116125 | 0.0033732 | 0.0621318 | -0.0146084 | 0.0633488 | -0.00118437 |
| LIN2_without_G3 | 46 | 3_years_before | 0.0496568 | 0.0259405 | 0.0426059 | 0.0110645 | 0.0525507 | -0.0124954 | 0.0625719 | -0.0307808 | 0.113524 | -0.0242639 | 0.0766154 | -0.0204324 | 0.066254 | -0.0084946 |
| LIN2_without_G3 | 46 | 1_year_before | 0.0581714 | 0.0323544 | 0.0483405 | 0.00736812 | 0.0531632 | -0.0189392 | 0.072585 | 0.0177919 | 0.105628 | 0.0137719 | 0.124974 | 0.127239 | 0.0771436 | 0.0299309 |
| LIN2_without_G4 | 50 | all_earlier_years | 0.0572657 | 0.0484821 | 0.0492887 | 0.00811548 | 0.060774 | -0.0297862 | 0.0651556 | -0.0199622 | 0.116241 | 0.000810423 | 0.0717073 | -0.0186955 | 0.070072 | -0.00183931 |
| LIN2_without_G4 | 50 | 3_years_before | 0.0572657 | 0.0484821 | 0.0492076 | 0.0110144 | 0.0619486 | -0.0258267 | 0.0706505 | -0.0422726 | 0.114395 | -0.0255811 | 0.0879896 | -0.0222383 | 0.0735762 | -0.00940371 |
| LIN2_without_G4 | 50 | 1_year_before | 0.0599135 | 0.0545352 | 0.0611652 | -0.000504312 | 0.0635105 | -0.0298548 | 0.0886932 | 0.0709149 | 0.10454 | -0.000291132 | 0.129014 | 0.11463 | 0.0844728 | 0.0349049 |
| LIN2_without_G5 | 41 | all_earlier_years | 0.0472372 | 0.0142856 | 0.0420829 | 0.00786483 | 0.0521371 | -0.0144414 | 0.0610838 | -0.0058627 | 0.116537 | 0.00957447 | 0.064976 | -0.00874557 | 0.064009 | 0.000445862 |
| LIN2_without_G5 | 41 | 3_years_before | 0.0472372 | 0.0142856 | 0.0423046 | 0.0145165 | 0.0529948 | -0.0131982 | 0.0666176 | -0.0138128 | 0.115169 | -0.0183494 | 0.0783216 | -0.000227729 | 0.0671075 | -0.00279769 |
| LIN2_without_G5 | 41 | 1_year_before | 0.0528379 | 0.0153245 | 0.0480195 | 0.0174927 | 0.0544051 | -0.0126416 | 0.0797051 | 0.021307 | 0.109602 | 0.0194583 | 0.127974 | 0.108692 | 0.0787572 | 0.0282721 |
| R3 |  | official | 0.0792366 | 0.0470271 | 0.0825211 | 0.0182799 | 0.0946305 | 0.0049256 | 0.0936033 | 0.0337709 | 0.132133 | 0.0457336 | 0.0976145 | -0.0331813 | 0.0966231 | 0.019426 |

### ladder_candidate

[CSV](tables/result-14/ladder_candidate.csv)

| ladder_candidate | features | nrmse_all | nrmse_all_limit | nrmse_cold10 | nrmse_cold10_limit |
| --- | --- | --- | --- | --- | --- |
| M4 | 41 | 0.0581364 | 0.0597622 | 0.0375556 | 0.0399835 |

### group_contributions

[CSV](tables/result-14/group_contributions.csv)

| group | ladder_nrmse_all_pp | drop_one_nrmse_all_pp | ladder_nrmse_heat_pp | drop_one_nrmse_heat_pp | ladder_nrmse_cold10_pp | drop_one_nrmse_cold10_pp | ladder_peak_week_pp | drop_one_peak_week_pp | ladder_cold_spell_2018_pp | drop_one_cold_spell_2018_pp | ladder_cold_spell_2021_pp | drop_one_cold_spell_2021_pp | ladder_peak_week_mean_absolute_pp | drop_one_peak_week_mean_absolute_pp | ladder_peak_week_min_pp | drop_one_peak_week_min_pp | ladder_peak_week_max_pp | drop_one_peak_week_max_pp |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| G1 | -0.94293 | 0.268049 | -0.500879 | 0.147 | -0.768709 | 0.270182 | 3.38897 | -1.03976 | 6.89386 | -2.79815 | 6.61236 | -2.0699 | -2.05404 | 0.670847 | 1.83137 | -0.477547 | 6.33531 | -0.47538 |
| G2 | -0.0272332 | 0.0430963 | -0.0237322 | 0.0337776 | -0.0140096 | 0.0259332 | 0.00472886 | 0.0015755 | 0.00849772 | 0.0544906 | 0.00793588 | 0.0310125 | 0.000825803 | -0.00414412 | 0.00249115 | -0.0125096 | 0.0128502 | -0.00948644 |
| G3 | -0.122354 | 0.0496493 | -0.00681146 | -0.00674191 | -0.0704236 | -0.00753335 | -0.13358 | 0.0276322 | -0.131416 | -0.00310646 | 0.301059 | -0.237425 | 0.0895247 | -0.121501 | -0.125264 | 0.641377 | -0.184133 | -0.255134 |
| G4 | -0.668187 | 0.690694 | -0.480523 | 0.437544 | -0.263678 | 0.365537 | 0.105793 | -0.130917 | -3.80205 | 1.69136 | -1.44857 | -0.367179 | -0.657054 | 0.35823 | -0.0579839 | 0.232598 | -1.40763 | 0.0226419 |
| G5 | -0.137428 | 0.137428 | -0.0363703 | 0.0363703 | -0.0572124 | 0.0572124 | -0.155851 | 0.155851 | 0.0851865 | -0.0851865 | -2.26732 | 2.26732 | 0.0310685 | -0.0310685 | 0.298068 | -0.298068 | -0.787764 | 0.787764 |

### loyo_by_year

[CSV](tables/result-14/loyo_by_year.csv)

| variant | features | training_years | year | days | cold_threshold_c | nrmse_all | nrmse_heat | nrmse_cold10 | peak_week | cold_spell_2018 | cold_spell_2021 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LIN0 | 7 | 2016,2017,2018,2019,2020,2021,2022,2023,2024,2025 | 2015 | 359 | 3.47102 | 0.0936308 | 0.0642926 | 0.0723696 | -0.0891986 |  |  |
| LIN0 | 7 | 2015,2017,2018,2019,2020,2021,2022,2023,2024,2025 | 2016 | 366 | 3.47102 | 0.0852521 | 0.0575733 | 0.0595829 | -0.0772615 |  |  |
| LIN0 | 7 | 2015,2016,2018,2019,2020,2021,2022,2023,2024,2025 | 2017 | 365 | 3.47102 | 0.0887433 | 0.059489 | 0.0657234 | -0.0748474 |  |  |
| LIN0 | 7 | 2015,2016,2017,2019,2020,2021,2022,2023,2024,2025 | 2018 | 365 | 3.47102 | 0.0840356 | 0.0539594 | 0.0467777 | -0.0136907 | -0.00544955 |  |
| LIN0 | 7 | 2015,2016,2017,2018,2020,2021,2022,2023,2024,2025 | 2019 | 365 | 3.47102 | 0.092057 | 0.0565617 | 0.0626314 | -0.06143 |  |  |
| LIN0 | 7 | 2015,2016,2017,2018,2019,2021,2022,2023,2024,2025 | 2020 | 366 | 3.47102 | 0.105227 | 0.0629807 | 0.0669035 | -0.036831 |  |  |
| LIN0 | 7 | 2015,2016,2017,2018,2019,2020,2022,2023,2024,2025 | 2021 | 365 | 3.47102 | 0.0861016 | 0.0658555 | 0.0612136 | -0.0710826 |  | -0.0660087 |
| LIN0 | 7 | 2015,2016,2017,2018,2019,2020,2021,2023,2024,2025 | 2022 | 365 | 3.47102 | 0.15816 | 0.130839 | 0.0823009 | -0.0168612 |  |  |
| LIN0 | 7 | 2015,2016,2017,2018,2019,2020,2021,2022,2024,2025 | 2023 | 365 | 3.47102 | 0.097534 | 0.0620661 | 0.0572669 | -0.0705448 |  |  |
| LIN0 | 7 | 2015,2016,2017,2018,2019,2020,2021,2022,2023,2025 | 2024 | 366 | 3.47102 | 0.102614 | 0.0715931 | 0.0801276 | -0.0846123 |  |  |
| LIN0 | 7 | 2015,2016,2017,2018,2019,2020,2021,2022,2023,2024 | 2025 | 365 | 3.47102 | 0.109559 | 0.0784912 | 0.070284 | -0.0952552 |  |  |
| M0 | 24 | 2016,2017,2018,2019,2020,2021,2022,2023,2024,2025 | 2015 | 359 | 3.47102 | 0.0630838 | 0.0431916 | 0.0325874 | -0.0296922 |  |  |
| M0 | 24 | 2015,2017,2018,2019,2020,2021,2022,2023,2024,2025 | 2016 | 366 | 3.47102 | 0.0650211 | 0.0498187 | 0.0495066 | -0.0323037 |  |  |
| M0 | 24 | 2015,2016,2018,2019,2020,2021,2022,2023,2024,2025 | 2017 | 365 | 3.47102 | 0.0627351 | 0.0475129 | 0.0444775 | -0.0347318 |  |  |
| M0 | 24 | 2015,2016,2017,2019,2020,2021,2022,2023,2024,2025 | 2018 | 365 | 3.47102 | 0.0661214 | 0.049343 | 0.052612 | -0.0471365 | -0.0410578 |  |
| M0 | 24 | 2015,2016,2017,2018,2020,2021,2022,2023,2024,2025 | 2019 | 365 | 3.47102 | 0.0678458 | 0.0496633 | 0.0351479 | -0.0273111 |  |  |
| M0 | 24 | 2015,2016,2017,2018,2019,2021,2022,2023,2024,2025 | 2020 | 366 | 3.47102 | 0.0840156 | 0.0523646 | 0.0457402 | -0.0399106 |  |  |
| M0 | 24 | 2015,2016,2017,2018,2019,2020,2022,2023,2024,2025 | 2021 | 365 | 3.47102 | 0.0644301 | 0.0537564 | 0.0482847 | -0.0594235 |  | -0.0573972 |
| M0 | 24 | 2015,2016,2017,2018,2019,2020,2021,2023,2024,2025 | 2022 | 365 | 3.47102 | 0.119466 | 0.101228 | 0.0704195 | -0.0337097 |  |  |
| M0 | 24 | 2015,2016,2017,2018,2019,2020,2021,2022,2024,2025 | 2023 | 365 | 3.47102 | 0.0846402 | 0.0675169 | 0.0558629 | -0.0263085 |  |  |
| M0 | 24 | 2015,2016,2017,2018,2019,2020,2021,2022,2023,2025 | 2024 | 366 | 3.47102 | 0.0769446 | 0.0549774 | 0.0565986 | -0.0549973 |  |  |
| M0 | 24 | 2015,2016,2017,2018,2019,2020,2021,2022,2023,2024 | 2025 | 365 | 3.47102 | 0.0788746 | 0.0578583 | 0.0447247 | -0.0551307 |  |  |
| M1 | 27 | 2016,2017,2018,2019,2020,2021,2022,2023,2024,2025 | 2015 | 359 | 3.47102 | 0.0568187 | 0.0404298 | 0.028397 | -0.00882292 |  |  |
| M1 | 27 | 2015,2017,2018,2019,2020,2021,2022,2023,2024,2025 | 2016 | 366 | 3.47102 | 0.0562298 | 0.0438994 | 0.0399132 | -0.00848964 |  |  |
| M1 | 27 | 2015,2016,2018,2019,2020,2021,2022,2023,2024,2025 | 2017 | 365 | 3.47102 | 0.0530214 | 0.0403943 | 0.0340359 | -0.000547342 |  |  |
| M1 | 27 | 2015,2016,2017,2019,2020,2021,2022,2023,2024,2025 | 2018 | 365 | 3.47102 | 0.0589906 | 0.0457918 | 0.0482846 | 0.0370447 | 0.0278808 |  |
| M1 | 27 | 2015,2016,2017,2018,2020,2021,2022,2023,2024,2025 | 2019 | 365 | 3.47102 | 0.0554592 | 0.042667 | 0.0250254 | 0.00452831 |  |  |
| M1 | 27 | 2015,2016,2017,2018,2019,2021,2022,2023,2024,2025 | 2020 | 366 | 3.47102 | 0.0708988 | 0.0494964 | 0.0469223 | -0.0318346 |  |  |
| M1 | 27 | 2015,2016,2017,2018,2019,2020,2022,2023,2024,2025 | 2021 | 365 | 3.47102 | 0.0559323 | 0.0451321 | 0.0354471 | 0.0159315 |  | 0.00872639 |
| M1 | 27 | 2015,2016,2017,2018,2019,2020,2021,2023,2024,2025 | 2022 | 365 | 3.47102 | 0.1212 | 0.106452 | 0.0700549 | 0.0159166 |  |  |
| M1 | 27 | 2015,2016,2017,2018,2019,2020,2021,2022,2024,2025 | 2023 | 365 | 3.47102 | 0.0740488 | 0.0611471 | 0.0487937 | -0.0149152 |  |  |
| M1 | 27 | 2015,2016,2017,2018,2019,2020,2021,2022,2023,2025 | 2024 | 366 | 3.47102 | 0.0599145 | 0.0452685 | 0.0384705 | -0.035571 |  |  |
| M1 | 27 | 2015,2016,2017,2018,2019,2020,2021,2022,2023,2024 | 2025 | 365 | 3.47102 | 0.0669415 | 0.0514563 | 0.0360597 | -0.0411099 |  |  |
| M2 | 33 | 2016,2017,2018,2019,2020,2021,2022,2023,2024,2025 | 2015 | 359 | 3.47102 | 0.0564357 | 0.040058 | 0.0278489 | -0.00881065 |  |  |
| M2 | 33 | 2015,2017,2018,2019,2020,2021,2022,2023,2024,2025 | 2016 | 366 | 3.47102 | 0.055846 | 0.0436858 | 0.0403478 | -0.00845915 |  |  |
| M2 | 33 | 2015,2016,2018,2019,2020,2021,2022,2023,2024,2025 | 2017 | 365 | 3.47102 | 0.0528709 | 0.0403422 | 0.0345218 | -0.000538046 |  |  |
| M2 | 33 | 2015,2016,2017,2019,2020,2021,2022,2023,2024,2025 | 2018 | 365 | 3.47102 | 0.0589502 | 0.0458635 | 0.0482547 | 0.0371732 | 0.0279658 |  |
| M2 | 33 | 2015,2016,2017,2018,2020,2021,2022,2023,2024,2025 | 2019 | 365 | 3.47102 | 0.0554096 | 0.0425701 | 0.0248058 | 0.00455168 |  |  |
| M2 | 33 | 2015,2016,2017,2018,2019,2021,2022,2023,2024,2025 | 2020 | 366 | 3.47102 | 0.0706885 | 0.0493781 | 0.0467324 | -0.031798 |  |  |
| M2 | 33 | 2015,2016,2017,2018,2019,2020,2022,2023,2024,2025 | 2021 | 365 | 3.47102 | 0.0549135 | 0.044162 | 0.0347045 | 0.0161091 |  | 0.00880575 |
| M2 | 33 | 2015,2016,2017,2018,2019,2020,2021,2023,2024,2025 | 2022 | 365 | 3.47102 | 0.121027 | 0.10632 | 0.0698721 | 0.0158927 |  |  |
| M2 | 33 | 2015,2016,2017,2018,2019,2020,2021,2022,2024,2025 | 2023 | 365 | 3.47102 | 0.0740015 | 0.0609425 | 0.0486375 | -0.0148778 |  |  |
| M2 | 33 | 2015,2016,2017,2018,2019,2020,2021,2022,2023,2025 | 2024 | 366 | 3.47102 | 0.0592583 | 0.0448064 | 0.0378336 | -0.0355073 |  |  |
| M2 | 33 | 2015,2016,2017,2018,2019,2020,2021,2022,2023,2024 | 2025 | 365 | 3.47102 | 0.0670595 | 0.0513952 | 0.0363041 | -0.041085 |  |  |
| M3 | 39 | 2016,2017,2018,2019,2020,2021,2022,2023,2024,2025 | 2015 | 359 | 3.47102 | 0.0554569 | 0.0421105 | 0.0272004 | -0.00675936 |  |  |
| M3 | 39 | 2015,2017,2018,2019,2020,2021,2022,2023,2024,2025 | 2016 | 366 | 3.47102 | 0.0530296 | 0.0421471 | 0.0372103 | -0.00641843 |  |  |
| M3 | 39 | 2015,2016,2018,2019,2020,2021,2022,2023,2024,2025 | 2017 | 365 | 3.47102 | 0.0506193 | 0.0389823 | 0.0350276 | 0.000601199 |  |  |
| M3 | 39 | 2015,2016,2017,2019,2020,2021,2022,2023,2024,2025 | 2018 | 365 | 3.47102 | 0.0572048 | 0.0454256 | 0.0461657 | 0.0353318 | 0.0266516 |  |
| M3 | 39 | 2015,2016,2017,2018,2020,2021,2022,2023,2024,2025 | 2019 | 365 | 3.47102 | 0.0532879 | 0.0418838 | 0.0244567 | 0.00590514 |  |  |
| M3 | 39 | 2015,2016,2017,2018,2019,2021,2022,2023,2024,2025 | 2020 | 366 | 3.47102 | 0.0668363 | 0.0474115 | 0.044241 | -0.0421967 |  |  |
| M3 | 39 | 2015,2016,2017,2018,2019,2020,2022,2023,2024,2025 | 2021 | 365 | 3.47102 | 0.0561219 | 0.0453288 | 0.0343446 | 0.0196693 |  | 0.0118163 |
| M3 | 39 | 2015,2016,2017,2018,2019,2020,2021,2023,2024,2025 | 2022 | 365 | 3.47102 | 0.118982 | 0.104945 | 0.0669096 | 0.00979605 |  |  |
| M3 | 39 | 2015,2016,2017,2018,2019,2020,2021,2022,2024,2025 | 2023 | 365 | 3.47102 | 0.0743406 | 0.0623346 | 0.0493032 | -0.0146501 |  |  |
| M3 | 39 | 2015,2016,2017,2018,2019,2020,2021,2022,2023,2025 | 2024 | 366 | 3.47102 | 0.060692 | 0.0481588 | 0.040809 | -0.0409844 |  |  |
| M3 | 39 | 2015,2016,2017,2018,2019,2020,2021,2022,2023,2024 | 2025 | 365 | 3.47102 | 0.0664305 | 0.0500461 | 0.0364485 | -0.0423376 |  |  |
| M4 | 41 | 2016,2017,2018,2019,2020,2021,2022,2023,2024,2025 | 2015 | 359 | 3.47102 | 0.0462978 | 0.035034 | 0.0238222 | 0.0052066 |  |  |
| M4 | 41 | 2015,2017,2018,2019,2020,2021,2022,2023,2024,2025 | 2016 | 366 | 3.47102 | 0.0461726 | 0.0378148 | 0.0325197 | -0.0072732 |  |  |
| M4 | 41 | 2015,2016,2018,2019,2020,2021,2022,2023,2024,2025 | 2017 | 365 | 3.47102 | 0.0435738 | 0.0350293 | 0.0315295 | -0.00365917 |  |  |
| M4 | 41 | 2015,2016,2017,2019,2020,2021,2022,2023,2024,2025 | 2018 | 365 | 3.47102 | 0.0498827 | 0.0392897 | 0.0382081 | -0.00541439 | -0.0113689 |  |
| M4 | 41 | 2015,2016,2017,2018,2020,2021,2022,2023,2024,2025 | 2019 | 365 | 3.47102 | 0.0472109 | 0.0377342 | 0.0257146 | 0.00909267 |  |  |
| M4 | 41 | 2015,2016,2017,2018,2019,2021,2022,2023,2024,2025 | 2020 | 366 | 3.47102 | 0.0563205 | 0.0435216 | 0.0409556 | -0.0259018 |  |  |
| M4 | 41 | 2015,2016,2017,2018,2019,2020,2022,2023,2024,2025 | 2021 | 365 | 3.47102 | 0.0564241 | 0.0428773 | 0.0396053 | 0.00542935 |  | -0.00266939 |
| M4 | 41 | 2015,2016,2017,2018,2019,2020,2021,2023,2024,2025 | 2022 | 365 | 3.47102 | 0.115727 | 0.102608 | 0.075117 | 0.0212556 |  |  |
| M4 | 41 | 2015,2016,2017,2018,2019,2020,2021,2022,2024,2025 | 2023 | 365 | 3.47102 | 0.0620803 | 0.0524484 | 0.0346259 | -0.00267389 |  |  |
| M4 | 41 | 2015,2016,2017,2018,2019,2020,2021,2022,2023,2025 | 2024 | 366 | 3.47102 | 0.0579162 | 0.0449505 | 0.0397018 | -0.0429174 |  |  |
| M4 | 41 | 2015,2016,2017,2018,2019,2020,2021,2022,2023,2024 | 2025 | 365 | 3.47102 | 0.0578953 | 0.0446096 | 0.0313123 | -0.0235501 |  |  |
| M5 | 52 | 2016,2017,2018,2019,2020,2021,2022,2023,2024,2025 | 2015 | 359 | 3.47102 | 0.045223 | 0.0349612 | 0.0231969 | 0.00979633 |  |  |
| M5 | 52 | 2015,2017,2018,2019,2020,2021,2022,2023,2024,2025 | 2016 | 366 | 3.47102 | 0.0460979 | 0.0382724 | 0.0349951 | -0.00981581 |  |  |
| M5 | 52 | 2015,2016,2018,2019,2020,2021,2022,2023,2024,2025 | 2017 | 365 | 3.47102 | 0.0435754 | 0.0349078 | 0.0326365 | 0.00330255 |  |  |
| M5 | 52 | 2015,2016,2017,2019,2020,2021,2022,2023,2024,2025 | 2018 | 365 | 3.47102 | 0.0465608 | 0.0366269 | 0.0356276 | -0.00445435 | -0.010517 |  |
| M5 | 52 | 2015,2016,2017,2018,2020,2021,2022,2023,2024,2025 | 2019 | 365 | 3.47102 | 0.0489463 | 0.0390326 | 0.0247458 | 0.0133779 |  |  |
| M5 | 52 | 2015,2016,2017,2018,2019,2021,2022,2023,2024,2025 | 2020 | 366 | 3.47102 | 0.05484 | 0.0434398 | 0.0425343 | -0.0270305 |  |  |
| M5 | 52 | 2015,2016,2017,2018,2019,2020,2022,2023,2024,2025 | 2021 | 365 | 3.47102 | 0.0545824 | 0.043141 | 0.0372612 | -0.0181396 |  | -0.0253426 |
| M5 | 52 | 2015,2016,2017,2018,2019,2020,2021,2023,2024,2025 | 2022 | 365 | 3.47102 | 0.112647 | 0.101692 | 0.0697632 | 0.00764434 |  |  |
| M5 | 52 | 2015,2016,2017,2018,2019,2020,2021,2022,2024,2025 | 2023 | 365 | 3.47102 | 0.0583607 | 0.0498568 | 0.032516 | -0.00381491 |  |  |
| M5 | 52 | 2015,2016,2017,2018,2019,2020,2021,2022,2023,2025 | 2024 | 366 | 3.47102 | 0.0565115 | 0.044843 | 0.0390598 | -0.0399368 |  |  |
| M5 | 52 | 2015,2016,2017,2018,2019,2020,2021,2022,2023,2024 | 2025 | 365 | 3.47102 | 0.0570386 | 0.0451426 | 0.0344822 | -0.0184786 |  |  |
| LIN2_without_G1 | 49 | 2016,2017,2018,2019,2020,2021,2022,2023,2024,2025 | 2015 | 359 | 3.47102 | 0.0503938 | 0.0404703 | 0.0232882 | 0.00862413 |  |  |
| LIN2_without_G1 | 49 | 2015,2017,2018,2019,2020,2021,2022,2023,2024,2025 | 2016 | 366 | 3.47102 | 0.0492056 | 0.0407013 | 0.0402832 | -0.0140364 |  |  |
| LIN2_without_G1 | 49 | 2015,2016,2018,2019,2020,2021,2022,2023,2024,2025 | 2017 | 365 | 3.47102 | 0.0444984 | 0.034549 | 0.0324488 | -0.00622332 |  |  |
| LIN2_without_G1 | 49 | 2015,2016,2017,2019,2020,2021,2022,2023,2024,2025 | 2018 | 365 | 3.47102 | 0.0532088 | 0.0418077 | 0.0437817 | -0.0419203 | -0.0384986 |  |
| LIN2_without_G1 | 49 | 2015,2016,2017,2018,2020,2021,2022,2023,2024,2025 | 2019 | 365 | 3.47102 | 0.0512026 | 0.0387827 | 0.0244651 | 0.00520675 |  |  |
| LIN2_without_G1 | 49 | 2015,2016,2017,2018,2019,2021,2022,2023,2024,2025 | 2020 | 366 | 3.47102 | 0.0570428 | 0.0447583 | 0.0426219 | -0.0263428 |  |  |
| LIN2_without_G1 | 49 | 2015,2016,2017,2018,2019,2020,2022,2023,2024,2025 | 2021 | 365 | 3.47102 | 0.0600491 | 0.0458703 | 0.0444894 | -0.0447122 |  | -0.0460415 |
| LIN2_without_G1 | 49 | 2015,2016,2017,2018,2019,2020,2021,2023,2024,2025 | 2022 | 365 | 3.47102 | 0.111537 | 0.100158 | 0.0683508 | -0.0175189 |  |  |
| LIN2_without_G1 | 49 | 2015,2016,2017,2018,2019,2020,2021,2022,2024,2025 | 2023 | 365 | 3.47102 | 0.058442 | 0.0494054 | 0.0369282 | -0.00417457 |  |  |
| LIN2_without_G1 | 49 | 2015,2016,2017,2018,2019,2020,2021,2022,2023,2025 | 2024 | 366 | 3.47102 | 0.0580298 | 0.0446713 | 0.043924 | -0.039144 |  |  |
| LIN2_without_G1 | 49 | 2015,2016,2017,2018,2019,2020,2021,2022,2023,2024 | 2025 | 365 | 3.47102 | 0.0602597 | 0.046912 | 0.0359573 | -0.0216815 |  |  |
| LIN2_without_G2 | 46 | 2016,2017,2018,2019,2020,2021,2022,2023,2024,2025 | 2015 | 359 | 3.47102 | 0.0457735 | 0.0352307 | 0.0232873 | 0.00953939 |  |  |
| LIN2_without_G2 | 46 | 2015,2017,2018,2019,2020,2021,2022,2023,2024,2025 | 2016 | 366 | 3.47102 | 0.0468713 | 0.0388376 | 0.035098 | -0.00988485 |  |  |
| LIN2_without_G2 | 46 | 2015,2016,2018,2019,2020,2021,2022,2023,2024,2025 | 2017 | 365 | 3.47102 | 0.0435487 | 0.0346609 | 0.0315882 | 0.00359132 |  |  |
| LIN2_without_G2 | 46 | 2015,2016,2017,2019,2020,2021,2022,2023,2024,2025 | 2018 | 365 | 3.47102 | 0.0470284 | 0.0369156 | 0.0362471 | -0.00384394 | -0.00997211 |  |
| LIN2_without_G2 | 46 | 2015,2016,2017,2018,2020,2021,2022,2023,2024,2025 | 2019 | 365 | 3.47102 | 0.0490806 | 0.0391689 | 0.0250331 | 0.0132831 |  |  |
| LIN2_without_G2 | 46 | 2015,2016,2017,2018,2019,2021,2022,2023,2024,2025 | 2020 | 366 | 3.47102 | 0.0554899 | 0.043782 | 0.0430031 | -0.0272595 |  |  |
| LIN2_without_G2 | 46 | 2015,2016,2017,2018,2019,2020,2022,2023,2024,2025 | 2021 | 365 | 3.47102 | 0.055352 | 0.0439659 | 0.0377226 | -0.0178856 |  | -0.0250324 |
| LIN2_without_G2 | 46 | 2015,2016,2017,2018,2019,2020,2021,2023,2024,2025 | 2022 | 365 | 3.47102 | 0.112976 | 0.101929 | 0.0702086 | 0.0075661 |  |  |
| LIN2_without_G2 | 46 | 2015,2016,2017,2018,2019,2020,2021,2022,2024,2025 | 2023 | 365 | 3.47102 | 0.0587438 | 0.0503788 | 0.0331331 | -0.00391559 |  |  |
| LIN2_without_G2 | 46 | 2015,2016,2017,2018,2019,2020,2021,2022,2023,2025 | 2024 | 366 | 3.47102 | 0.0571254 | 0.0453371 | 0.040013 | -0.0400618 |  |  |
| LIN2_without_G2 | 46 | 2015,2016,2017,2018,2019,2020,2021,2022,2023,2024 | 2025 | 365 | 3.47102 | 0.0571344 | 0.0454256 | 0.034337 | -0.0185047 |  |  |
| LIN2_without_G3 | 46 | 2016,2017,2018,2019,2020,2021,2022,2023,2024,2025 | 2015 | 359 | 3.47102 | 0.047331 | 0.0340816 | 0.0216481 | 0.00630569 |  |  |
| LIN2_without_G3 | 46 | 2015,2017,2018,2019,2020,2021,2022,2023,2024,2025 | 2016 | 366 | 3.47102 | 0.0478445 | 0.0397992 | 0.0365243 | -0.0114262 |  |  |
| LIN2_without_G3 | 46 | 2015,2016,2018,2019,2020,2021,2022,2023,2024,2025 | 2017 | 365 | 3.47102 | 0.0442478 | 0.0359153 | 0.0332501 | 0.00308247 |  |  |
| LIN2_without_G3 | 46 | 2015,2016,2017,2019,2020,2021,2022,2023,2024,2025 | 2018 | 365 | 3.47102 | 0.0472655 | 0.0362613 | 0.0355612 | -0.00375366 | -0.0105481 |  |
| LIN2_without_G3 | 46 | 2015,2016,2017,2018,2020,2021,2022,2023,2024,2025 | 2019 | 365 | 3.47102 | 0.049082 | 0.0382736 | 0.0240541 | 0.0108266 |  |  |
| LIN2_without_G3 | 46 | 2015,2016,2017,2018,2019,2021,2022,2023,2024,2025 | 2020 | 366 | 3.47102 | 0.056205 | 0.0441321 | 0.0437236 | -0.023118 |  |  |
| LIN2_without_G3 | 46 | 2015,2016,2017,2018,2019,2020,2022,2023,2024,2025 | 2021 | 365 | 3.47102 | 0.0534219 | 0.0427113 | 0.0395264 | -0.0204578 |  | -0.0277168 |
| LIN2_without_G3 | 46 | 2015,2016,2017,2018,2019,2020,2021,2023,2024,2025 | 2022 | 365 | 3.47102 | 0.114447 | 0.102573 | 0.0717252 | 0.00874362 |  |  |
| LIN2_without_G3 | 46 | 2015,2016,2017,2018,2019,2020,2021,2022,2024,2025 | 2023 | 365 | 3.47102 | 0.0579022 | 0.0485543 | 0.0301643 | -0.00491886 |  |  |
| LIN2_without_G3 | 46 | 2015,2016,2017,2018,2019,2020,2021,2022,2023,2025 | 2024 | 366 | 3.47102 | 0.0554298 | 0.0434587 | 0.0359959 | -0.033523 |  |  |
| LIN2_without_G3 | 46 | 2015,2016,2017,2018,2019,2020,2021,2022,2023,2024 | 2025 | 365 | 3.47102 | 0.0566688 | 0.0454142 | 0.0338168 | -0.0162708 |  |  |
| LIN2_without_G4 | 50 | 2016,2017,2018,2019,2020,2021,2022,2023,2024,2025 | 2015 | 359 | 3.47102 | 0.0552002 | 0.0424524 | 0.028403 | 0.00564976 |  |  |
| LIN2_without_G4 | 50 | 2015,2017,2018,2019,2020,2021,2022,2023,2024,2025 | 2016 | 366 | 3.47102 | 0.0521409 | 0.0414804 | 0.0357936 | -0.00457551 |  |  |
| LIN2_without_G4 | 50 | 2015,2016,2018,2019,2020,2021,2022,2023,2024,2025 | 2017 | 365 | 3.47102 | 0.0514271 | 0.0398094 | 0.0376329 | 0.00871433 |  |  |
| LIN2_without_G4 | 50 | 2015,2016,2017,2019,2020,2021,2022,2023,2024,2025 | 2018 | 365 | 3.47102 | 0.0527954 | 0.0401832 | 0.0389225 | 0.0113584 | 0.00639659 |  |
| LIN2_without_G4 | 50 | 2015,2016,2017,2018,2020,2021,2022,2023,2024,2025 | 2019 | 365 | 3.47102 | 0.0551592 | 0.0434518 | 0.0261327 | 0.0136043 |  |  |
| LIN2_without_G4 | 50 | 2015,2016,2017,2018,2019,2021,2022,2023,2024,2025 | 2020 | 366 | 3.47102 | 0.06314 | 0.0471607 | 0.0461953 | -0.0360111 |  |  |
| LIN2_without_G4 | 50 | 2015,2016,2017,2018,2019,2020,2022,2023,2024,2025 | 2021 | 365 | 3.47102 | 0.0614269 | 0.0472994 | 0.0400189 | -0.0245151 |  | -0.0290143 |
| LIN2_without_G4 | 50 | 2015,2016,2017,2018,2019,2020,2021,2023,2024,2025 | 2022 | 365 | 3.47102 | 0.114817 | 0.101078 | 0.0672662 | 0.00729657 |  |  |
| LIN2_without_G4 | 50 | 2015,2016,2017,2018,2019,2020,2021,2022,2024,2025 | 2023 | 365 | 3.47102 | 0.0681962 | 0.0572272 | 0.0465533 | -0.00916267 |  |  |
| LIN2_without_G4 | 50 | 2015,2016,2017,2018,2019,2020,2021,2022,2023,2025 | 2024 | 366 | 3.47102 | 0.0590063 | 0.0478114 | 0.0389712 | -0.0376108 |  |  |
| LIN2_without_G4 | 50 | 2015,2016,2017,2018,2019,2020,2021,2022,2023,2024 | 2025 | 365 | 3.47102 | 0.0670505 | 0.0520925 | 0.041138 | -0.0366985 |  |  |
| LIN2_without_G5 | 41 | 2016,2017,2018,2019,2020,2021,2022,2023,2024,2025 | 2015 | 359 | 3.47102 | 0.0462978 | 0.035034 | 0.0238222 | 0.0052066 |  |  |
| LIN2_without_G5 | 41 | 2015,2017,2018,2019,2020,2021,2022,2023,2024,2025 | 2016 | 366 | 3.47102 | 0.0461726 | 0.0378148 | 0.0325197 | -0.0072732 |  |  |
| LIN2_without_G5 | 41 | 2015,2016,2018,2019,2020,2021,2022,2023,2024,2025 | 2017 | 365 | 3.47102 | 0.0435738 | 0.0350293 | 0.0315295 | -0.00365917 |  |  |
| LIN2_without_G5 | 41 | 2015,2016,2017,2019,2020,2021,2022,2023,2024,2025 | 2018 | 365 | 3.47102 | 0.0498827 | 0.0392897 | 0.0382081 | -0.00541439 | -0.0113689 |  |
| LIN2_without_G5 | 41 | 2015,2016,2017,2018,2020,2021,2022,2023,2024,2025 | 2019 | 365 | 3.47102 | 0.0472109 | 0.0377342 | 0.0257146 | 0.00909267 |  |  |
| LIN2_without_G5 | 41 | 2015,2016,2017,2018,2019,2021,2022,2023,2024,2025 | 2020 | 366 | 3.47102 | 0.0563205 | 0.0435216 | 0.0409556 | -0.0259018 |  |  |
| LIN2_without_G5 | 41 | 2015,2016,2017,2018,2019,2020,2022,2023,2024,2025 | 2021 | 365 | 3.47102 | 0.0564241 | 0.0428773 | 0.0396053 | 0.00542935 |  | -0.00266939 |
| LIN2_without_G5 | 41 | 2015,2016,2017,2018,2019,2020,2021,2023,2024,2025 | 2022 | 365 | 3.47102 | 0.115727 | 0.102608 | 0.075117 | 0.0212556 |  |  |
| LIN2_without_G5 | 41 | 2015,2016,2017,2018,2019,2020,2021,2022,2024,2025 | 2023 | 365 | 3.47102 | 0.0620803 | 0.0524484 | 0.0346259 | -0.00267389 |  |  |
| LIN2_without_G5 | 41 | 2015,2016,2017,2018,2019,2020,2021,2022,2023,2025 | 2024 | 366 | 3.47102 | 0.0579162 | 0.0449505 | 0.0397018 | -0.0429174 |  |  |
| LIN2_without_G5 | 41 | 2015,2016,2017,2018,2019,2020,2021,2022,2023,2024 | 2025 | 365 | 3.47102 | 0.0578953 | 0.0446096 | 0.0313123 | -0.0235501 |  |  |

### forward_by_year

[CSV](tables/result-14/forward_by_year.csv)

| variant | features | training | year | training_years | days | nrmse_all | peak_week |
| --- | --- | --- | --- | --- | --- | --- | --- |
| LIN0 | 7 | all_earlier_years | 2018 | 2015,2016,2017 | 365 | 0.086667 | -0.0115966 |
| LIN0 | 7 | all_earlier_years | 2019 | 2015,2016,2017,2018 | 365 | 0.0919959 | -0.0546263 |
| LIN0 | 7 | all_earlier_years | 2020 | 2015,2016,2017,2018,2019 | 366 | 0.10375 | -0.0339073 |
| LIN0 | 7 | all_earlier_years | 2021 | 2015,2016,2017,2018,2019,2020 | 365 | 0.0873181 | -0.0740044 |
| LIN0 | 7 | all_earlier_years | 2022 | 2015,2016,2017,2018,2019,2020,2021 | 365 | 0.157291 | -0.0199954 |
| LIN0 | 7 | all_earlier_years | 2023 | 2015,2016,2017,2018,2019,2020,2021,2022 | 365 | 0.0988364 | -0.0724645 |
| LIN0 | 7 | 3_years_before | 2018 | 2015,2016,2017 | 365 | 0.086667 | -0.0115966 |
| LIN0 | 7 | 3_years_before | 2019 | 2016,2017,2018 | 365 | 0.0927883 | -0.0535127 |
| LIN0 | 7 | 3_years_before | 2020 | 2017,2018,2019 | 366 | 0.105732 | -0.0359108 |
| LIN0 | 7 | 3_years_before | 2021 | 2018,2019,2020 | 365 | 0.0894442 | -0.0847129 |
| LIN0 | 7 | 3_years_before | 2022 | 2019,2020,2021 | 365 | 0.160019 | -0.0363717 |
| LIN0 | 7 | 3_years_before | 2023 | 2020,2021,2022 | 365 | 0.100776 | -0.0825672 |
| LIN0 | 7 | 1_year_before | 2018 | 2017 | 365 | 0.0844391 | -0.0134407 |
| LIN0 | 7 | 1_year_before | 2019 | 2018 | 365 | 0.0945278 | -0.05689 |
| LIN0 | 7 | 1_year_before | 2020 | 2019 | 366 | 0.10199 | -0.042502 |
| LIN0 | 7 | 1_year_before | 2021 | 2020 | 365 | 0.0976537 | -0.104864 |
| LIN0 | 7 | 1_year_before | 2022 | 2021 | 365 | 0.155681 | -0.013885 |
| LIN0 | 7 | 1_year_before | 2023 | 2022 | 365 | 0.110675 | -0.0679775 |
| M0 | 24 | all_earlier_years | 2018 | 2015,2016,2017 | 365 | 0.0666096 | -0.0450029 |
| M0 | 24 | all_earlier_years | 2019 | 2015,2016,2017,2018 | 365 | 0.0663126 | -0.0298319 |
| M0 | 24 | all_earlier_years | 2020 | 2015,2016,2017,2018,2019 | 366 | 0.0811097 | -0.0317423 |
| M0 | 24 | all_earlier_years | 2021 | 2015,2016,2017,2018,2019,2020 | 365 | 0.0686885 | -0.064977 |
| M0 | 24 | all_earlier_years | 2022 | 2015,2016,2017,2018,2019,2020,2021 | 365 | 0.120516 | -0.0389716 |
| M0 | 24 | all_earlier_years | 2023 | 2015,2016,2017,2018,2019,2020,2021,2022 | 365 | 0.0861049 | -0.031413 |
| M0 | 24 | 3_years_before | 2018 | 2015,2016,2017 | 365 | 0.0666096 | -0.0450029 |
| M0 | 24 | 3_years_before | 2019 | 2016,2017,2018 | 365 | 0.0678014 | -0.0269597 |
| M0 | 24 | 3_years_before | 2020 | 2017,2018,2019 | 366 | 0.0825195 | -0.0318115 |
| M0 | 24 | 3_years_before | 2021 | 2018,2019,2020 | 365 | 0.0713355 | -0.0719414 |
| M0 | 24 | 3_years_before | 2022 | 2019,2020,2021 | 365 | 0.122595 | -0.0612776 |
| M0 | 24 | 3_years_before | 2023 | 2020,2021,2022 | 365 | 0.0970104 | -0.0242667 |
| M0 | 24 | 1_year_before | 2018 | 2017 | 365 | 0.0706809 | -0.033496 |
| M0 | 24 | 1_year_before | 2019 | 2018 | 365 | 0.0718474 | -0.0330091 |
| M0 | 24 | 1_year_before | 2020 | 2019 | 366 | 0.082353 | -0.0381579 |
| M0 | 24 | 1_year_before | 2021 | 2020 | 365 | 0.0966399 | -0.0960656 |
| M0 | 24 | 1_year_before | 2022 | 2021 | 365 | 0.109851 | -0.0269675 |
| M0 | 24 | 1_year_before | 2023 | 2022 | 365 | 0.137092 | 0.0644226 |
| M1 | 27 | all_earlier_years | 2018 | 2015,2016,2017 | 365 | 0.0592497 | 0.0547681 |
| M1 | 27 | all_earlier_years | 2019 | 2015,2016,2017,2018 | 365 | 0.0515533 | 0.00102618 |
| M1 | 27 | all_earlier_years | 2020 | 2015,2016,2017,2018,2019 | 366 | 0.067799 | -0.0222208 |
| M1 | 27 | all_earlier_years | 2021 | 2015,2016,2017,2018,2019,2020 | 365 | 0.061123 | 0.00183146 |
| M1 | 27 | all_earlier_years | 2022 | 2015,2016,2017,2018,2019,2020,2021 | 365 | 0.121782 | 0.00115552 |
| M1 | 27 | all_earlier_years | 2023 | 2015,2016,2017,2018,2019,2020,2021,2022 | 365 | 0.0765973 | -0.021282 |
| M1 | 27 | 3_years_before | 2018 | 2015,2016,2017 | 365 | 0.0592497 | 0.0547681 |
| M1 | 27 | 3_years_before | 2019 | 2016,2017,2018 | 365 | 0.0515304 | 0.0041573 |
| M1 | 27 | 3_years_before | 2020 | 2017,2018,2019 | 366 | 0.0691416 | -0.0220432 |
| M1 | 27 | 3_years_before | 2021 | 2018,2019,2020 | 365 | 0.0650928 | -0.0132385 |
| M1 | 27 | 3_years_before | 2022 | 2019,2020,2021 | 365 | 0.121592 | -0.0228352 |
| M1 | 27 | 3_years_before | 2023 | 2020,2021,2022 | 365 | 0.0893377 | -0.0128039 |
| M1 | 27 | 1_year_before | 2018 | 2017 | 365 | 0.0643405 | 0.0601526 |
| M1 | 27 | 1_year_before | 2019 | 2018 | 365 | 0.0586745 | 0.0028229 |
| M1 | 27 | 1_year_before | 2020 | 2019 | 366 | 0.0667229 | -0.0241108 |
| M1 | 27 | 1_year_before | 2021 | 2020 | 365 | 0.0824492 | 0.0657296 |
| M1 | 27 | 1_year_before | 2022 | 2021 | 365 | 0.108593 | -0.00141857 |
| M1 | 27 | 1_year_before | 2023 | 2022 | 365 | 0.131113 | 0.093617 |
| M2 | 33 | all_earlier_years | 2018 | 2015,2016,2017 | 365 | 0.0592176 | 0.0551662 |
| M2 | 33 | all_earlier_years | 2019 | 2015,2016,2017,2018 | 365 | 0.0514585 | 0.00103588 |
| M2 | 33 | all_earlier_years | 2020 | 2015,2016,2017,2018,2019 | 366 | 0.0676822 | -0.0221899 |
| M2 | 33 | all_earlier_years | 2021 | 2015,2016,2017,2018,2019,2020 | 365 | 0.0602126 | 0.00180614 |
| M2 | 33 | all_earlier_years | 2022 | 2015,2016,2017,2018,2019,2020,2021 | 365 | 0.121569 | 0.00122377 |
| M2 | 33 | all_earlier_years | 2023 | 2015,2016,2017,2018,2019,2020,2021,2022 | 365 | 0.0766225 | -0.0212463 |
| M2 | 33 | 3_years_before | 2018 | 2015,2016,2017 | 365 | 0.0592176 | 0.0551662 |
| M2 | 33 | 3_years_before | 2019 | 2016,2017,2018 | 365 | 0.051415 | 0.00419474 |
| M2 | 33 | 3_years_before | 2020 | 2017,2018,2019 | 366 | 0.0689597 | -0.021983 |
| M2 | 33 | 3_years_before | 2021 | 2018,2019,2020 | 365 | 0.0642903 | -0.0132984 |
| M2 | 33 | 3_years_before | 2022 | 2019,2020,2021 | 365 | 0.121287 | -0.0225746 |
| M2 | 33 | 3_years_before | 2023 | 2020,2021,2022 | 365 | 0.0898199 | -0.0128677 |
| M2 | 33 | 1_year_before | 2018 | 2017 | 365 | 0.0645007 | 0.0605661 |
| M2 | 33 | 1_year_before | 2019 | 2018 | 365 | 0.0588025 | 0.00272806 |
| M2 | 33 | 1_year_before | 2020 | 2019 | 366 | 0.0667206 | -0.0243532 |
| M2 | 33 | 1_year_before | 2021 | 2020 | 365 | 0.0816795 | 0.0650559 |
| M2 | 33 | 1_year_before | 2022 | 2021 | 365 | 0.108352 | -0.00043645 |
| M2 | 33 | 1_year_before | 2023 | 2022 | 365 | 0.131087 | 0.0930818 |
| M3 | 39 | all_earlier_years | 2018 | 2015,2016,2017 | 365 | 0.0581751 | 0.0568461 |
| M3 | 39 | all_earlier_years | 2019 | 2015,2016,2017,2018 | 365 | 0.0488747 | 0.00262259 |
| M3 | 39 | all_earlier_years | 2020 | 2015,2016,2017,2018,2019 | 366 | 0.063765 | -0.0333863 |
| M3 | 39 | all_earlier_years | 2021 | 2015,2016,2017,2018,2019,2020 | 365 | 0.0612747 | 0.0051503 |
| M3 | 39 | all_earlier_years | 2022 | 2015,2016,2017,2018,2019,2020,2021 | 365 | 0.119612 | -0.00544296 |
| M3 | 39 | all_earlier_years | 2023 | 2015,2016,2017,2018,2019,2020,2021,2022 | 365 | 0.0768102 | -0.0201856 |
| M3 | 39 | 3_years_before | 2018 | 2015,2016,2017 | 365 | 0.0581751 | 0.0568461 |
| M3 | 39 | 3_years_before | 2019 | 2016,2017,2018 | 365 | 0.0487236 | 0.00583754 |
| M3 | 39 | 3_years_before | 2020 | 2017,2018,2019 | 366 | 0.0644529 | -0.0322876 |
| M3 | 39 | 3_years_before | 2021 | 2018,2019,2020 | 365 | 0.0659182 | -0.00898533 |
| M3 | 39 | 3_years_before | 2022 | 2019,2020,2021 | 365 | 0.119727 | -0.0304147 |
| M3 | 39 | 3_years_before | 2023 | 2020,2021,2022 | 365 | 0.090778 | -0.0114839 |
| M3 | 39 | 1_year_before | 2018 | 2017 | 365 | 0.0620769 | 0.0565698 |
| M3 | 39 | 1_year_before | 2019 | 2018 | 365 | 0.0567377 | 0.00203938 |
| M3 | 39 | 1_year_before | 2020 | 2019 | 366 | 0.063751 | -0.027693 |
| M3 | 39 | 1_year_before | 2021 | 2020 | 365 | 0.0856843 | 0.0772645 |
| M3 | 39 | 1_year_before | 2022 | 2021 | 365 | 0.107287 | -0.00333666 |
| M3 | 39 | 1_year_before | 2023 | 2022 | 365 | 0.133397 | 0.0998458 |
| M4 | 41 | all_earlier_years | 2018 | 2015,2016,2017 | 365 | 0.0472372 | 0.0142856 |
| M4 | 41 | all_earlier_years | 2019 | 2015,2016,2017,2018 | 365 | 0.0420829 | 0.00786483 |
| M4 | 41 | all_earlier_years | 2020 | 2015,2016,2017,2018,2019 | 366 | 0.0521371 | -0.0144414 |
| M4 | 41 | all_earlier_years | 2021 | 2015,2016,2017,2018,2019,2020 | 365 | 0.0610838 | -0.0058627 |
| M4 | 41 | all_earlier_years | 2022 | 2015,2016,2017,2018,2019,2020,2021 | 365 | 0.116537 | 0.00957447 |
| M4 | 41 | all_earlier_years | 2023 | 2015,2016,2017,2018,2019,2020,2021,2022 | 365 | 0.064976 | -0.00874557 |
| M4 | 41 | 3_years_before | 2018 | 2015,2016,2017 | 365 | 0.0472372 | 0.0142856 |
| M4 | 41 | 3_years_before | 2019 | 2016,2017,2018 | 365 | 0.0423046 | 0.0145165 |
| M4 | 41 | 3_years_before | 2020 | 2017,2018,2019 | 366 | 0.0529948 | -0.0131982 |
| M4 | 41 | 3_years_before | 2021 | 2018,2019,2020 | 365 | 0.0666176 | -0.0138128 |
| M4 | 41 | 3_years_before | 2022 | 2019,2020,2021 | 365 | 0.115169 | -0.0183494 |
| M4 | 41 | 3_years_before | 2023 | 2020,2021,2022 | 365 | 0.0783216 | -0.000227729 |
| M4 | 41 | 1_year_before | 2018 | 2017 | 365 | 0.0528379 | 0.0153245 |
| M4 | 41 | 1_year_before | 2019 | 2018 | 365 | 0.0480195 | 0.0174927 |
| M4 | 41 | 1_year_before | 2020 | 2019 | 366 | 0.0544051 | -0.0126416 |
| M4 | 41 | 1_year_before | 2021 | 2020 | 365 | 0.0797051 | 0.021307 |
| M4 | 41 | 1_year_before | 2022 | 2021 | 365 | 0.109602 | 0.0194583 |
| M4 | 41 | 1_year_before | 2023 | 2022 | 365 | 0.127974 | 0.108692 |
| M5 | 52 | all_earlier_years | 2018 | 2015,2016,2017 | 365 | 0.0491137 | 0.0275072 |
| M5 | 52 | all_earlier_years | 2019 | 2015,2016,2017,2018 | 365 | 0.0421316 | 0.0120148 |
| M5 | 52 | all_earlier_years | 2020 | 2015,2016,2017,2018,2019 | 366 | 0.0507509 | -0.0191766 |
| M5 | 52 | all_earlier_years | 2021 | 2015,2016,2017,2018,2019,2020 | 365 | 0.0585507 | -0.0149888 |
| M5 | 52 | all_earlier_years | 2022 | 2015,2016,2017,2018,2019,2020,2021 | 365 | 0.11429 | 0.00139655 |
| M5 | 52 | all_earlier_years | 2023 | 2015,2016,2017,2018,2019,2020,2021,2022 | 365 | 0.0624564 | -0.01335 |
| M5 | 52 | 3_years_before | 2018 | 2015,2016,2017 | 365 | 0.0491137 | 0.0275072 |
| M5 | 52 | 3_years_before | 2019 | 2016,2017,2018 | 365 | 0.0425505 | 0.0164654 |
| M5 | 52 | 3_years_before | 2020 | 2017,2018,2019 | 366 | 0.0513758 | -0.0156712 |
| M5 | 52 | 3_years_before | 2021 | 2018,2019,2020 | 365 | 0.06456 | -0.0297784 |
| M5 | 52 | 3_years_before | 2022 | 2019,2020,2021 | 365 | 0.112151 | -0.0251318 |
| M5 | 52 | 3_years_before | 2023 | 2020,2021,2022 | 365 | 0.0792572 | -0.0189533 |
| M5 | 52 | 1_year_before | 2018 | 2017 | 365 | 0.0543526 | 0.0291442 |
| M5 | 52 | 1_year_before | 2019 | 2018 | 365 | 0.0488753 | 0.0118736 |
| M5 | 52 | 1_year_before | 2020 | 2019 | 366 | 0.0523362 | -0.0209171 |
| M5 | 52 | 1_year_before | 2021 | 2020 | 365 | 0.0762757 | 0.0319935 |
| M5 | 52 | 1_year_before | 2022 | 2021 | 365 | 0.105191 | 0.0164174 |
| M5 | 52 | 1_year_before | 2023 | 2022 | 365 | 0.125448 | 0.120409 |
| LIN2_without_G1 | 49 | all_earlier_years | 2018 | 2015,2016,2017 | 365 | 0.053494 | -0.0285465 |
| LIN2_without_G1 | 49 | all_earlier_years | 2019 | 2015,2016,2017,2018 | 365 | 0.0453282 | 0.00716861 |
| LIN2_without_G1 | 49 | all_earlier_years | 2020 | 2015,2016,2017,2018,2019 | 366 | 0.0541206 | -0.0210971 |
| LIN2_without_G1 | 49 | all_earlier_years | 2021 | 2015,2016,2017,2018,2019,2020 | 365 | 0.0630097 | -0.0356614 |
| LIN2_without_G1 | 49 | all_earlier_years | 2022 | 2015,2016,2017,2018,2019,2020,2021 | 365 | 0.113899 | -0.0218115 |
| LIN2_without_G1 | 49 | all_earlier_years | 2023 | 2015,2016,2017,2018,2019,2020,2021,2022 | 365 | 0.062462 | -0.0143325 |
| LIN2_without_G1 | 49 | 3_years_before | 2018 | 2015,2016,2017 | 365 | 0.053494 | -0.0285465 |
| LIN2_without_G1 | 49 | 3_years_before | 2019 | 2016,2017,2018 | 365 | 0.0453429 | 0.0118092 |
| LIN2_without_G1 | 49 | 3_years_before | 2020 | 2017,2018,2019 | 366 | 0.0548244 | -0.0150099 |
| LIN2_without_G1 | 49 | 3_years_before | 2021 | 2018,2019,2020 | 365 | 0.0680777 | -0.0465528 |
| LIN2_without_G1 | 49 | 3_years_before | 2022 | 2019,2020,2021 | 365 | 0.112237 | -0.038933 |
| LIN2_without_G1 | 49 | 3_years_before | 2023 | 2020,2021,2022 | 365 | 0.0802016 | -0.0226717 |
| LIN2_without_G1 | 49 | 1_year_before | 2018 | 2017 | 365 | 0.0578439 | -0.0255327 |
| LIN2_without_G1 | 49 | 1_year_before | 2019 | 2018 | 365 | 0.0503788 | -0.00878024 |
| LIN2_without_G1 | 49 | 1_year_before | 2020 | 2019 | 366 | 0.0567033 | -0.0214791 |
| LIN2_without_G1 | 49 | 1_year_before | 2021 | 2020 | 365 | 0.0816605 | -0.0376052 |
| LIN2_without_G1 | 49 | 1_year_before | 2022 | 2021 | 365 | 0.0995127 | -0.0133288 |
| LIN2_without_G1 | 49 | 1_year_before | 2023 | 2022 | 365 | 0.123756 | 0.0938918 |
| LIN2_without_G2 | 46 | all_earlier_years | 2018 | 2015,2016,2017 | 365 | 0.0497313 | 0.0274257 |
| LIN2_without_G2 | 46 | all_earlier_years | 2019 | 2015,2016,2017,2018 | 365 | 0.0424663 | 0.0120084 |
| LIN2_without_G2 | 46 | all_earlier_years | 2020 | 2015,2016,2017,2018,2019 | 366 | 0.0513869 | -0.0194074 |
| LIN2_without_G2 | 46 | all_earlier_years | 2021 | 2015,2016,2017,2018,2019,2020 | 365 | 0.0593237 | -0.0146812 |
| LIN2_without_G2 | 46 | all_earlier_years | 2022 | 2015,2016,2017,2018,2019,2020,2021 | 365 | 0.114689 | 0.00155557 |
| LIN2_without_G2 | 46 | all_earlier_years | 2023 | 2015,2016,2017,2018,2019,2020,2021,2022 | 365 | 0.0627098 | -0.0133966 |
| LIN2_without_G2 | 46 | 3_years_before | 2018 | 2015,2016,2017 | 365 | 0.0497313 | 0.0274257 |
| LIN2_without_G2 | 46 | 3_years_before | 2019 | 2016,2017,2018 | 365 | 0.0428011 | 0.0163523 |
| LIN2_without_G2 | 46 | 3_years_before | 2020 | 2017,2018,2019 | 366 | 0.0518218 | -0.0159701 |
| LIN2_without_G2 | 46 | 3_years_before | 2021 | 2018,2019,2020 | 365 | 0.0652935 | -0.0298297 |
| LIN2_without_G2 | 46 | 3_years_before | 2022 | 2019,2020,2021 | 365 | 0.112612 | -0.0243792 |
| LIN2_without_G2 | 46 | 3_years_before | 2023 | 2020,2021,2022 | 365 | 0.078875 | -0.0186082 |
| LIN2_without_G2 | 46 | 1_year_before | 2018 | 2017 | 365 | 0.0551398 | 0.0300442 |
| LIN2_without_G2 | 46 | 1_year_before | 2019 | 2018 | 365 | 0.0487743 | 0.0101705 |
| LIN2_without_G2 | 46 | 1_year_before | 2020 | 2019 | 366 | 0.0522281 | -0.0208016 |
| LIN2_without_G2 | 46 | 1_year_before | 2021 | 2020 | 365 | 0.077 | 0.0350599 |
| LIN2_without_G2 | 46 | 1_year_before | 2022 | 2021 | 365 | 0.106386 | 0.0180511 |
| LIN2_without_G2 | 46 | 1_year_before | 2023 | 2022 | 365 | 0.12579 | 0.122396 |
| LIN2_without_G3 | 46 | all_earlier_years | 2018 | 2015,2016,2017 | 365 | 0.0496568 | 0.0259405 |
| LIN2_without_G3 | 46 | all_earlier_years | 2019 | 2015,2016,2017,2018 | 365 | 0.0424424 | 0.00886733 |
| LIN2_without_G3 | 46 | all_earlier_years | 2020 | 2015,2016,2017,2018,2019 | 366 | 0.051975 | -0.0145852 |
| LIN2_without_G3 | 46 | all_earlier_years | 2021 | 2015,2016,2017,2018,2019,2020 | 365 | 0.0577621 | -0.0160936 |
| LIN2_without_G3 | 46 | all_earlier_years | 2022 | 2015,2016,2017,2018,2019,2020,2021 | 365 | 0.116125 | 0.0033732 |
| LIN2_without_G3 | 46 | all_earlier_years | 2023 | 2015,2016,2017,2018,2019,2020,2021,2022 | 365 | 0.0621318 | -0.0146084 |
| LIN2_without_G3 | 46 | 3_years_before | 2018 | 2015,2016,2017 | 365 | 0.0496568 | 0.0259405 |
| LIN2_without_G3 | 46 | 3_years_before | 2019 | 2016,2017,2018 | 365 | 0.0426059 | 0.0110645 |
| LIN2_without_G3 | 46 | 3_years_before | 2020 | 2017,2018,2019 | 366 | 0.0525507 | -0.0124954 |
| LIN2_without_G3 | 46 | 3_years_before | 2021 | 2018,2019,2020 | 365 | 0.0625719 | -0.0307808 |
| LIN2_without_G3 | 46 | 3_years_before | 2022 | 2019,2020,2021 | 365 | 0.113524 | -0.0242639 |
| LIN2_without_G3 | 46 | 3_years_before | 2023 | 2020,2021,2022 | 365 | 0.0766154 | -0.0204324 |
| LIN2_without_G3 | 46 | 1_year_before | 2018 | 2017 | 365 | 0.0581714 | 0.0323544 |
| LIN2_without_G3 | 46 | 1_year_before | 2019 | 2018 | 365 | 0.0483405 | 0.00736812 |
| LIN2_without_G3 | 46 | 1_year_before | 2020 | 2019 | 366 | 0.0531632 | -0.0189392 |
| LIN2_without_G3 | 46 | 1_year_before | 2021 | 2020 | 365 | 0.072585 | 0.0177919 |
| LIN2_without_G3 | 46 | 1_year_before | 2022 | 2021 | 365 | 0.105628 | 0.0137719 |
| LIN2_without_G3 | 46 | 1_year_before | 2023 | 2022 | 365 | 0.124974 | 0.127239 |
| LIN2_without_G4 | 50 | all_earlier_years | 2018 | 2015,2016,2017 | 365 | 0.0572657 | 0.0484821 |
| LIN2_without_G4 | 50 | all_earlier_years | 2019 | 2015,2016,2017,2018 | 365 | 0.0492887 | 0.00811548 |
| LIN2_without_G4 | 50 | all_earlier_years | 2020 | 2015,2016,2017,2018,2019 | 366 | 0.060774 | -0.0297862 |
| LIN2_without_G4 | 50 | all_earlier_years | 2021 | 2015,2016,2017,2018,2019,2020 | 365 | 0.0651556 | -0.0199622 |
| LIN2_without_G4 | 50 | all_earlier_years | 2022 | 2015,2016,2017,2018,2019,2020,2021 | 365 | 0.116241 | 0.000810423 |
| LIN2_without_G4 | 50 | all_earlier_years | 2023 | 2015,2016,2017,2018,2019,2020,2021,2022 | 365 | 0.0717073 | -0.0186955 |
| LIN2_without_G4 | 50 | 3_years_before | 2018 | 2015,2016,2017 | 365 | 0.0572657 | 0.0484821 |
| LIN2_without_G4 | 50 | 3_years_before | 2019 | 2016,2017,2018 | 365 | 0.0492076 | 0.0110144 |
| LIN2_without_G4 | 50 | 3_years_before | 2020 | 2017,2018,2019 | 366 | 0.0619486 | -0.0258267 |
| LIN2_without_G4 | 50 | 3_years_before | 2021 | 2018,2019,2020 | 365 | 0.0706505 | -0.0422726 |
| LIN2_without_G4 | 50 | 3_years_before | 2022 | 2019,2020,2021 | 365 | 0.114395 | -0.0255811 |
| LIN2_without_G4 | 50 | 3_years_before | 2023 | 2020,2021,2022 | 365 | 0.0879896 | -0.0222383 |
| LIN2_without_G4 | 50 | 1_year_before | 2018 | 2017 | 365 | 0.0599135 | 0.0545352 |
| LIN2_without_G4 | 50 | 1_year_before | 2019 | 2018 | 365 | 0.0611652 | -0.000504312 |
| LIN2_without_G4 | 50 | 1_year_before | 2020 | 2019 | 366 | 0.0635105 | -0.0298548 |
| LIN2_without_G4 | 50 | 1_year_before | 2021 | 2020 | 365 | 0.0886932 | 0.0709149 |
| LIN2_without_G4 | 50 | 1_year_before | 2022 | 2021 | 365 | 0.10454 | -0.000291132 |
| LIN2_without_G4 | 50 | 1_year_before | 2023 | 2022 | 365 | 0.129014 | 0.11463 |
| LIN2_without_G5 | 41 | all_earlier_years | 2018 | 2015,2016,2017 | 365 | 0.0472372 | 0.0142856 |
| LIN2_without_G5 | 41 | all_earlier_years | 2019 | 2015,2016,2017,2018 | 365 | 0.0420829 | 0.00786483 |
| LIN2_without_G5 | 41 | all_earlier_years | 2020 | 2015,2016,2017,2018,2019 | 366 | 0.0521371 | -0.0144414 |
| LIN2_without_G5 | 41 | all_earlier_years | 2021 | 2015,2016,2017,2018,2019,2020 | 365 | 0.0610838 | -0.0058627 |
| LIN2_without_G5 | 41 | all_earlier_years | 2022 | 2015,2016,2017,2018,2019,2020,2021 | 365 | 0.116537 | 0.00957447 |
| LIN2_without_G5 | 41 | all_earlier_years | 2023 | 2015,2016,2017,2018,2019,2020,2021,2022 | 365 | 0.064976 | -0.00874557 |
| LIN2_without_G5 | 41 | 3_years_before | 2018 | 2015,2016,2017 | 365 | 0.0472372 | 0.0142856 |
| LIN2_without_G5 | 41 | 3_years_before | 2019 | 2016,2017,2018 | 365 | 0.0423046 | 0.0145165 |
| LIN2_without_G5 | 41 | 3_years_before | 2020 | 2017,2018,2019 | 366 | 0.0529948 | -0.0131982 |
| LIN2_without_G5 | 41 | 3_years_before | 2021 | 2018,2019,2020 | 365 | 0.0666176 | -0.0138128 |
| LIN2_without_G5 | 41 | 3_years_before | 2022 | 2019,2020,2021 | 365 | 0.115169 | -0.0183494 |
| LIN2_without_G5 | 41 | 3_years_before | 2023 | 2020,2021,2022 | 365 | 0.0783216 | -0.000227729 |
| LIN2_without_G5 | 41 | 1_year_before | 2018 | 2017 | 365 | 0.0528379 | 0.0153245 |
| LIN2_without_G5 | 41 | 1_year_before | 2019 | 2018 | 365 | 0.0480195 | 0.0174927 |
| LIN2_without_G5 | 41 | 1_year_before | 2020 | 2019 | 366 | 0.0544051 | -0.0126416 |
| LIN2_without_G5 | 41 | 1_year_before | 2021 | 2020 | 365 | 0.0797051 | 0.021307 |
| LIN2_without_G5 | 41 | 1_year_before | 2022 | 2021 | 365 | 0.109602 | 0.0194583 |
| LIN2_without_G5 | 41 | 1_year_before | 2023 | 2022 | 365 | 0.127974 | 0.108692 |

### m5_identity

[CSV](tables/result-14/m5_identity.csv)

| protocol | year | max_abs_difference |
| --- | --- | --- |
| loyo | 2015 | 0 |
| loyo | 2016 | 0 |
| loyo | 2017 | 0 |
| loyo | 2018 | 0 |
| loyo | 2019 | 0 |
| loyo | 2020 | 0 |
| loyo | 2021 | 0 |
| loyo | 2022 | 0 |
| loyo | 2023 | 0 |
| loyo | 2024 | 0 |
| loyo | 2025 | 0 |
| all_earlier_years | 2018 | 0 |
| all_earlier_years | 2019 | 0 |
| all_earlier_years | 2020 | 0 |
| all_earlier_years | 2021 | 0 |
| all_earlier_years | 2022 | 0 |
| all_earlier_years | 2023 | 0 |
| 3_years_before | 2018 | 0 |
| 3_years_before | 2019 | 0 |
| 3_years_before | 2020 | 0 |
| 3_years_before | 2021 | 0 |
| 3_years_before | 2022 | 0 |
| 3_years_before | 2023 | 0 |
| 1_year_before | 2018 | 0 |
| 1_year_before | 2019 | 0 |
| 1_year_before | 2020 | 0 |
| 1_year_before | 2021 | 0 |
| 1_year_before | 2022 | 0 |
| 1_year_before | 2023 | 0 |

## Result 15 — R4 and R5 training-set variants (5.2) (2026-11-21)

Setup: existing Result 6 R3 and within_window R4/R5 rows are copied unchanged in value. New all_other_years R4 uses every other available year in 2015-2023; new all_other_years R5 uses every other available year in 2015-2025. Windows: 2016-2023, then 2020-2023. Validation: whole-year leave-one-year-out. The frozen LIN2, target normalization, official volume split, annual rescaling and metrics are unchanged. Every variant in each window uses the same evaluation days and measured annual totals. All errors are fractions. No preference between training variants is stated.

### side_by_side

[CSV](tables/result-15/side_by_side.csv)

| window | metric | R3 | R4_within_window | R4_all_other_years | R5_within_window | R5_all_other_years |
| --- | --- | --- | --- | --- | --- | --- |
| 2016-2023 | nrmse_all | 0.0934878 | 0.0588533 | 0.0593439 | 0.0605985 | 0.0582014 |
| 2016-2023 | nrmse_heat | 0.0731468 | 0.0495418 | 0.0500411 | 0.0504479 | 0.0483712 |
| 2016-2023 | nrmse_cold10 | 0.0511336 | 0.0422288 | 0.0422917 | 0.0394294 | 0.0390646 |
| 2016-2023 | peak_week | 0.0117402 | -0.0068491 | -0.00553809 | -0.0144615 | -0.0048663 |
| 2016-2023 | cold_spell_2018 | 0.046609 | -0.0285086 | -0.0254014 | -0.0182192 | -0.010517 |
| 2016-2023 | cold_spell_2021 | 0.0327531 | -0.02182 | -0.0153091 | -0.0426838 | -0.0253426 |
| 2016-2023 | peak_week_mean_absolute | 0.0259166 | 0.017522 | 0.0155587 | 0.0161501 | 0.0109475 |
| 2016-2023 | peak_week_min | -0.0331813 | -0.0294935 | -0.0252191 | -0.0360023 | -0.0270305 |
| 2016-2023 | peak_week_max | 0.0470271 | 0.0278217 | 0.0281722 | 0.00675434 | 0.0133779 |
| 2020-2023 | nrmse_all | 0.104495 | 0.0784195 | 0.0713493 | 0.079682 | 0.0701076 |
| 2020-2023 | nrmse_heat | 0.0843903 | 0.06883 | 0.0614219 | 0.0687481 | 0.0595324 |
| 2020-2023 | nrmse_cold10 | 0.0566141 | 0.0545435 | 0.0473251 | 0.0508162 | 0.0455129 |
| 2020-2023 | peak_week | 0.0128122 | -0.00636685 | -0.00909275 | -0.00969875 | -0.0103352 |
| 2020-2023 | cold_spell_2018 |  |  |  |  |  |
| 2020-2023 | cold_spell_2021 | 0.0327531 | 0.003042 | -0.0153091 | 0.0236567 | -0.0253426 |
| 2020-2023 | peak_week_mean_absolute | 0.0294028 | 0.0132096 | 0.0150479 | 0.0245586 | 0.0141574 |
| 2020-2023 | peak_week_min | -0.0331813 | -0.0341306 | -0.0199597 | -0.0392285 | -0.0270305 |
| 2020-2023 | peak_week_max | 0.0457336 | 0.00690318 | 0.0119104 | 0.0297197 | 0.00764434 |

### summary

[CSV](tables/result-15/summary.csv)

| window | method | nrmse_all | nrmse_heat | nrmse_cold10 | peak_week | cold_spell_2018 | cold_spell_2021 | peak_week_mean_absolute | peak_week_min | peak_week_max | years | training |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2016-2023 | R3 | 0.0934878 | 0.0731468 | 0.0511336 | 0.0117402 | 0.046609 | 0.0327531 | 0.0259166 | -0.0331813 | 0.0470271 | 8 | official |
| 2016-2023 | R4 | 0.0588533 | 0.0495418 | 0.0422288 | -0.0068491 | -0.0285086 | -0.02182 | 0.017522 | -0.0294935 | 0.0278217 | 8 | within_window |
| 2016-2023 | R4 | 0.0593439 | 0.0500411 | 0.0422917 | -0.00553809 | -0.0254014 | -0.0153091 | 0.0155587 | -0.0252191 | 0.0281722 | 8 | all_other_years |
| 2016-2023 | R5 | 0.0605985 | 0.0504479 | 0.0394294 | -0.0144615 | -0.0182192 | -0.0426838 | 0.0161501 | -0.0360023 | 0.00675434 | 8 | within_window |
| 2016-2023 | R5 | 0.0582014 | 0.0483712 | 0.0390646 | -0.0048663 | -0.010517 | -0.0253426 | 0.0109475 | -0.0270305 | 0.0133779 | 8 | all_other_years |
| 2020-2023 | R3 | 0.104495 | 0.0843903 | 0.0566141 | 0.0128122 |  | 0.0327531 | 0.0294028 | -0.0331813 | 0.0457336 | 4 | official |
| 2020-2023 | R4 | 0.0784195 | 0.06883 | 0.0545435 | -0.00636685 |  | 0.003042 | 0.0132096 | -0.0341306 | 0.00690318 | 4 | within_window |
| 2020-2023 | R4 | 0.0713493 | 0.0614219 | 0.0473251 | -0.00909275 |  | -0.0153091 | 0.0150479 | -0.0199597 | 0.0119104 | 4 | all_other_years |
| 2020-2023 | R5 | 0.079682 | 0.0687481 | 0.0508162 | -0.00969875 |  | 0.0236567 | 0.0245586 | -0.0392285 | 0.0297197 | 4 | within_window |
| 2020-2023 | R5 | 0.0701076 | 0.0595324 | 0.0455129 | -0.0103352 |  | -0.0253426 | 0.0141574 | -0.0270305 | 0.00764434 | 4 | all_other_years |

### by_year

[CSV](tables/result-15/by_year.csv)

| window | method | year | days | cold_threshold_c | nrmse_all | nrmse_heat | nrmse_cold10 | peak_week | cold_spell_2018 | cold_spell_2021 | training |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2016-2023 | R3 | 2016 | 366 | 3.43392 | 0.0847843 | 0.0620143 | 0.03979 | 0.000890376 |  |  | official |
| 2016-2023 | R3 | 2017 | 365 | 3.43392 | 0.0833794 | 0.0617795 | 0.0505527 | -0.0235244 |  |  | official |
| 2016-2023 | R3 | 2018 | 365 | 3.43392 | 0.0792366 | 0.0605213 | 0.0570369 | 0.0470271 | 0.046609 |  | official |
| 2016-2023 | R3 | 2019 | 365 | 3.43392 | 0.0825211 | 0.0632984 | 0.0365839 | 0.0182799 |  |  | official |
| 2016-2023 | R3 | 2020 | 366 | 3.43392 | 0.0946305 | 0.0703123 | 0.0503762 | 0.0049256 |  |  | official |
| 2016-2023 | R3 | 2021 | 365 | 3.43392 | 0.0936033 | 0.0726484 | 0.0473168 | 0.0337709 |  | 0.0327531 | official |
| 2016-2023 | R3 | 2022 | 365 | 3.43392 | 0.132133 | 0.117347 | 0.0886449 | 0.0457336 |  |  | official |
| 2016-2023 | R3 | 2023 | 365 | 3.43392 | 0.0976145 | 0.0772533 | 0.0387673 | -0.0331813 |  |  | official |
| 2016-2023 | R4 | 2016 | 366 | 3.43392 | 0.0503125 | 0.0423793 | 0.0371626 | -0.00641399 |  |  | within_window |
| 2016-2023 | R4 | 2017 | 365 | 3.43392 | 0.0413296 | 0.0338197 | 0.0301684 | -0.00779014 |  |  | within_window |
| 2016-2023 | R4 | 2018 | 365 | 3.43392 | 0.051573 | 0.0402697 | 0.0424808 | -0.0294935 | -0.0285086 |  | within_window |
| 2016-2023 | R4 | 2019 | 365 | 3.43392 | 0.0465268 | 0.0373745 | 0.0333747 | 0.0278217 |  |  | within_window |
| 2016-2023 | R4 | 2020 | 366 | 3.43392 | 0.0603681 | 0.0477614 | 0.039043 | -0.0194184 |  |  | within_window |
| 2016-2023 | R4 | 2021 | 365 | 3.43392 | 0.0516906 | 0.0422234 | 0.0353894 | -0.0161768 |  | -0.02182 | within_window |
| 2016-2023 | R4 | 2022 | 365 | 3.43392 | 0.110073 | 0.10071 | 0.0745545 | 0.0148699 |  |  | within_window |
| 2016-2023 | R4 | 2023 | 365 | 3.43392 | 0.058953 | 0.0517968 | 0.045657 | -0.0181914 |  |  | within_window |
| 2016-2023 | R4 | 2016 | 366 | 3.43392 | 0.0504054 | 0.0422243 | 0.0391708 | -0.00511961 |  |  | all_other_years |
| 2016-2023 | R4 | 2017 | 365 | 3.43392 | 0.0413588 | 0.0345497 | 0.0307547 | -0.00576714 |  |  | all_other_years |
| 2016-2023 | R4 | 2018 | 365 | 3.43392 | 0.0513705 | 0.0402853 | 0.0418948 | -0.0252191 | -0.0254014 |  | all_other_years |
| 2016-2023 | R4 | 2019 | 365 | 3.43392 | 0.0462194 | 0.0375816 | 0.0347654 | 0.0281722 |  |  | all_other_years |
| 2016-2023 | R4 | 2020 | 366 | 3.43392 | 0.0567291 | 0.0450096 | 0.0379293 | -0.0199597 |  |  | all_other_years |
| 2016-2023 | R4 | 2021 | 365 | 3.43392 | 0.0546948 | 0.0437475 | 0.0339847 | -0.00957015 |  | -0.0153091 | all_other_years |
| 2016-2023 | R4 | 2022 | 365 | 3.43392 | 0.112415 | 0.102726 | 0.0743681 | 0.0119104 |  |  | all_other_years |
| 2016-2023 | R4 | 2023 | 365 | 3.43392 | 0.0615581 | 0.0542049 | 0.0454655 | -0.0187516 |  |  | all_other_years |
| 2016-2023 | R5 | 2016 | 366 | 3.43392 | 0.0483587 | 0.0403652 | 0.0362201 | -0.020158 |  |  | within_window |
| 2016-2023 | R5 | 2017 | 365 | 3.43392 | 0.0461411 | 0.0361884 | 0.0327521 | -0.0135454 |  |  | within_window |
| 2016-2023 | R5 | 2018 | 365 | 3.43392 | 0.0474523 | 0.0372278 | 0.0351191 | -0.0129732 | -0.0182192 |  | within_window |
| 2016-2023 | R5 | 2019 | 365 | 3.43392 | 0.0519983 | 0.041843 | 0.0238406 | -0.000566539 |  |  | within_window |
| 2016-2023 | R5 | 2020 | 366 | 3.43392 | 0.0575259 | 0.0453752 | 0.0406377 | -0.026068 |  |  | within_window |
| 2016-2023 | R5 | 2021 | 365 | 3.43392 | 0.0561169 | 0.0460448 | 0.0413291 | -0.0360023 |  | -0.0426838 | within_window |
| 2016-2023 | R5 | 2022 | 365 | 3.43392 | 0.11435 | 0.103426 | 0.0715693 | 0.00675434 |  |  | within_window |
| 2016-2023 | R5 | 2023 | 365 | 3.43392 | 0.0628449 | 0.0531136 | 0.0339667 | -0.0131333 |  |  | within_window |
| 2016-2023 | R5 | 2016 | 366 | 3.43392 | 0.0460979 | 0.0382724 | 0.0353719 | -0.00981581 |  |  | all_other_years |
| 2016-2023 | R5 | 2017 | 365 | 3.43392 | 0.0435754 | 0.0349078 | 0.0326365 | 0.00330255 |  |  | all_other_years |
| 2016-2023 | R5 | 2018 | 365 | 3.43392 | 0.0465608 | 0.0366269 | 0.0353743 | -0.00445435 | -0.010517 |  | all_other_years |
| 2016-2023 | R5 | 2019 | 365 | 3.43392 | 0.0489463 | 0.0390326 | 0.025132 | 0.0133779 |  |  | all_other_years |
| 2016-2023 | R5 | 2020 | 366 | 3.43392 | 0.05484 | 0.0434398 | 0.0441917 | -0.0270305 |  |  | all_other_years |
| 2016-2023 | R5 | 2021 | 365 | 3.43392 | 0.0545824 | 0.043141 | 0.0375308 | -0.0181396 |  | -0.0253426 | all_other_years |
| 2016-2023 | R5 | 2022 | 365 | 3.43392 | 0.112647 | 0.101692 | 0.0697632 | 0.00764434 |  |  | all_other_years |
| 2016-2023 | R5 | 2023 | 365 | 3.43392 | 0.0583607 | 0.0498568 | 0.032516 | -0.00381491 |  |  | all_other_years |
| 2020-2023 | R3 | 2020 | 366 | 3.76163 | 0.0946305 | 0.0703123 | 0.0555602 | 0.0049256 |  |  | official |
| 2020-2023 | R3 | 2021 | 365 | 3.76163 | 0.0936033 | 0.0726484 | 0.0472288 | 0.0337709 |  | 0.0327531 | official |
| 2020-2023 | R3 | 2022 | 365 | 3.76163 | 0.132133 | 0.117347 | 0.0846638 | 0.0457336 |  |  | official |
| 2020-2023 | R3 | 2023 | 365 | 3.76163 | 0.0976145 | 0.0772533 | 0.0390037 | -0.0331813 |  |  | official |
| 2020-2023 | R4 | 2020 | 366 | 3.76163 | 0.0788616 | 0.0660766 | 0.0447003 | -0.0341306 |  |  | within_window |
| 2020-2023 | R4 | 2021 | 365 | 3.76163 | 0.0574478 | 0.0470585 | 0.0442411 | 0.00678232 |  | 0.003042 | within_window |
| 2020-2023 | R4 | 2022 | 365 | 3.76163 | 0.105521 | 0.0965432 | 0.0714589 | 0.00690318 |  |  | within_window |
| 2020-2023 | R4 | 2023 | 365 | 3.76163 | 0.0718481 | 0.0656417 | 0.0577738 | -0.00502224 |  |  | within_window |
| 2020-2023 | R4 | 2020 | 366 | 3.76163 | 0.0567291 | 0.0450096 | 0.0347489 | -0.0199597 |  |  | all_other_years |
| 2020-2023 | R4 | 2021 | 365 | 3.76163 | 0.0546948 | 0.0437475 | 0.0338969 | -0.00957015 |  | -0.0153091 | all_other_years |
| 2020-2023 | R4 | 2022 | 365 | 3.76163 | 0.112415 | 0.102726 | 0.0751107 | 0.0119104 |  |  | all_other_years |
| 2020-2023 | R4 | 2023 | 365 | 3.76163 | 0.0615581 | 0.0542049 | 0.0455438 | -0.0187516 |  |  | all_other_years |
| 2020-2023 | R5 | 2020 | 366 | 3.76163 | 0.0767919 | 0.0642796 | 0.043593 | -0.0392285 |  |  | within_window |
| 2020-2023 | R5 | 2021 | 365 | 3.76163 | 0.052331 | 0.0404071 | 0.0378199 | 0.0297197 |  | 0.0236567 | within_window |
| 2020-2023 | R5 | 2022 | 365 | 3.76163 | 0.110348 | 0.0999102 | 0.0733964 | -0.0103329 |  |  | within_window |
| 2020-2023 | R5 | 2023 | 365 | 3.76163 | 0.0792572 | 0.0703957 | 0.0484555 | -0.0189533 |  |  | within_window |
| 2020-2023 | R5 | 2020 | 366 | 3.76163 | 0.05484 | 0.0434398 | 0.0409434 | -0.0270305 |  |  | all_other_years |
| 2020-2023 | R5 | 2021 | 365 | 3.76163 | 0.0545824 | 0.043141 | 0.0375038 | -0.0181396 |  | -0.0253426 | all_other_years |
| 2020-2023 | R5 | 2022 | 365 | 3.76163 | 0.112647 | 0.101692 | 0.0708956 | 0.00764434 |  |  | all_other_years |
| 2020-2023 | R5 | 2023 | 365 | 3.76163 | 0.0583607 | 0.0498568 | 0.0327088 | -0.00381491 |  |  | all_other_years |

### training_years

[CSV](tables/result-15/training_years.csv)

| window | method | training | year | training_years |
| --- | --- | --- | --- | --- |
| 2016-2023 | R4 | within_window | 2016 | 2017,2018,2019,2020,2021,2022,2023 |
| 2016-2023 | R4 | all_other_years | 2016 | 2015,2017,2018,2019,2020,2021,2022,2023 |
| 2016-2023 | R4 | within_window | 2017 | 2016,2018,2019,2020,2021,2022,2023 |
| 2016-2023 | R4 | all_other_years | 2017 | 2015,2016,2018,2019,2020,2021,2022,2023 |
| 2016-2023 | R4 | within_window | 2018 | 2016,2017,2019,2020,2021,2022,2023 |
| 2016-2023 | R4 | all_other_years | 2018 | 2015,2016,2017,2019,2020,2021,2022,2023 |
| 2016-2023 | R4 | within_window | 2019 | 2016,2017,2018,2020,2021,2022,2023 |
| 2016-2023 | R4 | all_other_years | 2019 | 2015,2016,2017,2018,2020,2021,2022,2023 |
| 2016-2023 | R4 | within_window | 2020 | 2016,2017,2018,2019,2021,2022,2023 |
| 2016-2023 | R4 | all_other_years | 2020 | 2015,2016,2017,2018,2019,2021,2022,2023 |
| 2016-2023 | R4 | within_window | 2021 | 2016,2017,2018,2019,2020,2022,2023 |
| 2016-2023 | R4 | all_other_years | 2021 | 2015,2016,2017,2018,2019,2020,2022,2023 |
| 2016-2023 | R4 | within_window | 2022 | 2016,2017,2018,2019,2020,2021,2023 |
| 2016-2023 | R4 | all_other_years | 2022 | 2015,2016,2017,2018,2019,2020,2021,2023 |
| 2016-2023 | R4 | within_window | 2023 | 2016,2017,2018,2019,2020,2021,2022 |
| 2016-2023 | R4 | all_other_years | 2023 | 2015,2016,2017,2018,2019,2020,2021,2022 |
| 2016-2023 | R5 | within_window | 2016 | 2017,2018,2019,2020,2021,2022,2023 |
| 2016-2023 | R5 | all_other_years | 2016 | 2015,2017,2018,2019,2020,2021,2022,2023,2024,2025 |
| 2016-2023 | R5 | within_window | 2017 | 2016,2018,2019,2020,2021,2022,2023 |
| 2016-2023 | R5 | all_other_years | 2017 | 2015,2016,2018,2019,2020,2021,2022,2023,2024,2025 |
| 2016-2023 | R5 | within_window | 2018 | 2016,2017,2019,2020,2021,2022,2023 |
| 2016-2023 | R5 | all_other_years | 2018 | 2015,2016,2017,2019,2020,2021,2022,2023,2024,2025 |
| 2016-2023 | R5 | within_window | 2019 | 2016,2017,2018,2020,2021,2022,2023 |
| 2016-2023 | R5 | all_other_years | 2019 | 2015,2016,2017,2018,2020,2021,2022,2023,2024,2025 |
| 2016-2023 | R5 | within_window | 2020 | 2016,2017,2018,2019,2021,2022,2023 |
| 2016-2023 | R5 | all_other_years | 2020 | 2015,2016,2017,2018,2019,2021,2022,2023,2024,2025 |
| 2016-2023 | R5 | within_window | 2021 | 2016,2017,2018,2019,2020,2022,2023 |
| 2016-2023 | R5 | all_other_years | 2021 | 2015,2016,2017,2018,2019,2020,2022,2023,2024,2025 |
| 2016-2023 | R5 | within_window | 2022 | 2016,2017,2018,2019,2020,2021,2023 |
| 2016-2023 | R5 | all_other_years | 2022 | 2015,2016,2017,2018,2019,2020,2021,2023,2024,2025 |
| 2016-2023 | R5 | within_window | 2023 | 2016,2017,2018,2019,2020,2021,2022 |
| 2016-2023 | R5 | all_other_years | 2023 | 2015,2016,2017,2018,2019,2020,2021,2022,2024,2025 |
| 2020-2023 | R4 | within_window | 2020 | 2021,2022,2023 |
| 2020-2023 | R4 | all_other_years | 2020 | 2015,2016,2017,2018,2019,2021,2022,2023 |
| 2020-2023 | R4 | within_window | 2021 | 2020,2022,2023 |
| 2020-2023 | R4 | all_other_years | 2021 | 2015,2016,2017,2018,2019,2020,2022,2023 |
| 2020-2023 | R4 | within_window | 2022 | 2020,2021,2023 |
| 2020-2023 | R4 | all_other_years | 2022 | 2015,2016,2017,2018,2019,2020,2021,2023 |
| 2020-2023 | R4 | within_window | 2023 | 2020,2021,2022 |
| 2020-2023 | R4 | all_other_years | 2023 | 2015,2016,2017,2018,2019,2020,2021,2022 |
| 2020-2023 | R5 | within_window | 2020 | 2021,2022,2023 |
| 2020-2023 | R5 | all_other_years | 2020 | 2015,2016,2017,2018,2019,2021,2022,2023,2024,2025 |
| 2020-2023 | R5 | within_window | 2021 | 2020,2022,2023 |
| 2020-2023 | R5 | all_other_years | 2021 | 2015,2016,2017,2018,2019,2020,2022,2023,2024,2025 |
| 2020-2023 | R5 | within_window | 2022 | 2020,2021,2023 |
| 2020-2023 | R5 | all_other_years | 2022 | 2015,2016,2017,2018,2019,2020,2021,2023,2024,2025 |
| 2020-2023 | R5 | within_window | 2023 | 2020,2021,2022 |
| 2020-2023 | R5 | all_other_years | 2023 | 2015,2016,2017,2018,2019,2020,2021,2022,2024,2025 |

## Result 16 — Scope supplement: weekend effects (5.3) (2026-11-21)

Supplement to the [existing scope Result 4](tables/result-4/scope_statistics.csv); its Result section and tables are not edited. Setup: unchanged official-volume profile_part and rest, pooled over 2015-2021, using all gas days and separately June-August. Weekend effect = mean(Saturday/Sunday) / mean(Monday-Friday) - 1, without weather adjustment. Validation: descriptive statistic, not a model-skill estimate. Effects and references are fractions; differences are percentage points. The three unreviewed references are displayed only for comparison; no June-August profile_part reference is supplied, so that reference cell is blank.

### weekend_effects

[CSV](tables/result-16/weekend_effects.csv)

| series | period | weekend_days | weekday_days | weekend_mean_gwh_day | weekday_mean_gwh_day | weekend_effect | reference | difference_pp |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| profile_part | all_days | 730 | 1827 | 315.658 | 328.082 | -0.0378673 | -0.04 | 0.213274 |
| profile_part | June-August | 183 | 461 | 71.7785 | 75.1041 | -0.0442805 |  |  |
| rest | all_days | 730 | 1827 | 151.533 | 181.815 | -0.166557 | -0.17 | 0.344266 |
| rest | June-August | 183 | 461 | 82.7052 | 112.607 | -0.265541 | -0.27 | 0.445888 |
