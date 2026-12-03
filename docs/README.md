# Documentation index

- [README.md](README.md): this documentation index.
- [details.md](details.md): input contracts, validation, methods and output definitions.
- [results.md](results.md): dated empirical results and their limitations.
- [spec.md](spec.md): current frozen work package and acceptance criteria.
- [spec-2.md](spec-2.md): add-only ablation, training-set and weekend reports.
- [overnight_report_2.md](overnight_report_2.md): second package's tables, status and preservation checks.
- [technical_reference.md](technical_reference.md): technical background and historical environment.
- [overnight_report.md](overnight_report.md): work-item status, engineering checks, gates and open points.
- [technical_note.md](technical_note.md): technical note on the follow-up work: scope, evaluation, models, results and verification status.
- [presentation/measured_data_vs_standard_profiles.html](presentation/measured_data_vs_standard_profiles.html): presentation of the follow-up work.
- [presentation/standard_profiles_vs_learning.html](presentation/standard_profiles_vs_learning.html): hackathon presentation.
- [presentation/standard_profiles_vs_learning_appendix.html](presentation/standard_profiles_vs_learning_appendix.html): presentation technical appendix.
- [presentation/lowest30_pct_of_mean.csv](presentation/lowest30_pct_of_mean.csv): presentation low-demand-day table.
- [presentation/monthly_error_pct.csv](presentation/monthly_error_pct.csv): presentation monthly-error table.

## Retained result tables

- [tables/result-3/annual_volumes.csv](tables/result-3/annual_volumes.csv): extracted annual volumes and PDF provenance.
- [tables/result-4/annual_scope.csv](tables/result-4/annual_scope.csv): official profile volume, DIS and annual share.
- [tables/result-4/scope_statistics.csv](tables/result-4/scope_statistics.csv): descriptive daily means and heating-degree slopes.
- [tables/result-5/gxx_availability.csv](tables/result-5/gxx_availability.csv): GXX file and gas-day coverage per year.
- [tables/result-6/summary.csv](tables/result-6/summary.csv): R1-R5 mean metrics for the three comparison windows.
- [tables/result-6/by_year.csv](tables/result-6/by_year.csv): R1-R5 per-year metrics.
- [tables/result-7/summary.csv](tables/result-7/summary.csv): four learned models' mean metrics.
- [tables/result-7/by_year.csv](tables/result-7/by_year.csv): learned-model per-year metrics.
- [tables/result-7/hybrid_gain_by_year.csv](tables/result-7/hybrid_gain_by_year.csv): paired HYB relative gains over LIN2.
- [tables/result-7/hybrid_gain_summary.csv](tables/result-7/hybrid_gain_summary.csv): HYB mean gain, win count and bootstrap interval.
- [tables/result-7/closest_year_selection.csv](tables/result-7/closest_year_selection.csv): unique training subsets and explicit tie skips.
- [tables/result-7/closest_year_by_year.csv](tables/result-7/closest_year_by_year.csv): scores for unambiguous closest-year folds.
- [tables/result-7/closest_year_summary.csv](tables/result-7/closest_year_summary.csv): closest-year subset means, not full-window comparisons.
- [tables/result-8/summary.csv](tables/result-8/summary.csv): fixed-share sensitivity mean metrics.
- [tables/result-8/by_year.csv](tables/result-8/by_year.csv): fixed-share sensitivity per-year metrics.
- [tables/result-9/summary.csv](tables/result-9/summary.csv): forward-only mean metrics.
- [tables/result-9/by_year.csv](tables/result-9/by_year.csv): forward-only metrics and exact training years.
- [tables/result-9/wins.csv](tables/result-9/wins.csv): forward variants' strict win counts against R3.
- [tables/result-10/publisher_figures.csv](tables/result-10/publisher_figures.csv): publisher MCF, mismatch and corrected volume.
- [tables/result-11/yearly_response.csv](tables/result-11/yearly_response.csv): descriptive OLS coefficients and weather-normalized totals.
- [tables/result-11/weather_year_totals.csv](tables/result-11/weather_year_totals.csv): each coefficient vector applied to each weather year.
- [tables/result-12/output_coverage.csv](tables/result-12/output_coverage.csv): hourly-file coverage, not hourly validation.
- [tables/result-13/gate_a.csv](tables/result-13/gate_a.csv): reference agreement, differences and per-number gate decisions.
- [tables/result-13/gate_b.csv](tables/result-13/gate_b.csv): forward-only gate decision and one-versus-three-year gap.
- [tables/result-13/gate_b_by_year_pct.csv](tables/result-13/gate_b_by_year_pct.csv): supporting forward nRMSE percentages.
- [tables/result-13/reproducibility.csv](tables/result-13/reproducibility.csv): paired SHA-256 hashes from two complete runs.

## Package 2 tables

- [tables/result-14/ladder_loyo.csv](tables/result-14/ladder_loyo.csv): ordered ladder, feature counts and all LOYO metrics.
- [tables/result-14/ladder_forward.csv](tables/result-14/ladder_forward.csv): ladder forward metrics per year and mean, with R3.
- [tables/result-14/drop_one_loyo.csv](tables/result-14/drop_one_loyo.csv): ordered drop-one LOYO metrics and feature counts.
- [tables/result-14/drop_one_forward.csv](tables/result-14/drop_one_forward.csv): drop-one forward metrics per year and mean, with R3.
- [tables/result-14/ladder_candidate.csv](tables/result-14/ladder_candidate.csv): the prescribed two-threshold candidate calculation.
- [tables/result-14/group_contributions.csv](tables/result-14/group_contributions.csv): signed ladder and drop-one metric differences.
- [tables/result-14/loyo_by_year.csv](tables/result-14/loyo_by_year.csv): ablation LOYO metrics and training membership per year.
- [tables/result-14/forward_by_year.csv](tables/result-14/forward_by_year.csv): ablation forward metrics and training membership per year.
- [tables/result-14/m5_identity.csv](tables/result-14/m5_identity.csv): M5 versus unchanged LIN2 prediction differences.
- [tables/result-15/side_by_side.csv](tables/result-15/side_by_side.csv): R3 and both fixed R4/R5 training variants.
- [tables/result-15/summary.csv](tables/result-15/summary.csv): all training-variant mean metrics.
- [tables/result-15/by_year.csv](tables/result-15/by_year.csv): all training-variant per-year metrics.
- [tables/result-15/training_years.csv](tables/result-15/training_years.csv): exact training membership by variant and held-out year.
- [tables/result-16/weekend_effects.csv](tables/result-16/weekend_effects.csv): defined pooled weekend effects and the supplied references.
- [tables/result-16/verification.csv](tables/result-16/verification.csv): original-table preservation and repeated new-table SHA-256 hashes.

## Output files

- [outputs/hourly_heat_NL.csv](outputs/hourly_heat_NL.csv): reconstructed daily energy distributed with official intraday shares.
- [outputs/hourly_heat_NL.md](outputs/hourly_heat_NL.md): the three required interpretation statements.
