<div align="center">

# Hotel Pricing Human Algorithm Study

**Thesis study by Giagkos Kapetanakis comparing human hotel-pricing judgement with forecasting models.**

<p>
  <img alt="Python 3.12" src="https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white">
  <img alt="Jupyter Notebook" src="https://img.shields.io/badge/Jupyter-Notebook-F37626?style=for-the-badge&logo=jupyter&logoColor=white">
  <img alt="Forecasting" src="https://img.shields.io/badge/Forecasting-SARIMAX%20%2B%20ML-1f6feb?style=for-the-badge">
  <img alt="License MIT" src="https://img.shields.io/badge/License-MIT-2f855a?style=for-the-badge">
</p>

<p>
  This repository presents my thesis study on a practical hotel-pricing problem: when 2026 peak-season rates need to be estimated, how do controlled human decisions compare with algorithmic forecasts?
</p>

<p>
  <a href="code/hotel_pricing_decision_study.ipynb"><strong>Main notebook</strong></a> ·
  <a href="code/dissertation_results_package"><strong>Results package</strong></a> ·
  <a href="https://htmlpreview.github.io/?https://github.com/giagos/hotel-pricing-human-algorithm-study/blob/main/code/dissertation_results_package/github_showcase/interactive_performance_explorer.html"><strong>Interactive explorer</strong></a> ·
  <a href="code/dissertation_results_package/figures"><strong>Figures</strong></a> ·
  <a href="code/dissertation_results_package/tables"><strong>Tables</strong></a>
</p>

</div>

<p align="center">
  <img src="code/dissertation_results_package/github_showcase/README_THESIS_HERO.svg" alt="Hotel Pricing Human Algorithm Thesis Study by Giagkos Kapetanakis" width="920">
</p>

## Overview

This thesis project uses an anonymized augmented resort-hotel pricing and booking dataset to evaluate whether richer demand context improves pricing decisions. It compares:

- Human decision-study responses from 61 evaluated participants split into Group A and Group B.
- A naive same-week prior-year price benchmark.
- A calibrated strict daily SARIMAX model.
- A booking-informed random-forest uplift model using previous-year booking and demand signals.

The central finding is clear: the booking-informed machine-learning model achieves the lowest error, while the better-informed human group remains competitive and outperforms the main classical SARIMAX benchmark.

## GitHub Showcase

<p align="center">
  <a href="https://htmlpreview.github.io/?https://github.com/giagos/hotel-pricing-human-algorithm-study/blob/main/code/dissertation_results_package/github_showcase/interactive_performance_explorer.html">
    <img src="code/dissertation_results_package/github_showcase/README_WEEKLY_FORECAST_STRIP.svg" alt="Six-week peak-season forecast comparison" width="900">
  </a>
</p>

The front-page visuals are generated from the result tables, so they can be rebuilt when the analysis changes. GitHub READMEs do not run JavaScript charts inline, so the repository includes both README-safe SVG previews and a standalone interactive explorer:

| Asset | What it shows |
|---|---|
| [README thesis hero](code/dissertation_results_package/github_showcase/README_THESIS_HERO.svg) | Branded thesis-study overview with author name, weekly forecast story, and headline metrics. |
| [Weekly forecast strip](code/dissertation_results_package/github_showcase/README_WEEKLY_FORECAST_STRIP.svg) | Static GitHub-safe forecast comparison across the six 2026 target weeks. |
| [Performance story graphic](code/dissertation_results_package/github_showcase/README_PERFORMANCE_STORY.svg) | Custom ranking visual showing MAE and approximate revenue implications. |
| [Interactive performance explorer](https://htmlpreview.github.io/?https://github.com/giagos/hotel-pricing-human-algorithm-study/blob/main/code/dissertation_results_package/github_showcase/interactive_performance_explorer.html) | Standalone HTML explorer with toggleable forecast lines, hover tooltips, and MAE ranking bars. The source file is in [github_showcase](code/dissertation_results_package/github_showcase). |

<p align="center">
  <img src="code/dissertation_results_package/github_showcase/README_PERFORMANCE_STORY.svg" alt="Final forecasting performance story" width="900">
</p>

## At A Glance

| Area | Current result |
|---|---:|
| Best overall method | Booking-informed ML uplift model |
| Best model MAE | 9.23 |
| Best human benchmark | Group B human mean participant |
| Group B MAE | 12.37 |
| Main classical benchmark | Calibrated strict daily SARIMAX |
| SARIMAX MAE | 14.77 |
| Naive baseline MAE | 32.53 |
| Evaluated human participants | 61 |
| Booking-level rows | 12,042 |
| Daily room-night rows | 552 |
| Room-night validation rows | 59,392 |

## Headline Ranking

| Rank | Method or group | Type | MAE | RMSE | MAPE | Mean bias | Improvement vs naive |
|---:|---|---|---:|---:|---:|---:|---:|
| 1 | Booking-informed ML uplift model | Model | 9.23 | 9.34 | 2.33% | -9.23 | 71.63% |
| 2 | Group B human mean participant | Human | 12.37 | 14.13 | 3.12% | 10.90 | 61.97% |
| 3 | Calibrated strict daily SARIMAX model | Model | 14.77 | 15.17 | 3.72% | -14.77 | 54.60% |
| 4 | Naive benchmark | Model | 32.53 | 32.56 | 8.20% | -32.53 | 0.00% |
| 5 | Group A human mean participant | Human | 38.54 | 42.03 | 9.71% | -37.53 | -18.47% |

Negative mean bias means underpricing; positive mean bias means overpricing.

## Visual Results

| Weekly target versus predictions | Absolute error heatmap |
|---|---|
| <img src="code/dissertation_results_package/figures/FIGURE_03_WEEKLY_TARGET_VERSUS_PREDICTIONS.png" alt="Weekly target versus model and human predictions" width="430"> | <img src="code/dissertation_results_package/figures/FIGURE_04_ABSOLUTE_ERROR_HEATMAP.png" alt="Absolute error heatmap by week and method" width="430"> |

| Improvement versus naive | ML feature groups |
|---|---|
| <img src="code/dissertation_results_package/figures/FIGURE_14_IMPROVEMENT_VERSUS_NAIVE.png" alt="Improvement versus naive benchmark" width="430"> | <img src="code/dissertation_results_package/figures/FIGURE_13_ML_FEATURE_GROUP_IMPORTANCE.png" alt="ML feature group importance" width="430"> |

## Research Design

The forecasting task focuses on six peak-season weekly pricing windows in 2026. Historical seasons from 2023 to 2025 provide the modelling context, while the 2026 answer key is held out for evaluation.

The human study evaluates controlled participant responses under two information conditions. Group A substantially underprices the target period, while Group B performs better and slightly overprices on average. This supports the study argument that richer pricing context and better interpretation of demand conditions materially improve pricing accuracy.

## Data Framing

The working description for the hotel data is an anonymized augmented hotel pricing and booking dataset from a real resort-hotel context. It covers a seasonal adults-only resort profile using one room product: Junior Suite Sea View.

Important validation checks currently pass:

| Validation check | Result |
|---|---:|
| Hotel capacity | 120 rooms |
| Maximum occupied rooms | 120 |
| Occupancy exceeds capacity | False |
| Duplicate room-night bookings | 0 |
| Active months | May to October |
| Invalid adults-only records | 0 |
| Missing main modelling values | 0 |

## Methods

| Method | Role in the study |
|---|---|
| Descriptive analysis | Establishes hotel seasonality, occupancy, pricing, revenue, and validation checks. |
| Human decision-study scoring | Compares participant predictions against the held-out 2026 weekly answer key. |
| Naive benchmark | Copies the same week from 2025 into 2026 as a simple baseline. |
| Calibrated strict daily SARIMAX | Provides an interpretable classical time-series benchmark with direct future price signals removed. |
| Booking-informed ML uplift model | Predicts daily year-over-year public-rate uplift using calendar, season-position, prior-year pricing, occupancy, revenue, and booking-derived features. |

## Repository Map

| Path | Purpose |
|---|---|
| [code/hotel_pricing_decision_study.ipynb](code/hotel_pricing_decision_study.ipynb) | Main dissertation-style analysis notebook. |
| [code/data](code/data) | Submission-facing data, human responses, forecasts, diagnostics, and model outputs. |
| [code/dissertation_results_package](code/dissertation_results_package) | Generated result package containing tables, figures, and an Excel workbook. |
| [code/dissertation_results_package/tables](code/dissertation_results_package/tables) | CSV tables used for final analysis and reporting. |
| [code/dissertation_results_package/figures](code/dissertation_results_package/figures) | Static PNG figures for the dissertation and GitHub preview. |
| [code/dissertation_results_package/priority_tables](code/dissertation_results_package/priority_tables) | Most important tables copied into a smaller review folder. |
| [code/scripts](code/scripts) | Reproducibility and figure-generation scripts. |
| [code/do_not_upload_generation_files](code/do_not_upload_generation_files) | Audit-only generation/provenance material, not part of the submission-facing analysis. |
| [mis documents](mis%20documents) | Dissertation document material retained separately from the code workflow. |

## Core Data Files

| File | Rows | Columns | Role |
|---|---:|---:|---|
| [code/data/anonymized_augmented_booking_log.csv](code/data/anonymized_augmented_booking_log.csv) | 12,042 | 39 | Main booking-level analysis file. |
| [code/data/anonymized_augmented_daily_room_nights.csv](code/data/anonymized_augmented_daily_room_nights.csv) | 552 | 27 | Daily pricing, occupancy, revenue, and forecasting file. |
| [code/data/anonymized_augmented_room_night_log.csv](code/data/anonymized_augmented_room_night_log.csv) | 59,392 | 8 | Room-night occupancy validation file. |
| [code/data/forecasting_target_2026_answer_key.csv](code/data/forecasting_target_2026_answer_key.csv) | 1 | Multiple target-week fields | Held-out 2026 target prices used only for scoring. |
| [code/data/participant_responses.csv](code/data/participant_responses.csv) | Participant responses | Human decision-study predictions and context responses. |

## Reproducing The Results

The main workflow is contained in the notebook and the generated results-package script. A typical local run uses Python 3.12 with pandas, NumPy, SciPy, Matplotlib, Seaborn, statsmodels, scikit-learn, openpyxl, and Jupyter installed.

```powershell
cd code
python scripts/generate_dissertation_results_package.py
```

That script rebuilds the tables and figures under [code/dissertation_results_package](code/dissertation_results_package).

To rebuild the GitHub showcase assets used on this README front page:

```powershell
cd code
python scripts/generate_github_showcase_assets.py
```

## Academic Notes

- The 2026 answer key is used only for evaluation and should not be described as available to participants or model training.
- Weekly SARIMAX appears in the outputs as a diagnostic comparison, but the main classical benchmark is the calibrated strict daily SARIMAX model.
- The dataset should be described as anonymized augmented hotel pricing and booking data unless additional provenance evidence is added.
- Generated and provenance-only material is intentionally separated from the submission-facing analysis files.

## License

This repository is released under the [MIT License](LICENSE).