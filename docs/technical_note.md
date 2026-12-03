# Technical note: learning daily gas demand of the Dutch regional grids from measured data

December 2026 · Ni Wang (TNO)

Follow-up to the hackathon result in [technical_reference.md](technical_reference.md).
Presentation: [presentation/measured_data_vs_standard_profiles.html](presentation/measured_data_vs_standard_profiles.html).
All numbers come from [tables/](tables/); table codes are given in brackets.

## 1. Question and findings

Energy system models need a demand profile that follows the weather. This work asks how accurately
daily gas demand on the Dutch regional grids can be reconstructed from official published material,
and whether a model learned from measured demand does better.

Every method receives the actual weather and the measured annual total of the year it reconstructs.
The results therefore concern the distribution of a known annual volume over the days; they are not
forecasts.

| # | Finding | Key figure |
|---|---|---|
| 1 | The official standard profiles cover about two thirds of regional-grid demand. | 64–66% (2016–2021) |
| 2 | A model learned from measured demand is more accurate than the best reconstruction from official material in every year. The gain originates in the third of demand without a profile. | daily error 6.3% against 9.7%, 6 of 6 years |
| 3 | The accuracy derives from a few interpretable terms; a more complex model class gave no reliable gain. | 7 terms 10.4%, 24 terms 8.2%, 52 terms 6.3% |
| 4 | A linear component is needed for days colder than those in the training data. | cold spells: trees −7.6%, −8.9%; linear −1.1%, −2.5% |
| 5 | Since 2022, demand at identical weather has been about one fifth lower. | 176–182 TWh to 136–147 TWh |

The official profile is itself a regression on temperature, re-estimated yearly from allocation
data. Both approaches follow the same principle; they differ in the data on which they are fitted,
in the age of those data, and in the number of effects represented.

## 2. Data and scope

- **Measured demand:** JRC ENaGaD, Netherlands, column `DIS`, GWh per gas day (06:00–06:00),
  2015–2025. No missing days.
- **Weather:** KNMI hourly data, six stations with the official profile weights.
- **Official material:** yearly profile parameters, the publisher's curve for large metered users
  (GXX, 2016–2023), and allocated volumes from the annual reports (2015–2023).

`DIS` contains all gas delivered through the regional grids: households (G1A), small businesses
(G2), and large metered users (GXX and others). Only G1A and G2 have a standard profile. Power
plants and large industry are connected to the transmission grid and are not included.

Share of profile users = allocated volume divided by measured `DIS` [result-4]:

| 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 |
|---|---|---|---|---|---|---|---|---|
| 63.7% | 66.4% | 65.6% | 66.3% | 65.2% | 63.9% | 65.1% | 63.6% | 59.5% |

The 2023 value comes from the first publication for that year and may be revised.

## 3. Method

**Tests.** In the forward test, each year from 2018 to 2023 is predicted by a model trained on
earlier years only; this is the main test for the comparison with official material. In the
leave-one-year-out test, each year is predicted from all other years (2015–2025); it is used to
compare models and to attribute gains. Both lead to the same conclusions.

**Rescaling.** Each reconstructed year is scaled to the measured annual total, because the standard
profiles provide a shape without a level.

**Indicators.** Daily error = root mean square of reconstructed minus measured daily demand,
divided by the mean daily demand of the year. Coldest-week and cold-spell deviations = relative
difference of the means over the seven days with the highest measured mean, and over 24 Feb–4 Mar
2018 and 7–14 Feb 2021.

**Model.** Ridge regression on standardised inputs; the target is daily demand divided by the mean
of its year. Heating degrees are max(0, 15.5 − T), with the threshold fixed in advance.

| Model | Terms |
|---|---|
| 7 terms [LIN0] | heating degrees of the day, the previous day and the seven-day mean; wind × heating degrees; solar radiation; weekend; holiday |
| 24 terms [LIN1] | + month indicators, solar radiation on heating days, wind, effective temperature, weekend × heating degrees, earlier temperatures |
| 52 terms [LIN2] | + curvature of the temperature response, wind and solar interactions with temperature, day of week, seasonal waves, month-specific slopes |

**Reconstructions compared** [result-6]

| Name | Covered two thirds | Remaining third |
|---|---|---|
| Standard profile applied to all demand [R1] | standard profile | standard profile |
| Standard profile plus constant [R2] | standard profile | constant |
| Best official reconstruction [R3] | standard profile | publisher's GXX curve |
| Standard profile plus learning [R4] | standard profile | learned |
| Learned [R5] | learned for all demand | |

R1–R3 contain no step fitted to measured demand. R3 was constructed for this comparison; the
publisher does not present it as a method for total demand.

## 4. Results

**Forward test, 2018–2023, daily error** [result-9, result-14]

| Year | R1 | R3 | 24 terms | 52 terms |
|---|---|---|---|---|
| 2018 | 17.3% | 7.9% | 6.7% | 4.9% |
| 2019 | 17.6% | 8.3% | 6.6% | 4.2% |
| 2020 | 18.3% | 9.5% | 8.1% | 5.1% |
| 2021 | 18.6% | 9.4% | 6.9% | 5.9% |
| 2022 | 20.1% | 13.2% | 12.1% | 11.4% |
| 2023 | 18.9% | 9.8% | 8.6% | 6.3% |
| Mean | 18.5% | 9.7% | 8.2% | 6.3% |

**Leave one year out, 2016–2023** [result-6]

| Reconstruction | Daily error | Coldest week |
|---|---|---|
| R1 | 17.9% | +12.3% |
| R2 | 15.0% | −13.1% |
| R3 | 9.3% | +1.2% |
| R4 | 5.9% | −0.7% |
| R5 | 6.1% | −1.4% |

- R1 and R2 make two equally simple assumptions for the uncovered third and err in opposite
  directions. The overestimate of about 12% reported in the hackathon is an effect of scope.
- R4 and R5 are almost identical: within their own scope the standard profiles are as accurate as
  the learned model.
- Three preceding years of data give 6.7%, all earlier years 6.3%; one year is not sufficient.
- Varying the assumed share from 56% to 81% leaves R3 between 8.5% and 12.7% [result-8].

**Where the accuracy comes from** [ablation_7_to_24.csv, result-14]. Between 7 and 24 terms, almost
the entire gain (2.45 points) is due to the month indicators and the solar term on heating days.
Between 24 and 52 terms (1.9 points), it is due to the curvature of the temperature response and to
the interactions of wind and sun with temperature. The 7-term model does not outperform R3.

**Model class** [result-7]. Gradient-boosted trees alone reach 6.4% but underestimate both cold
spells by 8–9%. Adding trees to the regression changes the error by 1.3% in relative terms, with an
interval from −1.9% to +4.9%.

**Demand since 2022** [result-11]. Demand under a common set of weather years was 176–182 TWh for
the responses of 2015–2020 and 136–147 TWh for those of 2022–2025. Neither approach followed the
change in 2022 itself; the learned model returned to 6.3% in 2023.

**Hourly profile.** [outputs/hourly_heat_NL.csv](outputs/hourly_heat_NL.csv) distributes each
learned daily total with the official intraday shares. No hourly measurements are available, so it
is an output with documented provenance and not a tested result.

## 5. Verification and limitations

The pipeline in `src/` was generated with an AI coding agent from a written specification. The
evaluation chain was then re-implemented by hand in `hand/` and compared year by year.

| Element | Status |
|---|---|
| Data reading, annual totals, share of profile users | recomputed in `hand/`; identical |
| Indicators, both tests, rescaling, leakage check, 7-term model | re-implemented in `hand/`; agreement to rounding |
| 24-term model and attribution of its terms | second implementation in `analysis/`; identical per year |
| 52-term model, tree models, reconstructions R1–R5 | one implementation (`src/`) |
| Weather inputs; allocated annual volumes | taken from the pipeline and the annual reports; not independently rebuilt |

Leakage check: shuffling the measured days of the predicted year leaves every prediction unchanged,
so predictions depend on that year only through its annual total.

Limitations:

1. Daily resolution, known annual total, actual weather. The level of demand is not modelled.
2. R3 is a construction of this project and the GXX curve is a provisional estimate. The supported
   statement is that the uncovered third has no usable official profile.
3. Two cold spells, both before 2022; no claim is made about extreme weather.
4. The terms of the 52-term model were selected after an initial look at results and then frozen.
5. The effect of a more accurate profile on energy system model results was not examined.
