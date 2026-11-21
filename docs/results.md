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
