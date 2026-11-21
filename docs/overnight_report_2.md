# Overnight report 2

Package started 21 November 2026 on `phase1-overnight`, starting commit `6725b2f`.
Instructions: [spec-2.md](spec-2.md), with definitions from [spec.md](spec.md).
No existing method, default, parameter, Result section or table is changed.

## Status per item

| Item | Status | Commit | Evidence |
|---|---|---|---|
| 5.1 | done | e9b4464 | Result 14; all 12 variants; 29 M5/LIN2 identity assertions; nine tables byte-identical on repeat. |
| 5.2 | done | c419615 | Result 15; both windows and both R4/R5 training variants; four repeated tables identical. |
| 5.3 | done | this item commit | Result 16; all four defined weekend effects; 69 tests passed; old tables and sections preserved. |
| 5.4 | superseded | no implementation | Superseded by forward-only training-length comparison; no tie-break implemented. |

## Engineering criteria

Starting checks: 62 tests passed; heat summary equals the original baseline
within absolute 1e-9. Snapshots retain all 26 existing Result CSVs and the exact
existing results-log prefix.

| Check | After 5.1 |
|---|---|
| Tests | PASS: 66 passed (starting count 62) |
| Heat baseline | PASS: absolute tolerance 1e-9, zero relative tolerance |
| Ruff check / format check | PASS |
| Existing Result tables | PASS: all 26 byte-identical |
| Existing Result sections | PASS: original results-log bytes preserved as an exact prefix |
| Repeat run | PASS: all nine Result 14 tables byte-identical |
| M5 equals unchanged LIN2 | PASS: absolute tolerance 1e-9 in 11 LOYO and 18 forward folds |

After 5.2: 68 tests passed; heat baseline PASS; Ruff check/format PASS.
All 26 original Result CSVs and the original results-log prefix remain
byte-identical. Copied within-window metric values equal their Result 6 source
values exactly. All four Result 15 tables are byte-identical across repeat runs.

Final engineering criteria:

| Criterion | Status | Evidence |
|---|---|---|
| Tests pass and count is not reduced | PASS | 69 passed; starting count 62, original main count 45 |
| Heat pipeline and baseline summary | PASS | Ran after each item; absolute tolerance 1e-9, zero relative tolerance |
| Ruff check and format check | PASS | 42 Python files |
| New Result sections and CSV tables | PASS | Results 14, 15 and 16; all requested variants and metrics |
| New computations tested | PASS | Feature-group membership, training-only fits, prediction invariance to held-out demand, M5/LIN2 identity, candidate rule, group differences, training pools, table layout and pooled weekend arithmetic |
| Complete repeat run identical | PASS | 5.1, 5.2, 5.3 executed in order twice; all 14 new Result tables byte-identical |
| Every pre-package Result table preserved | PASS | All 26 existing Result CSVs byte-identical |
| Every pre-package Result section preserved | PASS | Exact original results-log byte prefix retained |
| Existing defaults, methods and parameters unchanged | PASS | No pre-package source, test, config or dependency file modified |
| Reserved directory untouched | PASS | No file created or edited under `src/demand_forecasting/hand/` |

[Table preservation and repeat hashes](tables/result-16/verification.csv).
No result gate was applied. No model or default was selected for subsequent use.

## 5.1 Ablation

Setup: exactly LIN0, M0-M5, then LIN2 without G1-G5, in that order; feature definitions in spec-2 section 5.1. StandardScaler then RidgeCV(logspace(-3,2,12)), trained on training years only; clip at 1e-3 and rescale to the held-out measured annual total on common support. (a) DIS, 2015-2025 leave-one-year-out. (b) 2018-2023 forward-only, all earlier years from 2015, then three prior years, then one prior year. R3 rows are copied from existing Result 9. The first six 2015 days have no full weather lags. Errors are fractions, except group deltas in percentage points. Group deltas: ladder = M_i minus M_(i-1); drop-one = LIN2_without_Gi minus M5, for each reported metric. ladder_candidate uses only (a), the two prescribed +0.003 limits, and minimum feature count. M5 predictions are asserted equal to unchanged LIN2 within absolute 1e-9 in all 29 folds. Existing defaults, methods, Results and tables are unchanged.

### ladder_loyo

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

| variant | features | nrmse_all | nrmse_heat | nrmse_cold10 | peak_week | cold_spell_2018 | cold_spell_2021 | peak_week_mean_absolute | peak_week_min | peak_week_max | years |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LIN2_without_G1 | 49 | 0.0594427 | 0.0480078 | 0.0396853 | -0.0183567 | -0.0384986 | -0.0460415 | 0.0208714 | -0.0447122 | 0.00862413 | 11 |
| LIN2_without_G2 | 46 | 0.0571931 | 0.0468756 | 0.0372428 | -0.00794329 | -0.00997211 | -0.0250324 | 0.0141214 | -0.0400618 | 0.0132831 | 11 |
| LIN2_without_G3 | 46 | 0.0572587 | 0.0464704 | 0.0369082 | -0.00768272 | -0.0105481 | -0.0277168 | 0.0129479 | -0.033523 | 0.0108266 | 11 |
| LIN2_without_G4 | 50 | 0.0636691 | 0.0509133 | 0.0406389 | -0.00926821 | 0.00639659 | -0.0290143 | 0.0177452 | -0.0376108 | 0.0136043 | 11 |
| LIN2_without_G5 | 41 | 0.0581364 | 0.0469015 | 0.0375556 | -0.00640053 | -0.0113689 | -0.00266939 | 0.0138522 | -0.0429174 | 0.0212556 | 11 |

### drop_one_forward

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

| ladder_candidate | features | nrmse_all | nrmse_all_limit | nrmse_cold10 | nrmse_cold10_limit |
| --- | --- | --- | --- | --- | --- |
| M4 | 41 | 0.0581364 | 0.0597622 | 0.0375556 | 0.0399835 |

### group_contributions

| group | ladder_nrmse_all_pp | drop_one_nrmse_all_pp | ladder_nrmse_heat_pp | drop_one_nrmse_heat_pp | ladder_nrmse_cold10_pp | drop_one_nrmse_cold10_pp | ladder_peak_week_pp | drop_one_peak_week_pp | ladder_cold_spell_2018_pp | drop_one_cold_spell_2018_pp | ladder_cold_spell_2021_pp | drop_one_cold_spell_2021_pp | ladder_peak_week_mean_absolute_pp | drop_one_peak_week_mean_absolute_pp | ladder_peak_week_min_pp | drop_one_peak_week_min_pp | ladder_peak_week_max_pp | drop_one_peak_week_max_pp |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| G1 | -0.94293 | 0.268049 | -0.500879 | 0.147 | -0.768709 | 0.270182 | 3.38897 | -1.03976 | 6.89386 | -2.79815 | 6.61236 | -2.0699 | -2.05404 | 0.670847 | 1.83137 | -0.477547 | 6.33531 | -0.47538 |
| G2 | -0.0272332 | 0.0430963 | -0.0237322 | 0.0337776 | -0.0140096 | 0.0259332 | 0.00472886 | 0.0015755 | 0.00849772 | 0.0544906 | 0.00793588 | 0.0310125 | 0.000825803 | -0.00414412 | 0.00249115 | -0.0125096 | 0.0128502 | -0.00948644 |
| G3 | -0.122354 | 0.0496493 | -0.00681146 | -0.00674191 | -0.0704236 | -0.00753335 | -0.13358 | 0.0276322 | -0.131416 | -0.00310646 | 0.301059 | -0.237425 | 0.0895247 | -0.121501 | -0.125264 | 0.641377 | -0.184133 | -0.255134 |
| G4 | -0.668187 | 0.690694 | -0.480523 | 0.437544 | -0.263678 | 0.365537 | 0.105793 | -0.130917 | -3.80205 | 1.69136 | -1.44857 | -0.367179 | -0.657054 | 0.35823 | -0.0579839 | 0.232598 | -1.40763 | 0.0226419 |
| G5 | -0.137428 | 0.137428 | -0.0363703 | 0.0363703 | -0.0572124 | 0.0572124 | -0.155851 | 0.155851 | 0.0851865 | -0.0851865 | -2.26732 | 2.26732 | 0.0310685 | -0.0310685 | 0.298068 | -0.298068 | -0.787764 | 0.787764 |

## 5.2 Training-set variants

Setup: existing Result 6 R3 and within_window R4/R5 rows are copied unchanged in value. New all_other_years R4 uses every other available year in 2015-2023; new all_other_years R5 uses every other available year in 2015-2025. Windows: 2016-2023, then 2020-2023. Validation: whole-year leave-one-year-out. The frozen LIN2, target normalization, official volume split, annual rescaling and metrics are unchanged. Every variant in each window uses the same evaluation days and measured annual totals. All errors are fractions. No preference between training variants is stated.

### side_by_side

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

## 5.3 Weekend effects

Supplement to the [existing scope Result 4](tables/result-4/scope_statistics.csv); its Result section and tables are not edited. Setup: unchanged official-volume profile_part and rest, pooled over 2015-2021, using all gas days and separately June-August. Weekend effect = mean(Saturday/Sunday) / mean(Monday-Friday) - 1, without weather adjustment. Validation: descriptive statistic, not a model-skill estimate. Effects and references are fractions; differences are percentage points. The three unreviewed references are displayed only for comparison; no June-August profile_part reference is supplied, so that reference cell is blank.

### weekend_effects

| series | period | weekend_days | weekday_days | weekend_mean_gwh_day | weekday_mean_gwh_day | weekend_effect | reference | difference_pp |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| profile_part | all_days | 730 | 1827 | 315.658 | 328.082 | -0.0378673 | -0.04 | 0.213274 |
| profile_part | June-August | 183 | 461 | 71.7785 | 75.1041 | -0.0442805 |  |  |
| rest | all_days | 730 | 1827 | 151.533 | 181.815 | -0.166557 | -0.17 | 0.344266 |
| rest | June-August | 183 | 461 | 82.7052 | 112.607 | -0.265541 | -0.27 | 0.445888 |

## Unspecified, skipped

No computation skipped. The June-August profile_part reference is unspecified;
that reference cell is left blank, while its weekend effect is computed.
Item 5.3 is appended as a new scope-supplement Result, rather than editing
Result 4, to preserve every existing Result section and table as required.
Item 5.4 is superseded, not implemented.

## Existing files changed

- `docs/results.md`: append new Result sections only; existing bytes are retained.
- `docs/details.md`: append the separate package-2 run command.
- `docs/README.md`: add links to the new specification, report and tables.
- No source or test file that existed before package 2 was changed.

New files are the package-2 runner, its tests, this report and the Result 14-16
CSV tables. Items 5.1-5.3 only add reports; 5.4 is recorded as superseded.
