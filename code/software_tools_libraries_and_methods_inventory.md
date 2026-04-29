# Software, Tools, Libraries, Languages, And Methods Inventory

Date: 2026-04-27  
Project: Hotel Pricing Decision Study  
Purpose: Academic inventory of the software environment, programming languages, file formats, libraries, analytical tools, statistical methods, modelling methods, and generated artefacts used in the current dissertation analysis workflow.

## 1. Computing Environment

| Item | Exact detail used in the project |
|---|---|
| Operating system | Microsoft Windows 10, platform string `Windows-10-10.0.19045-SP0` |
| Workspace path | `d:\Desktop\desertetion nyc\desertetion\code` |
| Primary Python executable | `F:\Python\python.exe` |
| Python version | Python `3.12.8` |
| Python distribution | Anaconda build of Python, reported as `3.12.8 Anaconda` |
| Notebook environment | Jupyter Notebook / IPython kernel used through VS Code |
| Main notebook | `hotel_pricing_decision_study.ipynb` |
| Primary results package folder | `dissertation_results_package` |
| Primary reproducible package generator | `scripts/generate_dissertation_results_package.py` |
| Attempted enhanced-figure generator | `scripts/generate_beautiful_plotly_figures.py` |

## 2. Development And Execution Tools

| Tool | Role in project | Academic acknowledgement wording |
|---|---|---|
| Visual Studio Code | Main code and notebook editing environment | The analysis was developed and organised in Visual Studio Code. |
| GitHub Copilot Chat | AI-assisted coding and workflow support inside VS Code | GitHub Copilot Chat was used as an AI-assisted programming aid to help organise files, generate analysis code, produce tables, and document the workflow. Outputs were checked against generated data files. |
| Jupyter Notebook | Interactive computational notebook format for analysis and visualisation | The main analysis was implemented and executed in a Jupyter Notebook. |
| Python interpreter | Main execution engine for analysis scripts and notebook cells | Python was used as the primary analysis language. |
| Windows PowerShell | Command-line execution and environment checking | PowerShell was used to run Python scripts and inspect files in the Windows environment. |
| VS Code Notebook tools | Cell execution, notebook editing, and notebook inspection | VS Code notebook tools were used to execute and update the notebook. |
| Python package manager / pip | Package and environment inspection | `pip` was used to inspect whether packages such as `kaleido` were installed in the active interpreter. |

## 3. Programming, Markup, And Data Languages Used

| Language or format | Used for | Files or examples |
|---|---|---|
| Python | Data loading, cleaning, analysis, statistical testing, forecasting, model comparison, figure generation, and package generation | `hotel_pricing_decision_study.ipynb`, `scripts/generate_dissertation_results_package.py`, `scripts/generate_beautiful_plotly_figures.py` |
| Markdown | Research notes, reorganisation log, current-state analytical report, package README files, and this inventory | `research_assistant_current_material_report.md`, `re organasetion.md`, `software_tools_libraries_and_methods_inventory.md` |
| Jupyter Notebook JSON | Notebook storage format for mixed code, markdown, and outputs | `hotel_pricing_decision_study.ipynb` |
| CSV | Primary tabular data and output format | `data/*.csv`, `dissertation_results_package/tables/*.csv` |
| XLSX / Excel workbook | Source spreadsheet support and compiled output workbook | `data/Βιβλίο1.xlsx`, `dissertation_results_package/dissertation_results_tables.xlsx` |
| PNG | Static figure output format | `dissertation_results_package/figures/*.png` |
| HTML | Intended interactive Plotly figure output format in enhanced figure script | `scripts/generate_beautiful_plotly_figures.py` targets `.html` outputs |
| PowerShell command language | Local command execution and environment checks | Commands run in the VS Code terminal |

## 4. Direct Python Standard-Library Modules Used

These are part of Python itself and do not require separate installation, but they should be acknowledged as software components used in the workflow.

| Module | Imported as | Used in | Role |
|---|---|---|---|
| `__future__.annotations` | `from __future__ import annotations` | Python scripts | Allows postponed evaluation of type annotations for cleaner modern Python typing. |
| `pathlib` | `from pathlib import Path` | Notebook and scripts | Cross-platform filesystem path handling. |
| `warnings` | `import warnings` | Notebook | Suppression/management of expected future warnings and convergence warnings. |
| `math` | `import math` | Results package script | Square roots and mathematical calculations such as RMSE. |
| `random` | `import random` | Generation/provenance script in `do_not_upload_generation_files` | Reproducible sampling during the original data-generation/audit workflow. |
| `shutil` | `import shutil` | Results package script | Imported in the package script; no major analytical role in the final tables. |

## 5. Direct Third-Party Python Libraries Used

| Library | Import name used | Version in active interpreter | Used for | Where used |
|---|---|---:|---|---|
| pandas | `import pandas as pd` | `2.3.3` | Dataframes, CSV loading, joins, grouping, aggregation, reshaping, table export | Notebook and both scripts |
| NumPy | `import numpy as np` | `1.26.4` | Numerical arrays, trigonometric seasonal features, random number generator, vectorised calculations | Notebook and scripts |
| SciPy | `from scipy import stats` | `1.16.3` | Statistical tests, correlations, t-tests, Mann-Whitney U tests, t-distribution p-values | Notebook and results package script |
| Matplotlib | `import matplotlib`, `import matplotlib.pyplot as plt` | `3.10.8` | Static figure generation, PNG export, figure styling | Notebook and results package script |
| Seaborn | `import seaborn as sns` | `0.13.2` | Statistical visualisation, line charts, boxplots, heatmaps, bar charts | Notebook and results package script |
| statsmodels | `from statsmodels.tsa.statespace.sarimax import SARIMAX` | `0.14.2` | SARIMAX time-series modelling | Notebook |
| statsmodels warning tools | `from statsmodels.tools.sm_exceptions import ConvergenceWarning` | `0.14.2` | Handling SARIMAX convergence warnings | Notebook |
| scikit-learn | `sklearn` package | `1.8.0` | Machine-learning models, pipelines, scaling, cloning, permutation feature importance | Notebook and results package script |
| scikit-learn Random Forest | `from sklearn.ensemble import RandomForestRegressor` | `1.8.0` | Main booking-informed ML model and no-booking comparison model | Notebook and results package script |
| scikit-learn Gradient Boosting | `from sklearn.ensemble import GradientBoostingRegressor` | `1.8.0` | Candidate ML model during tuning | Notebook |
| scikit-learn HistGradientBoosting | `from sklearn.ensemble import HistGradientBoostingRegressor` | `1.8.0` | Candidate ML model during tuning | Notebook |
| scikit-learn Ridge | `from sklearn.linear_model import Ridge` | `1.8.0` | Candidate linear ML/regression benchmark | Notebook |
| scikit-learn Pipeline | `from sklearn.pipeline import Pipeline` | `1.8.0` | Model pipeline construction for candidate estimators | Notebook |
| scikit-learn StandardScaler | `from sklearn.preprocessing import StandardScaler` | `1.8.0` | Feature scaling in candidate linear/pipeline models | Notebook |
| scikit-learn clone | `from sklearn.base import clone` | `1.8.0` | Cloning candidate estimators during tuning | Notebook |
| scikit-learn permutation importance | `from sklearn.inspection import permutation_importance` | `1.8.0` | Feature importance for ML interpretation | Notebook |
| Plotly Express | `import plotly.express as px` | `5.24.1` | Attempted enhanced interactive/statistical figures | `scripts/generate_beautiful_plotly_figures.py` |
| Plotly Graph Objects | `import plotly.graph_objects as go` | `5.24.1` | Attempted enhanced figure layout and export | `scripts/generate_beautiful_plotly_figures.py` |
| openpyxl | Package used by pandas Excel writer | `3.1.5` | Excel workbook output support | Results package workbook generation |
| Jupyter | `jupyter` package | `1.0.0` | Notebook ecosystem support | Notebook workflow |
| IPython kernel | `ipykernel` package | `6.28.0` | Notebook kernel execution | Notebook workflow |
| Notebook | `notebook` package | `7.2.2` | Jupyter notebook support | Notebook workflow |
| Kaleido | `kaleido` package | Not installed in `F:\Python\python.exe` | Required for Plotly static PNG export | Plotly PNG export attempted but not completed |

## 6. Important Dependency Note: Plotly And Kaleido

Plotly itself is installed in the active interpreter as version `5.24.1`. However, static image export from Plotly requires the `kaleido` package. The active Python executable `F:\Python\python.exe` reported `kaleido=NOT INSTALLED`. Therefore, the enhanced Plotly script was created, but static Plotly PNG generation could not be completed in that interpreter at the time of this inventory.

Academic wording if discussing this: Plotly was used to prepare an enhanced figure-generation script, but the final confirmed static PNG package was produced with Matplotlib and Seaborn because the active interpreter did not contain the Plotly image-export dependency `kaleido`.

## 7. Statistical And Analytical Methods Used

| Method | Software implementation | Purpose in dissertation workflow |
|---|---|---|
| Descriptive statistics | pandas, NumPy | Counts, means, medians, standard deviations, percentiles, missing values, and validation summaries. |
| Grouped aggregation | pandas `groupby`, `agg` | Monthly, weekly, seasonal, participant-group, and model-summary tables. |
| Pivoting and reshaping | pandas `pivot`, `melt`, merge operations | Week-level prediction tables, heatmap source tables, group summaries. |
| Missing-value checks | pandas `isna` | Dataset validation and modelling-variable completeness checks. |
| Duplicate checks | pandas `duplicated` | Room-night duplicate booking validation. |
| Capacity validation | pandas comparisons | Confirmed occupied rooms do not exceed 120-room hotel capacity. |
| Seasonal feature engineering | NumPy sine/cosine functions | Calendar seasonality features for SARIMAX and ML models. |
| Pearson correlation | `scipy.stats.pearsonr` | Relationship between familiarity/comfort scores and MAE/bias. |
| Spearman rank correlation | `scipy.stats.spearmanr` | Non-parametric relationship between familiarity/comfort scores and MAE/bias. |
| Independent-samples t-test | `scipy.stats.ttest_ind` | Group A vs Group B statistical comparison. |
| Mann-Whitney U test | `scipy.stats.mannwhitneyu` | Non-parametric Group A vs Group B comparison. |
| Cohen's d | Custom calculation using pandas/NumPy | Standardised effect size for group differences. |
| Cliff's delta | Custom calculation using Python loops/NumPy arrays | Non-parametric effect-size estimate for group differences. |
| Bootstrap confidence interval | NumPy random generator | 95% confidence interval for mean differences. |
| Ordinary least squares regression | NumPy linear algebra | Simple regression of participant MAE on group, familiarity, comfort, and interaction terms. |
| RMSE calculation | NumPy and Python `math.sqrt` | Model and participant error evaluation. |
| MAPE calculation | pandas/NumPy | Percentage error evaluation. |
| MAE calculation | pandas/NumPy | Main ranking metric for models and human groups. |
| Bias calculation | pandas/NumPy | Mean signed error; negative means underpricing, positive means overpricing. |

## 8. Forecasting And Modelling Methods Used

| Model or method | Software implementation | Role in study |
|---|---|---|
| Naive same-week benchmark | pandas calculations | Predicted each 2026 target week using the same week in 2025. Used as simple baseline. |
| Weekly SARIMAX diagnostic | statsmodels `SARIMAX` | Diagnostic classical time-series model based on weekly high-season prices. Kept separate because of small weekly training sample. |
| Raw strict daily SARIMAX | statsmodels `SARIMAX` | Daily classical time-series model with calendar/season exogenous variables and direct price features removed. |
| Calibrated strict daily SARIMAX | statsmodels `SARIMAX` plus pandas/NumPy calibration | Main classical benchmark. Adds conservative historical uplift calibration to raw strict SARIMAX. |
| Booking-informed ML uplift model | scikit-learn `RandomForestRegressor` | Main best-performing model; predicts daily year-over-year public-rate uplift using calendar, season-position, lagged daily signals, and previous-year booking-derived features. |
| ML without booking features | scikit-learn `RandomForestRegressor` | Robustness/sensitivity comparison to evaluate the contribution of booking-derived features. |
| Candidate Random Forest models | scikit-learn `RandomForestRegressor` | ML tuning candidates. |
| Candidate Gradient Boosting models | scikit-learn `GradientBoostingRegressor` | ML tuning candidates. |
| Candidate Histogram Gradient Boosting models | scikit-learn `HistGradientBoostingRegressor` | ML tuning candidates. |
| Candidate Ridge regression model | scikit-learn `Ridge`, `Pipeline`, `StandardScaler` | Linear/pipeline comparison candidate. |
| Permutation feature importance | scikit-learn `permutation_importance` | Interpretation of ML model features. |

## 9. Visualisation Tools Used

| Tool | Version | Output role |
|---|---:|---|
| Matplotlib | `3.10.8` | Base plotting and static PNG export. |
| Seaborn | `0.13.2` | Statistical charts including line charts, bar charts, heatmaps, scatterplots, and boxplots. |
| Plotly Express | `5.24.1` | Attempted enhanced plotting script for more polished/interactive figures. |
| Plotly Graph Objects | `5.24.1` | Attempted enhanced figure layout and styling. |
| Kaleido | Not installed in active interpreter | Required for Plotly PNG export; not available at time of execution. |

## 10. Figure Types Produced Or Scripted

| Figure type | Library used for confirmed output | Purpose |
|---|---|---|
| Monthly occupancy by year | Seaborn/Matplotlib | Demonstrates seasonality in hotel occupancy. |
| Monthly public rate by year | Seaborn/Matplotlib | Demonstrates seasonal price structure. |
| Weekly public rate by year | Seaborn/Matplotlib | Shows rate movement through the operating season. |
| Weekly occupancy by year | Seaborn/Matplotlib | Shows occupancy movement through the operating season. |
| Weekly target versus predictions | Seaborn/Matplotlib | Compares target prices with Naive, SARIMAX, ML, Group A, and Group B. |
| Absolute error heatmap | Seaborn/Matplotlib | Shows method-week error concentration. |
| Signed error chart | Seaborn/Matplotlib | Shows underpricing and overpricing patterns. |
| Final MAE ranking | Seaborn/Matplotlib | Displays comparative model/human performance. |
| Mean bias ranking | Seaborn/Matplotlib | Displays systematic underpricing/overpricing. |
| Participant MAE boxplot with points | Seaborn/Matplotlib | Shows Group A vs Group B participant-level dispersion. |
| Participant bias boxplot with points | Seaborn/Matplotlib | Shows participant-level bias distribution. |
| Familiarity vs MAE scatterplot | Seaborn/Matplotlib | Shows association between familiarity and error. |
| Comfort vs MAE scatterplot | Seaborn/Matplotlib | Shows association between comfort and error. |
| Raw versus calibrated SARIMAX line chart | Seaborn/Matplotlib | Justifies calibrated SARIMAX as the main classical benchmark. |
| Raw vs calibrated SARIMAX MAE bar chart | Seaborn/Matplotlib | Compares SARIMAX improvement after calibration. |
| ML top feature importance chart | Seaborn/Matplotlib | Interprets ML model drivers. |
| ML feature-group importance chart | Seaborn/Matplotlib | Summarises importance by feature class. |
| Improvement versus naive chart | Seaborn/Matplotlib | Shows percentage improvement relative to baseline. |
| Approximate revenue implication chart | Seaborn/Matplotlib | Translates pricing errors into approximate revenue meaning. |

## 11. Data Input Files Used

| File | Format | Role |
|---|---|---|
| `data/anonymized_augmented_booking_log.csv` | CSV | Main booking-level hotel analysis file. |
| `data/anonymized_augmented_daily_room_nights.csv` | CSV | Daily hotel occupancy, public-rate, ADR, revenue, and modelling file. |
| `data/anonymized_augmented_room_night_log.csv` | CSV | Room-night validation file. |
| `data/forecasting_training_prices.csv` | CSV | Historical 2023-2025 target-window training prices, ADR, and occupancy. |
| `data/forecasting_target_2026_answer_key.csv` | CSV | Held-out 2026 target prices for scoring. |
| `data/participant_responses.csv` | CSV | Human participant response file. |
| `data/participant_response_evaluation.csv` | CSV | Participant-level scoring file. |
| `data/participant_weekly_errors.csv` | CSV | Participant-week error detail. |
| `data/human_group_performance_summary.csv` | CSV | Group A and Group B performance summary. |
| `data/human_weekly_group_summary.csv` | CSV | Week-level Group A and Group B mean predictions/errors. |
| `data/human_strategy_counts.csv` | CSV | Human strategy-count summary. |
| `data/study_strategy_options.csv` | CSV | Strategy option support file. |
| `data/participant_decision_template.csv` | CSV | Human research instrument template. |
| `data/tui_blue_lindos_bay_rates_simplified.csv` | CSV | Source rate-band reference file retained in data folder. |
| `data/Βιβλίο1.xlsx` | XLSX | Spreadsheet file retained in data folder. |

## 12. Model Output Files Used

| File | Role |
|---|---|
| `data/actual_naive_benchmark_predictions.csv` | Week-level naive predictions and errors. |
| `data/actual_naive_benchmark_summary.csv` | Naive benchmark summary metrics. |
| `data/actual_naive_backtest_predictions.csv` | Naive diagnostic backtest predictions. |
| `data/actual_naive_backtest_summary.csv` | Naive diagnostic backtest summary. |
| `data/actual_naive_diagnostic_weekly_history.csv` | Naive diagnostic weekly historical data. |
| `data/actual_naive_vs_human_comparison.csv` | Naive versus human comparison file. |
| `data/actual_sarimax_predictions.csv` | Weekly SARIMAX diagnostic predictions. |
| `data/actual_sarimax_summary.csv` | Weekly SARIMAX diagnostic summary. |
| `data/actual_sarimax_tuning_results.csv` | Weekly SARIMAX tuning results. |
| `data/actual_sarimax_backtest_daily_predictions.csv` | SARIMAX backtest daily predictions. |
| `data/actual_sarimax_backtest_weekly_predictions.csv` | SARIMAX backtest weekly predictions. |
| `data/actual_sarimax_calibrated_2026_daily_forecast.csv` | SARIMAX calibrated 2026 daily forecast file. |
| `data/actual_strict_daily_sarimax_raw_predictions.csv` | Raw strict daily SARIMAX weekly predictions. |
| `data/actual_strict_daily_sarimax_raw_summary.csv` | Raw strict daily SARIMAX summary. |
| `data/actual_strict_daily_sarimax_predictions.csv` | Strict daily SARIMAX predictions. |
| `data/actual_strict_daily_sarimax_summary.csv` | Strict daily SARIMAX summary. |
| `data/actual_strict_daily_sarimax_tuning_results.csv` | Strict daily SARIMAX tuning results. |
| `data/actual_strict_daily_sarimax_2026_daily_forecast.csv` | Strict daily SARIMAX 2026 daily forecast. |
| `data/actual_calibrated_strict_daily_sarimax_predictions.csv` | Calibrated strict daily SARIMAX predictions. |
| `data/actual_calibrated_strict_daily_sarimax_summary.csv` | Calibrated strict daily SARIMAX summary. |
| `data/actual_daily_sarimax_predictions.csv` | Earlier daily SARIMAX prediction file. |
| `data/actual_daily_sarimax_summary.csv` | Earlier daily SARIMAX summary file. |
| `data/actual_daily_sarimax_tuning_results.csv` | Earlier daily SARIMAX tuning file. |
| `data/actual_daily_sarimax_2026_daily_forecast.csv` | Earlier daily SARIMAX daily forecast file. |
| `data/actual_ml_predictions.csv` | Week-level booking-informed ML predictions and errors. |
| `data/actual_ml_summary.csv` | Booking-informed ML summary metrics. |
| `data/actual_ml_tuning_results.csv` | ML tuning results. |
| `data/actual_ml_feature_importance.csv` | ML feature-importance results. |
| `data/actual_ml_booking_daily_features.csv` | Aggregated booking-derived daily features. |
| `data/actual_ml_previous_year_booking_features.csv` | Previous-year booking-feature frame. |
| `data/actual_ml_backtest_daily_predictions.csv` | ML daily backtest predictions. |
| `data/actual_ml_backtest_weekly_predictions.csv` | ML weekly backtest predictions. |
| `data/actual_ml_2026_daily_forecast.csv` | ML 2026 daily forecast. |
| `data/actual_model_vs_human_comparison.csv` | Final model-versus-human comparison. |
| `data/actual_weekly_sarimax_vs_human_comparison.csv` | Weekly SARIMAX diagnostic versus human comparison. |

## 13. Generated Dissertation Results Package Files

| Output type | Location | Description |
|---|---|---|
| CSV tables | `dissertation_results_package/tables/*.csv` | Main generated table package. |
| Priority CSV tables | `dissertation_results_package/priority_tables/*.csv` | Copies of the most important tables requested first. |
| Excel workbook | `dissertation_results_package/dissertation_results_tables.xlsx` | Combined workbook of generated result tables. |
| Static figures | `dissertation_results_package/figures/*.png` | Confirmed static PNG figure package generated with Matplotlib/Seaborn. |
| Package manifest | `dissertation_results_package/PACKAGE_MANIFEST.csv` | List of generated package outputs. |
| Package README | `dissertation_results_package/README_RESULTS_PACKAGE.md` | Notes explaining the package. |

## 14. Generated Tables In The Results Package

| Table file | Purpose |
|---|---|
| `DATASET_STRUCTURE_AND_VALIDATION.csv` | Dataset structure and validation table. |
| `DATASET_VALIDATION_METRICS.csv` | Individual validation metric summary. |
| `MONTHLY_OCCUPANCY_AND_RATE_BY_YEAR.csv` | Monthly occupancy/rate/revenue by year. |
| `PEAK_VS_SHOULDER_SUMMARY.csv` | Peak, shoulder, and full-season comparison. |
| `WEEKLY_SEASONAL_RATE_OCCUPANCY_BY_YEAR.csv` | Weekly seasonal occupancy and rate by year. |
| `TARGET_WEEK_CONTEXT_2026.csv` | Context for w7-w12 2026 target weeks. |
| `WEEK_LEVEL_PREDICTIONS_AND_ERRORS.csv` | Main week-level prediction and error evidence table. |
| `FINAL_MODEL_HUMAN_RANKING.csv` | Final performance ranking table. |
| `IMPROVEMENT_VERSUS_NAIVE.csv` | Improvement over naive benchmark. |
| `PARTICIPANT_LEVEL_RESULTS.csv` | Participant-level human results. |
| `HUMAN_GROUP_DISTRIBUTION_SUMMARY.csv` | Human group distribution summary. |
| `HUMAN_GROUP_STATISTICAL_COMPARISON.csv` | Group A vs Group B statistical tests and effect sizes. |
| `HUMAN_CONTEXT_SCORE_RELATIONSHIPS.csv` | Familiarity/comfort correlation analysis. |
| `HUMAN_CONTEXT_SCORE_REGRESSION.csv` | Regression of MAE on group/familiarity/comfort. |
| `MODEL_CONFIGURATION_SUMMARY.csv` | Model configuration and role summary. |
| `MODEL_PERFORMANCE_FULL.csv` | Full model performance summary. |
| `SARIMAX_SPECIFIC_ANALYSIS.csv` | SARIMAX order, features, calibration, and metrics. |
| `ML_MODEL_FEATURE_IMPORTANCE.csv` | ML feature importances. |
| `ML_FEATURE_GROUP_IMPORTANCE.csv` | ML feature importance by feature group. |
| `ML_WITHOUT_BOOKING_FEATURES_COMPARISON.csv` | ML with versus without booking-derived features. |
| `ML_WITHOUT_BOOKING_FEATURES_WEEKLY_PREDICTIONS.csv` | Week-level no-booking ML predictions. |
| `ROBUSTNESS_CHECKS.csv` | Robustness and sensitivity ranking checks. |
| `APPROXIMATE_REVENUE_IMPLICATION.csv` | Approximate revenue implication of pricing errors. |

## 15. Generated Figure Files In The Results Package

| Figure file | Description |
|---|---|
| `FIGURE_01_MONTHLY_OCCUPANCY_BY_YEAR.png` | Monthly average occupancy by year. |
| `FIGURE_02_MONTHLY_PUBLIC_RATE_BY_YEAR.png` | Monthly average public rate by year. |
| `FIGURE_01C_WEEKLY_PUBLIC_RATE_BY_YEAR.png` | Weekly average public rate across season by year. |
| `FIGURE_01D_WEEKLY_OCCUPANCY_BY_YEAR.png` | Weekly average occupancy across season by year. |
| `FIGURE_03_WEEKLY_TARGET_VERSUS_PREDICTIONS.png` | Target prices versus predictions. |
| `FIGURE_04_ABSOLUTE_ERROR_HEATMAP.png` | Absolute error heatmap. |
| `FIGURE_04B_SIGNED_ERROR_BY_WEEK_AND_METHOD.png` | Signed error by method and week. |
| `FIGURE_05_FINAL_MAE_RANKING.png` | Final MAE ranking. |
| `FIGURE_06_MEAN_BIAS_BY_METHOD_GROUP.png` | Mean bias by method/group. |
| `FIGURE_07_PARTICIPANT_MAE_DISTRIBUTION_BY_GROUP.png` | Participant MAE distribution by group. |
| `FIGURE_08_PARTICIPANT_BIAS_DISTRIBUTION_BY_GROUP.png` | Participant bias distribution by group. |
| `FIGURE_09_FAMILIARITY_SCORE_VERSUS_MAE.png` | Familiarity score versus MAE. |
| `FIGURE_10_COMFORT_SCORE_VERSUS_MAE.png` | Comfort score versus MAE. |
| `FIGURE_11_RAW_VERSUS_CALIBRATED_SARIMAX.png` | Raw SARIMAX versus calibrated SARIMAX and target. |
| `FIGURE_11B_SARIMAX_RAW_CALIBRATED_MAE.png` | Raw versus calibrated SARIMAX MAE. |
| `FIGURE_12_ML_TOP_15_FEATURE_IMPORTANCES.png` | Top 15 ML feature importances. |
| `FIGURE_13_ML_FEATURE_GROUP_IMPORTANCE.png` | ML feature importance by group. |
| `FIGURE_14_IMPROVEMENT_VERSUS_NAIVE.png` | Improvement over naive benchmark. |
| `FIGURE_15_APPROXIMATE_REVENUE_IMPLICATION.png` | Approximate revenue implication. |

## 16. AI Assistance Disclosure

Recommended academic disclosure wording:

> GitHub Copilot Chat was used as an AI-assisted programming tool within Visual Studio Code to help structure the Python analysis workflow, generate reproducible scripts, organise result tables and figures, and draft project documentation. Analytical outputs were generated from the project CSV files using Python libraries including pandas, NumPy, SciPy, statsmodels, scikit-learn, Matplotlib, and Seaborn. The researcher remains responsible for methodological decisions, interpretation, verification, and final written claims.

## 17. Suggested Software Citation Wording

The following wording can be adapted into a methodology appendix or acknowledgements section:

> The analysis was conducted in Python 3.12.8 using pandas 2.3.3 for data manipulation, NumPy 1.26.4 for numerical computation, SciPy 1.16.3 for statistical testing, statsmodels 0.14.2 for SARIMAX time-series modelling, scikit-learn 1.8.0 for machine-learning models and permutation feature importance, and Matplotlib 3.10.8 with Seaborn 0.13.2 for visualisation. Jupyter Notebook and Visual Studio Code were used as the computational and editing environment. Excel-format outputs were written using openpyxl 3.1.5 through pandas. Plotly 5.24.1 was used to script enhanced figure prototypes, although confirmed static PNG outputs were generated with Matplotlib and Seaborn because the active Python interpreter did not include Kaleido for Plotly static image export.

## 18. Recommended Bibliographic References To Include

These are standard references for the major open-source tools and methods. Format them according to the required university referencing style.

| Tool or method | Recommended reference |
|---|---|
| Python | Van Rossum, G. and Drake, F. L. Python language reference / Python Software Foundation documentation. |
| pandas | McKinney, W. (2010). Data Structures for Statistical Computing in Python. Proceedings of the 9th Python in Science Conference. |
| NumPy | Harris, C. R. et al. (2020). Array programming with NumPy. Nature, 585, 357-362. |
| SciPy | Virtanen, P. et al. (2020). SciPy 1.0: fundamental algorithms for scientific computing in Python. Nature Methods, 17, 261-272. |
| Matplotlib | Hunter, J. D. (2007). Matplotlib: A 2D Graphics Environment. Computing in Science & Engineering, 9(3), 90-95. |
| Seaborn | Waskom, M. L. (2021). seaborn: statistical data visualization. Journal of Open Source Software, 6(60), 3021. |
| scikit-learn | Pedregosa, F. et al. (2011). Scikit-learn: Machine Learning in Python. Journal of Machine Learning Research, 12, 2825-2830. |
| statsmodels | Seabold, S. and Perktold, J. (2010). statsmodels: Econometric and statistical modeling with Python. Proceedings of the 9th Python in Science Conference. |
| Plotly | Plotly Technologies Inc. Collaborative data science / Plotly Python documentation. |
| Jupyter | Kluyver, T. et al. (2016). Jupyter Notebooks: a publishing format for reproducible computational workflows. |
| SARIMAX / ARIMA modelling | Box, G. E. P., Jenkins, G. M., Reinsel, G. C. and Ljung, G. M. Time Series Analysis: Forecasting and Control. |
| Random forest | Breiman, L. (2001). Random Forests. Machine Learning, 45, 5-32. |
| Mann-Whitney U test | Mann, H. B. and Whitney, D. R. (1947). On a Test of Whether one of Two Random Variables is Stochastically Larger than the Other. Annals of Mathematical Statistics. |
| Cohen's d | Cohen, J. (1988). Statistical Power Analysis for the Behavioral Sciences. |
| Cliff's delta | Cliff, N. (1993). Dominance statistics: Ordinal analyses to answer ordinal questions. Psychological Bulletin. |
| Bootstrap confidence intervals | Efron, B. and Tibshirani, R. J. (1993). An Introduction to the Bootstrap. |
| GitHub Copilot | GitHub Copilot documentation and institutional AI-assistance disclosure guidance. |
| Visual Studio Code | Microsoft Visual Studio Code documentation. |

## 19. Reproducibility Notes

1. The confirmed static results package was produced by running `F:/Python/python.exe scripts/generate_dissertation_results_package.py`.
2. The active interpreter for that run was `F:\Python\python.exe`.
3. The confirmed table package contains 23 CSV tables and one Excel workbook.
4. The confirmed static figure package contains 19 PNG figures.
5. The enhanced Plotly script exists but requires the missing `kaleido` package in the active interpreter before it can export static PNG images.
6. Generation/provenance files are stored separately in `do_not_upload_generation_files` and should not be mixed with the submission-facing analysis unless the methodology appendix explicitly discusses them.
