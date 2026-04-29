# Dissertation Results Package

Generated from the current submission-facing files in `data/`.

## Priority Tables

The user's requested priority tables are copied into `priority_tables/` and also appear in `tables/`.

1. `WEEK_LEVEL_PREDICTIONS_AND_ERRORS.csv`
2. `PARTICIPANT_LEVEL_RESULTS.csv`
3. `HUMAN_GROUP_DISTRIBUTION_SUMMARY.csv`
4. `FINAL_MODEL_HUMAN_RANKING.csv`
5. `ML_MODEL_FEATURE_IMPORTANCE.csv`
6. `ML_FEATURE_GROUP_IMPORTANCE.csv`
7. `MODEL_CONFIGURATION_SUMMARY.csv`
8. `ROBUSTNESS_CHECKS.csv`

## Notes

- Signed error is prediction minus target, so negative values mean underpricing.
- `MODEL_PERFORMANCE_FULL` uses absolute weekly errors for the min, max, and standard deviation weekly-error columns.
- Approximate revenue implication uses 2025 same-week occupied room-nights as a proxy for target-period room-nights.
- Weekly SARIMAX is included as a diagnostic model, not as the main classical model.

Excel workbook written: dissertation_results_tables.xlsx
