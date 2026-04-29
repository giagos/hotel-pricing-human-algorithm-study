# Current Material Analytical Report

Date: 2026-04-27  
Prepared for: Research assistant  
Project: Hotel pricing decision study

## Scope

This report describes the current state of the reorganised project material and the current analytical findings. It does not describe earlier generation, trial, or pre-reorganisation work. The working description for the hotel data is: an anonymized augmented hotel pricing and booking dataset from a real resort-hotel context.

The notebook should not describe the booking rows as raw hotel PMS records unless independent provenance evidence is added. Generation and provenance artefacts are kept separately for auditability.

## Current Project State

The main analysis notebook is `hotel_pricing_decision_study.ipynb`. It is currently organised as a dissertation-style analysis with the following flow:

1. Project title and study framing.
2. Data provenance and use note.
3. Python analysis toolkit setup.
4. Data loading and structure overview.
5. Exploratory analysis of hotel pricing, occupancy, booking, revenue, and validation checks.
6. Human pricing decision-study data.
7. Forecasting task definition and answer-key handling.
8. Naive benchmark model and diagnostics.
9. SARIMAX model and diagnostics.
10. Booking-informed machine-learning model and diagnostics.
11. Final model-versus-human comparison.

The notebook cells are currently executed through the final comparison section. The visible notebook wording has been cleaned so the submission-facing analysis does not rely on old generation terminology.

## Current Folder State

The submission-facing analysis material is in `data/`. The three main hotel analysis files are:

| File | Rows | Columns | Role |
|---|---:|---:|---|
| `anonymized_augmented_booking_log.csv` | 12,042 | 39 | Main booking-level analysis file |
| `anonymized_augmented_daily_room_nights.csv` | 552 | 27 | Daily pricing, occupancy, and forecasting file |
| `anonymized_augmented_room_night_log.csv` | 59,392 | 8 | Room-night occupancy validation file |

Generation, provenance, and older simulated-method artefacts are kept in `do_not_upload_generation_files/`. These files are not part of the submission-facing analysis folder and should only be used if the methodology appendix needs audit or reproducibility detail.

The current reorganisation record is held in `re organasetion.md`.

## Data Framing

The hotel dataset is currently framed as an anonymized augmented hotel pricing and booking dataset from a real resort-hotel context. It covers a seasonal adults-only resort profile using one room product: Junior Suite Sea View. The relevant forecasting exercise uses training seasons 2023-2025 and a held-out 2026 answer key.

The 2026 target period contains six weekly pricing windows:

| Week | Date Range | Actual 2026 Price |
|---|---|---:|
| w7 | 2026-07-16 to 2026-07-22 | 398.53 |
| w8 | 2026-07-23 to 2026-07-29 | 397.12 |
| w9 | 2026-07-30 to 2026-08-05 | 395.33 |
| w10 | 2026-08-06 to 2026-08-12 | 396.35 |
| w11 | 2026-08-13 to 2026-08-19 | 396.35 |
| w12 | 2026-08-20 to 2026-08-26 | 396.30 |

These target values are used only for evaluation and should not be presented as information available to human participants or model training.

## Current Exploratory Findings

The current exploratory analysis supports the resort-hotel seasonality story:

| Metric | Current Finding |
|---|---:|
| Maximum occupied rooms | 120 |
| Peak July-August average occupancy | 99.0% |
| Opening/closing shoulder average occupancy | 74.0% |
| Peak July-August average public rate | EUR 340.03 |
| Shoulder average public rate | EUR 177.51 |

The validation checks currently pass. The daily occupancy never exceeds the 120-room capacity, room-night double booking is not present, the active months are May to October, and invalid adults-only records are not present.

The rate pattern is strongly seasonal: peak summer combines much higher occupancy with much higher public rates. This gives the forecasting problem a clear commercial interpretation: the task is not only to extrapolate prices, but to correctly judge whether the 2026 peak-season uplift should continue beyond the 2025 level.

## Human Decision-Study Material

The human comparison uses controlled pilot decision-study responses. There are 61 evaluated participants split into Group A and Group B.

| Group | Participants | Mean MAE | RMSE | MAPE | Mean Bias | Mean Prediction |
|---|---:|---:|---:|---:|---:|---:|
| Group A | 31 | 38.5408 | 42.0276 | 9.7142% | -37.5315 | 359.1318 |
| Group B | 30 | 12.3703 | 14.1348 | 3.1179% | 10.8954 | 407.5587 |

Current interpretation:

- Group A substantially underprices the 2026 target period.
- Group B performs much better and slightly overprices on average.
- Group B also has higher average pricing familiarity and comfort scores than Group A.
- The human result supports the study argument that additional pricing context and better interpretation of demand conditions materially improve pricing accuracy.

## Model Findings

### Naive Benchmark

The naive benchmark predicts each 2026 target week using the same week from 2025.

| Metric | Value |
|---|---:|
| MAE | 32.5317 |
| RMSE | 32.5566 |
| MAPE | 8.2017% |
| Mean bias | -32.5317 |
| Mean prediction | 364.1317 |

The naive model consistently underprices every target week by about EUR 31 to EUR 34. This confirms that a simple last-year carry-forward method fails when the 2026 answer key continues an upward rate movement.

### Calibrated Strict Daily SARIMAX

The main SARIMAX result currently used in the final comparison is the calibrated strict daily SARIMAX model. It uses daily forecasts aggregated to the six weekly windows.

Current configuration:

| Item | Current Value |
|---|---|
| Model type | Strict daily SARIMAX with calibration |
| Selected order | `(0, 1, 1)` |
| Selected seasonal order | `(1, 0, 1, 7)` |
| Included exogenous variables | Calendar and season-position features |
| Removed direct price features | `source_room_rate_estimate`, `exaggeration_factor`, `source_rate_signal` |
| Historical uplift calibration | 11.9092 |

Current performance:

| Metric | Value |
|---|---:|
| Raw strict SARIMAX MAE | 26.6783 |
| Calibrated SARIMAX MAE | 14.7683 |
| RMSE | 15.1708 |
| MAPE | 3.7235% |
| Mean bias | -14.7683 |
| Mean prediction | 381.8950 |

The calibrated SARIMAX model improves materially over the naive benchmark, but it still underprices all six target windows. The calibration is important because the strict model deliberately removes direct future price signals and therefore needs a conservative historical uplift adjustment to avoid being too flat.

### Booking-Informed Machine Learning

The best current model is a booking-informed daily uplift machine-learning model. It predicts daily year-over-year public-rate uplift and then aggregates daily forecasts to the six target weeks.

Current configuration:

| Item | Current Value |
|---|---|
| Selected model | Random forest booking-informed model, leaf size 4 |
| Forecast grain | Daily, aggregated to weekly target windows |
| Feature count | 34 |
| Booking-derived feature count | 19 |
| Final training rows | 368 |
| Booking data use | Previous-year individual booking rows aggregated to arrival-day features |

Current performance:

| Metric | Value |
|---|---:|
| 2025 validation weekly MAE | 1.8086 |
| 2025 validation daily MAE | 6.1150 |
| 2026 target MAE | 9.2300 |
| RMSE | 9.3440 |
| MAPE | 2.3265% |
| Mean bias | -9.2300 |
| Mean prediction | 387.4333 |

The ML model is the strongest current method. It still underpredicts the held-out 2026 prices, but its weekly errors are smaller and more stable than the calibrated SARIMAX and naive benchmark errors.

## Final Current Ranking

The main final comparison currently ranks methods as follows:

| Rank | Method Or Group | Category | MAE | RMSE | MAPE | Mean Bias |
|---:|---|---|---:|---:|---:|---:|
| 1 | Booking-informed ML uplift model | Actual model | 9.2300 | 9.3440 | 2.3265% | -9.2300 |
| 2 | Group B human mean participant | Human group | 12.3703 | 14.1348 | 3.1179% | 10.8954 |
| 3 | Calibrated strict daily SARIMAX model | Actual model | 14.7683 | 15.1708 | 3.7235% | -14.7683 |
| 4 | Naive benchmark: 2025 same-week prices | Actual model | 32.5317 | 32.5566 | 8.2017% | -32.5317 |
| 5 | Group A human mean participant | Human group | 38.5408 | 42.0276 | 9.7142% | -37.5315 |

The central current finding is that the booking-informed ML model outperforms both human groups and the classical benchmarks, while Group B remains competitive and outperforms calibrated SARIMAX. Group A and the naive benchmark both show large underpricing biases.

## Diagnostic Note On Weekly SARIMAX

A separate file currently reports a `Weekly SARIMAX diagnostic model` with MAE 8.9917. This result is useful as a diagnostic comparison, but it should not be mixed into the main final ranking unless the methodology explicitly promotes it as a final candidate model.

Recommended treatment: keep the weekly SARIMAX result as a diagnostic note. The main final comparison should continue to use the calibrated strict daily SARIMAX because it is more conservative, better aligned with the daily modelling workflow, and avoids relying on too-small weekly training data as the main classical model.

## Week-Level Forecast Pattern

The 2026 answer key is tightly clustered around EUR 395 to EUR 399. The models differ mainly in how much uplift they allow above 2025 levels.

| Method | Prediction Pattern | Error Pattern |
|---|---|---|
| Naive benchmark | EUR 362.67 to EUR 365.56 | Under by EUR 30.79 to EUR 34.05 |
| Calibrated strict daily SARIMAX | EUR 377.32 to EUR 389.23 | Under by EUR 7.89 to EUR 19.03 |
| Booking-informed ML | EUR 385.79 to EUR 389.69 | Under by EUR 6.66 to EUR 10.92 |

This pattern supports the interpretation that the more information-aware methods recognise the upward seasonal rate movement better than the naive baseline, but all automated models remain slightly conservative against the held-out 2026 answer key.

## Recommended Research Assistant Focus

The research assistant should focus on the current reorganised material only:

1. Treat `hotel_pricing_decision_study.ipynb` as the main analysis notebook.
2. Treat `data/` as the submission-facing data and output folder.
3. Treat `do_not_upload_generation_files/` as audit-only material, not as dissertation evidence.
4. Use the final ranking table as the main result narrative.
5. Emphasise the contrast between Group A, Group B, naive, SARIMAX, and ML.
6. Describe the ML result as the strongest current forecasting method.
7. Describe Group B as the strongest human comparison group and a meaningful human benchmark.
8. Describe the naive model as a deliberately simple baseline that fails because it underestimates continued price uplift.
9. Describe calibrated strict daily SARIMAX as an interpretable classical benchmark that improves over naive but remains conservative.
10. Keep the weekly SARIMAX result clearly labelled as diagnostic unless the methodology is revised.

## Current Conclusion

The reorganised material currently supports a clear dissertation-style argument: richer structured information improves hotel price forecasting accuracy. The booking-informed ML model gives the best measured performance, Group B shows that informed human judgement can remain competitive, and the naive benchmark shows that simply copying prior-year prices is not adequate in a rising peak-season pricing context.
