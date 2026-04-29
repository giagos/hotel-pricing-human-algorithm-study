from __future__ import annotations

import math
import shutil
from pathlib import Path

import numpy as np
import pandas as pd

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from sklearn.ensemble import RandomForestRegressor


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
OUTPUT_DIR = ROOT / "dissertation_results_package"
TABLE_DIR = OUTPUT_DIR / "tables"
PRIORITY_DIR = OUTPUT_DIR / "priority_tables"
FIGURE_DIR = OUTPUT_DIR / "figures"

WEEK_CODES = ["w7", "w8", "w9", "w10", "w11", "w12"]
MONTH_ORDER = [5, 6, 7, 8, 9, 10]
MONTH_LABELS = {5: "May", 6: "Jun", 7: "Jul", 8: "Aug", 9: "Sep", 10: "Oct"}
HOTEL_CAPACITY = 120
RNG = np.random.default_rng(42)

sns.set_theme(style="whitegrid", context="notebook")
plt.rcParams.update(
    {
        "figure.dpi": 140,
        "savefig.dpi": 300,
        "axes.titlesize": 13,
        "axes.labelsize": 11,
        "legend.fontsize": 9,
    }
)


def ensure_dirs() -> None:
    for directory in [TABLE_DIR, PRIORITY_DIR, FIGURE_DIR]:
        directory.mkdir(parents=True, exist_ok=True)


def load_csv(name: str, **kwargs) -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / name, **kwargs)


def pct(series: pd.Series) -> pd.Series:
    return series.astype(float) * 100


def round_df(df: pd.DataFrame, digits: int = 4) -> pd.DataFrame:
    result = df.copy()
    for column in result.select_dtypes(include=["float", "float64", "float32"]).columns:
        result[column] = result[column].round(digits)
    return result


def save_table(name: str, df: pd.DataFrame, priority: bool = False) -> pd.DataFrame:
    safe = name.upper()
    out = round_df(df)
    out.to_csv(TABLE_DIR / f"{safe}.csv", index=False)
    if priority:
        out.to_csv(PRIORITY_DIR / f"{safe}.csv", index=False)
    return out


def save_figure(name: str) -> None:
    plt.tight_layout()
    plt.savefig(FIGURE_DIR / f"{name}.png", bbox_inches="tight")
    plt.close()


def week_sort(df: pd.DataFrame, column: str = "week_code") -> pd.DataFrame:
    order = {week: index for index, week in enumerate(WEEK_CODES)}
    return df.assign(_week_order=df[column].map(order)).sort_values("_week_order").drop(columns="_week_order")


def flatten_target(target: pd.DataFrame) -> pd.DataFrame:
    row = target.iloc[0]
    records = []
    for week in WEEK_CODES:
        records.append(
            {
                "week_code": week,
                "start_date": pd.to_datetime(row[f"{week}_start"]),
                "end_date": pd.to_datetime(row[f"{week}_end"]),
                "target_price": float(row[f"{week}_price"]),
            }
        )
    return pd.DataFrame(records)


def flatten_training(training: pd.DataFrame) -> pd.DataFrame:
    records = []
    for _, row in training.iterrows():
        for week in WEEK_CODES:
            records.append(
                {
                    "year": int(row["year"]),
                    "week_code": week,
                    "start_date": pd.to_datetime(row[f"{week}_start"]),
                    "end_date": pd.to_datetime(row[f"{week}_end"]),
                    "price": float(row[f"{week}_price"]),
                    "adr": float(row[f"{week}_adr"]),
                    "occupancy_pct": float(row[f"{week}_occupancy_pct"]),
                }
            )
    return pd.DataFrame(records)


def weekly_revenue_for_year(daily: pd.DataFrame, training_long: pd.DataFrame, year: int) -> pd.DataFrame:
    records = []
    year_daily = daily[daily["year"].eq(year)].copy()
    for _, week in training_long[training_long["year"].eq(year)].iterrows():
        mask = year_daily["date"].between(week["start_date"], week["end_date"])
        chunk = year_daily.loc[mask]
        records.append(
            {
                "year": year,
                "week_code": week["week_code"],
                "same_week_average_revenue": chunk["total_revenue"].mean() if "total_revenue" in chunk else np.nan,
                "same_week_room_nights": chunk["occupied_rooms"].sum() if "occupied_rooms" in chunk else np.nan,
            }
        )
    return pd.DataFrame(records)


def compute_scores(errors: pd.Series, targets: pd.Series, predictions: pd.Series) -> dict[str, float]:
    abs_errors = errors.abs()
    return {
        "MAE": abs_errors.mean(),
        "RMSE": math.sqrt(np.mean(np.square(errors))),
        "MAPE": (abs_errors / targets).mean() * 100,
        "Mean bias": errors.mean(),
        "Mean prediction": predictions.mean(),
        "Underpriced weeks": int((errors < 0).sum()),
        "Overpriced weeks": int((errors > 0).sum()),
        "Weeks within EUR 5": int((abs_errors <= 5).sum()),
        "Weeks within EUR 10": int((abs_errors <= 10).sum()),
        "Weeks within EUR 15": int((abs_errors <= 15).sum()),
        "Minimum weekly error": abs_errors.min(),
        "Maximum weekly error": abs_errors.max(),
        "Standard deviation of weekly errors": abs_errors.std(ddof=1),
    }


def cohen_d(group_a: pd.Series, group_b: pd.Series) -> float:
    a = group_a.dropna().astype(float)
    b = group_b.dropna().astype(float)
    pooled = math.sqrt(((len(a) - 1) * a.var(ddof=1) + (len(b) - 1) * b.var(ddof=1)) / (len(a) + len(b) - 2))
    if pooled == 0:
        return np.nan
    return (a.mean() - b.mean()) / pooled


def cliffs_delta(group_a: pd.Series, group_b: pd.Series) -> float:
    a = group_a.dropna().to_numpy(dtype=float)
    b = group_b.dropna().to_numpy(dtype=float)
    if len(a) == 0 or len(b) == 0:
        return np.nan
    more = sum(x > y for x in a for y in b)
    less = sum(x < y for x in a for y in b)
    return (more - less) / (len(a) * len(b))


def bootstrap_ci_mean_difference(group_a: pd.Series, group_b: pd.Series, n: int = 5000) -> tuple[float, float]:
    a = group_a.dropna().to_numpy(dtype=float)
    b = group_b.dropna().to_numpy(dtype=float)
    if len(a) == 0 or len(b) == 0:
        return np.nan, np.nan
    diffs = []
    for _ in range(n):
        sample_a = RNG.choice(a, size=len(a), replace=True)
        sample_b = RNG.choice(b, size=len(b), replace=True)
        diffs.append(sample_a.mean() - sample_b.mean())
    low, high = np.percentile(diffs, [2.5, 97.5])
    return float(low), float(high)


def interpretation_for_improvement(method: str, improvement: float) -> str:
    if improvement > 25:
        return f"{method} substantially improves on the naive benchmark."
    if improvement > 0:
        return f"{method} improves on the naive benchmark."
    return f"{method} performs worse than the naive benchmark."


def feature_type(feature: str, feature_group: str | float | None = None) -> str:
    feature_group_text = "" if pd.isna(feature_group) else str(feature_group)
    if feature.startswith("previous_year_booking") or feature_group_text == "previous_year_booking":
        return "booking-derived"
    if feature in {"previous_year_public_rate", "previous_year_average_booked_adr"}:
        return "lagged price"
    if feature in {"previous_year_occupancy_pct", "previous_year_demand_index"}:
        return "occupancy-derived"
    if feature in {"day_of_season", "source_period_number", "peak_window"}:
        return "season-position"
    if any(token in feature for token in ["weekday", "month", "day_sin", "day_cos", "year_index"]):
        return "calendar"
    return "other"


def make_calendar_features(frame: pd.DataFrame) -> pd.DataFrame:
    out = frame.copy()
    out["date"] = pd.to_datetime(out["date"])
    out["year_index"] = out["year"] - 2023
    out["day_sin"] = np.sin(2 * np.pi * out["day_of_season"] / 184)
    out["day_cos"] = np.cos(2 * np.pi * out["day_of_season"] / 184)
    weekday_number = out["date"].dt.weekday
    out["weekday_sin"] = np.sin(2 * np.pi * weekday_number / 7)
    out["weekday_cos"] = np.cos(2 * np.pi * weekday_number / 7)
    out["month_sin"] = np.sin(2 * np.pi * out["date"].dt.month / 12)
    out["month_cos"] = np.cos(2 * np.pi * out["date"].dt.month / 12)
    out["peak_window"] = out["source_period"].eq("peak_july_august").astype(int)
    return out


def build_no_booking_ml(daily: pd.DataFrame, target_weeks: pd.DataFrame, training_long: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    base = make_calendar_features(daily.copy())
    previous_columns = [
        "year",
        "day_of_season",
        "public_rate",
        "occupancy_pct",
        "average_booked_adr",
        "demand_index",
        "total_revenue",
    ]
    previous = base[previous_columns].copy()
    previous["year"] = previous["year"] + 1
    previous = previous.rename(
        columns={
            "public_rate": "previous_year_public_rate",
            "occupancy_pct": "previous_year_occupancy_pct",
            "average_booked_adr": "previous_year_average_booked_adr",
            "demand_index": "previous_year_demand_index",
            "total_revenue": "previous_year_total_revenue",
        }
    )
    ml_frame = base.merge(previous, on=["year", "day_of_season"], how="left")
    ml_frame = ml_frame[ml_frame["year"].isin([2024, 2025])].copy()
    ml_frame["target_uplift"] = ml_frame["public_rate"] - ml_frame["previous_year_public_rate"]

    features = [
        "year_index",
        "day_of_season",
        "day_sin",
        "day_cos",
        "weekday_sin",
        "weekday_cos",
        "month_sin",
        "month_cos",
        "source_period_number",
        "peak_window",
        "previous_year_public_rate",
        "previous_year_occupancy_pct",
        "previous_year_average_booked_adr",
        "previous_year_demand_index",
        "previous_year_total_revenue",
    ]
    ml_frame = ml_frame.dropna(subset=features + ["target_uplift"])

    model = RandomForestRegressor(n_estimators=400, min_samples_leaf=4, random_state=42)
    final_model = RandomForestRegressor(n_estimators=400, min_samples_leaf=4, random_state=42)

    validation_train = ml_frame[ml_frame["year"].eq(2024)]
    validation_test = ml_frame[ml_frame["year"].eq(2025)]
    model.fit(validation_train[features], validation_train["target_uplift"])
    validation_pred = validation_test.copy()
    validation_pred["predicted_public_rate"] = validation_pred["previous_year_public_rate"] + model.predict(validation_pred[features])

    validation_weekly = []
    for _, week in training_long[training_long["year"].eq(2025)].iterrows():
        chunk = validation_pred[validation_pred["date"].between(week["start_date"], week["end_date"])]
        if chunk.empty:
            continue
        prediction = chunk["predicted_public_rate"].mean()
        actual = float(week["price"])
        validation_weekly.append(
            {
                "week_code": week["week_code"],
                "predicted_price": prediction,
                "actual_price": actual,
                "signed_error": prediction - actual,
                "absolute_error": abs(prediction - actual),
            }
        )
    validation_weekly_df = pd.DataFrame(validation_weekly)

    future_dates = pd.date_range("2026-05-01", "2026-10-31", freq="D")
    future = pd.DataFrame({"date": future_dates})
    future["year"] = 2026
    future["day_of_season"] = np.arange(1, len(future) + 1)
    source_2025 = base[base["year"].eq(2025)].copy()
    source_2025 = source_2025[
        [
            "day_of_season",
            "source_period_number",
            "source_period",
            "public_rate",
            "occupancy_pct",
            "average_booked_adr",
            "demand_index",
            "total_revenue",
        ]
    ].rename(
        columns={
            "public_rate": "previous_year_public_rate",
            "occupancy_pct": "previous_year_occupancy_pct",
            "average_booked_adr": "previous_year_average_booked_adr",
            "demand_index": "previous_year_demand_index",
            "total_revenue": "previous_year_total_revenue",
        }
    )
    future = future.merge(source_2025, on="day_of_season", how="left")
    future = make_calendar_features(future)

    final_model.fit(ml_frame[features], ml_frame["target_uplift"])
    future["predicted_public_rate"] = future["previous_year_public_rate"] + final_model.predict(future[features])

    weekly_rows = []
    for _, week in target_weeks.iterrows():
        chunk = future[future["date"].between(week["start_date"], week["end_date"])]
        prediction = chunk["predicted_public_rate"].mean()
        target = week["target_price"]
        weekly_rows.append(
            {
                "week_code": week["week_code"],
                "predicted_price": prediction,
                "actual_2026_price": target,
                "signed_error": prediction - target,
                "absolute_error": abs(prediction - target),
                "pct_error": abs(prediction - target) / target * 100,
            }
        )
    forecast_weekly = pd.DataFrame(weekly_rows)
    summary = pd.DataFrame(
        [
            {
                "model": "ML with booking features",
                "MAE": load_csv("actual_ml_summary.csv")["mae"].iloc[0],
                "RMSE": load_csv("actual_ml_summary.csv")["rmse"].iloc[0],
                "MAPE": load_csv("actual_ml_summary.csv")["mape_pct"].iloc[0],
                "Bias": load_csv("actual_ml_summary.csv")["mean_bias"].iloc[0],
                "2025 validation weekly MAE": load_csv("actual_ml_summary.csv")["validation_weekly_mae_2025"].iloc[0],
                "2025 validation daily MAE": load_csv("actual_ml_summary.csv")["validation_daily_mae_2025"].iloc[0],
                "features": "calendar, season-position, lagged hotel signals, previous-year booking aggregates",
            },
            {
                "model": "ML without booking features",
                "MAE": forecast_weekly["absolute_error"].mean(),
                "RMSE": math.sqrt(np.mean(np.square(forecast_weekly["signed_error"]))),
                "MAPE": forecast_weekly["pct_error"].mean(),
                "Bias": forecast_weekly["signed_error"].mean(),
                "2025 validation weekly MAE": validation_weekly_df["absolute_error"].mean(),
                "2025 validation daily MAE": (validation_pred["predicted_public_rate"] - validation_pred["public_rate"]).abs().mean(),
                "features": "calendar, season-position, lagged hotel signals only",
            },
        ]
    )
    return summary, forecast_weekly


def main() -> None:
    ensure_dirs()

    bookings = load_csv(
        "anonymized_augmented_booking_log.csv",
        parse_dates=["booking_date", "arrival_date", "departure_date", "cancellation_date"],
    )
    daily = load_csv("anonymized_augmented_daily_room_nights.csv", parse_dates=["date"])
    room_nights = load_csv("anonymized_augmented_room_night_log.csv", parse_dates=["date"])
    participant_responses = load_csv("participant_responses.csv")
    participant_eval = load_csv("participant_response_evaluation.csv")
    human_group_summary = load_csv("human_group_performance_summary.csv")
    human_weekly = load_csv("human_weekly_group_summary.csv")
    target_raw = load_csv("forecasting_target_2026_answer_key.csv")
    training_raw = load_csv("forecasting_training_prices.csv")
    naive = load_csv("actual_naive_benchmark_predictions.csv")
    raw_sarimax = load_csv("actual_strict_daily_sarimax_raw_predictions.csv")
    cal_sarimax = load_csv("actual_calibrated_strict_daily_sarimax_predictions.csv")
    ml_predictions = load_csv("actual_ml_predictions.csv")
    weekly_sarimax = load_csv("actual_sarimax_predictions.csv")
    naive_summary = load_csv("actual_naive_benchmark_summary.csv")
    raw_sarimax_summary = load_csv("actual_strict_daily_sarimax_raw_summary.csv")
    cal_sarimax_summary = load_csv("actual_calibrated_strict_daily_sarimax_summary.csv")
    ml_summary = load_csv("actual_ml_summary.csv")
    weekly_sarimax_summary = load_csv("actual_sarimax_summary.csv")
    ml_importance_raw = load_csv("actual_ml_feature_importance.csv")

    target_weeks = flatten_target(target_raw)
    training_long = flatten_training(training_raw)
    revenue_2025 = weekly_revenue_for_year(daily, training_long, 2025)

    main_modelling_variables = [
        "public_rate",
        "average_booked_adr",
        "occupied_rooms",
        "occupancy_pct",
        "room_revenue",
        "total_revenue",
        "demand_index",
    ]
    missing_modelling_values = int(daily[main_modelling_variables].isna().sum().sum())
    target_price_columns = [f"{week}_price" for week in WEEK_CODES]
    missing_target_prices = int(target_raw[target_price_columns].isna().sum().sum())
    duplicate_room_nights = int(room_nights.duplicated(subset=["date", "room_id"]).sum()) if {"date", "room_id"}.issubset(room_nights.columns) else 0
    invalid_adults_only = int((bookings["guest_age_min"].astype(float) < 17).sum())
    exceeded_capacity = bool((daily["occupied_rooms"] > daily["room_count"]).any())
    max_occupied_rooms = int(daily["occupied_rooms"].max())
    active_months = ", ".join(str(month) for month in sorted(daily["month"].unique()))
    excluded_by_package = 0

    structure_rows = [
        {
            "File name": "anonymized_augmented_booking_log.csv",
            "Unit of observation": "Booking record",
            "Rows": len(bookings),
            "Columns": bookings.shape[1],
            "Years covered": f"{bookings['arrival_year'].min()}-{bookings['arrival_year'].max()}",
            "Main role in dissertation": "Booking-level customer, channel, rate, revenue, and ML booking-signal context.",
            "Used by models? yes/no": "yes",
            "Used by human participants? yes/no": "no",
            "Notes": f"Missing modelling values: {missing_modelling_values}; invalid adults-only records: {invalid_adults_only}; excluded by package: {excluded_by_package}.",
        },
        {
            "File name": "anonymized_augmented_daily_room_nights.csv",
            "Unit of observation": "Hotel operating day",
            "Rows": len(daily),
            "Columns": daily.shape[1],
            "Years covered": f"{daily['year'].min()}-{daily['year'].max()}",
            "Main role in dissertation": "Daily occupancy, public rate, revenue, validation, SARIMAX, and ML modelling base.",
            "Used by models? yes/no": "yes",
            "Used by human participants? yes/no": "no",
            "Notes": f"Capacity {HOTEL_CAPACITY}; max occupied rooms {max_occupied_rooms}; exceeded capacity: {exceeded_capacity}; active months: {active_months}.",
        },
        {
            "File name": "anonymized_augmented_room_night_log.csv",
            "Unit of observation": "Occupied room-night",
            "Rows": len(room_nights),
            "Columns": room_nights.shape[1],
            "Years covered": f"{room_nights['date'].dt.year.min()}-{room_nights['date'].dt.year.max()}",
            "Main role in dissertation": "Room-night capacity and duplicate-booking validation.",
            "Used by models? yes/no": "no",
            "Used by human participants? yes/no": "no",
            "Notes": f"Duplicate room-night bookings: {duplicate_room_nights}.",
        },
        {
            "File name": "participant_responses.csv",
            "Unit of observation": "Human participant response row",
            "Rows": len(participant_responses),
            "Columns": participant_responses.shape[1],
            "Years covered": "2026 target exercise",
            "Main role in dissertation": "Human pricing decision-study response data.",
            "Used by models? yes/no": "no",
            "Used by human participants? yes/no": "yes",
            "Notes": "Participant-level forecasts for w7-w12 plus familiarity, comfort, and strategy fields.",
        },
        {
            "File name": "forecasting_training_prices.csv",
            "Unit of observation": "Training year with weekly decision-window prices",
            "Rows": len(training_raw),
            "Columns": training_raw.shape[1],
            "Years covered": f"{training_raw['year'].min()}-{training_raw['year'].max()}",
            "Main role in dissertation": "Research instrument context and model training summary for the six target windows.",
            "Used by models? yes/no": "yes",
            "Used by human participants? yes/no": "yes",
            "Notes": "Contains historical w7-w12 prices, ADR, and occupancy shown as forecasting context.",
        },
        {
            "File name": "participant_decision_template.csv",
            "Unit of observation": "Blank participant instrument row",
            "Rows": len(load_csv("participant_decision_template.csv")),
            "Columns": load_csv("participant_decision_template.csv").shape[1],
            "Years covered": "2026 target exercise",
            "Main role in dissertation": "Human research instrument template.",
            "Used by models? yes/no": "no",
            "Used by human participants? yes/no": "yes",
            "Notes": "Template/instrument file; not scored directly.",
        },
        {
            "File name": "human_group_performance_summary.csv",
            "Unit of observation": "Human group summary",
            "Rows": len(human_group_summary),
            "Columns": human_group_summary.shape[1],
            "Years covered": "2026 target exercise",
            "Main role in dissertation": "Group A and Group B comparison summary.",
            "Used by models? yes/no": "no",
            "Used by human participants? yes/no": "no",
            "Notes": "Derived summary for final comparison.",
        },
    ]
    dataset_structure = save_table("DATASET_STRUCTURE_AND_VALIDATION", pd.DataFrame(structure_rows))

    validation_metrics = pd.DataFrame(
        [
            {"Metric": "maximum occupied rooms", "Value": max_occupied_rooms},
            {"Metric": "hotel capacity", "Value": HOTEL_CAPACITY},
            {"Metric": "occupied rooms ever exceed capacity", "Value": exceeded_capacity},
            {"Metric": "number of duplicate room-night bookings", "Value": duplicate_room_nights},
            {"Metric": "active months", "Value": active_months},
            {"Metric": "number of invalid adults-only records", "Value": invalid_adults_only},
            {"Metric": "number of missing values in main modelling variables", "Value": missing_modelling_values},
            {"Metric": "number of missing target prices", "Value": missing_target_prices},
            {"Metric": "number of excluded rows by production package", "Value": excluded_by_package},
        ]
    )
    save_table("DATASET_VALIDATION_METRICS", validation_metrics)

    monthly = (
        daily.groupby(["year", "month"], as_index=False)
        .agg(
            **{
                "Average occupancy %": ("occupancy_pct", lambda x: x.mean() * 100),
                "Average occupied rooms": ("occupied_rooms", "mean"),
                "Average public rate": ("public_rate", "mean"),
                "Average revenue if available": ("total_revenue", "mean"),
                "Number of operating days": ("date", "nunique"),
            }
        )
        .rename(columns={"year": "Year", "month": "Month"})
    )
    monthly["Month label"] = monthly["Month"].map(MONTH_LABELS)
    monthly = monthly[["Year", "Month", "Month label", "Average occupancy %", "Average occupied rooms", "Average public rate", "Average revenue if available", "Number of operating days"]]
    monthly = save_table("MONTHLY_OCCUPANCY_AND_RATE_BY_YEAR", monthly)

    peak = daily[daily["source_period"].eq("peak_july_august")]
    shoulder = daily[daily["source_period"].isin(["opening_shoulder_may", "closing_shoulder_october"])]
    season_sets = [
        ("Peak July-August", peak),
        ("Shoulder opening/closing period", shoulder),
        ("Full active season", daily),
    ]
    peak_summary = pd.DataFrame(
        [
            {
                "Period": label,
                "Average occupancy %": subset["occupancy_pct"].mean() * 100,
                "Average public rate": subset["public_rate"].mean(),
                "Average occupied rooms": subset["occupied_rooms"].mean(),
                "Average revenue if available": subset["total_revenue"].mean(),
            }
            for label, subset in season_sets
        ]
    )
    peak_summary = save_table("PEAK_VS_SHOULDER_SUMMARY", peak_summary)

    target_context = target_weeks.copy()
    for year in [2025, 2024, 2023]:
        year_training = training_long[training_long["year"].eq(year)][["week_code", "price", "occupancy_pct", "adr"]].copy()
        year_training = year_training.rename(
            columns={
                "price": f"{year} same-week price" if year == 2025 else f"{year} same-week price if available",
                "occupancy_pct": f"{year} same-week occupancy %",
                "adr": f"{year} same-week ADR",
            }
        )
        target_context = target_context.merge(year_training, on="week_code", how="left")
    target_context = target_context.merge(revenue_2025[["week_code", "same_week_average_revenue", "same_week_room_nights"]], on="week_code", how="left")
    target_context["Difference from 2025 price"] = target_context["target_price"] - target_context["2025 same-week price"]
    target_context["Percentage uplift from 2025 price"] = target_context["Difference from 2025 price"] / target_context["2025 same-week price"] * 100
    target_context_table = target_context.rename(
        columns={
            "week_code": "Week label",
            "start_date": "Start date",
            "end_date": "End date",
            "target_price": "Target answer-key price",
            "2025 same-week occupancy %": "2025 same-week occupancy %",
            "2025 same-week price": "2025 same-week price",
            "same_week_average_revenue": "2025 same-week revenue if available",
            "2024 same-week price if available": "2024 same-week price if available",
            "2023 same-week price if available": "2023 same-week price if available",
        }
    )
    target_context_table["2025 same-week occupancy %"] = target_context_table["2025 same-week occupancy %"] * 100
    target_context_table["2025 same-week public rate"] = target_context_table["2025 same-week price"]
    target_context_table = target_context_table[
        [
            "Week label",
            "Start date",
            "End date",
            "Target answer-key price",
            "2025 same-week price",
            "Difference from 2025 price",
            "Percentage uplift from 2025 price",
            "2025 same-week occupancy %",
            "2025 same-week public rate",
            "2025 same-week revenue if available",
            "2024 same-week price if available",
            "2023 same-week price if available",
        ]
    ]
    target_context_table = save_table("TARGET_WEEK_CONTEXT_2026", target_context_table)

    group_pivot = human_weekly.pivot(index="week_code", columns="group", values="mean_predicted_price").reset_index()
    week_level = target_weeks.rename(columns={"week_code": "Week label", "start_date": "Start date", "end_date": "End date", "target_price": "Target price"})
    week_level = week_level.merge(naive[["week_code", "predicted_price"]].rename(columns={"week_code": "Week label", "predicted_price": "Naive prediction"}), on="Week label")
    week_level = week_level.merge(raw_sarimax[["week_code", "predicted_price"]].rename(columns={"week_code": "Week label", "predicted_price": "SARIMAX raw prediction if available"}), on="Week label")
    week_level = week_level.merge(cal_sarimax[["week_code", "predicted_price"]].rename(columns={"week_code": "Week label", "predicted_price": "SARIMAX calibrated prediction"}), on="Week label")
    week_level = week_level.merge(ml_predictions[["week_code", "predicted_price"]].rename(columns={"week_code": "Week label", "predicted_price": "ML prediction"}), on="Week label")
    week_level = week_level.merge(group_pivot.rename(columns={"week_code": "Week label", "A": "Group A mean prediction", "B": "Group B mean prediction"}), on="Week label")
    prediction_error_columns = [
        ("Naive", "Naive prediction"),
        ("SARIMAX raw", "SARIMAX raw prediction if available"),
        ("SARIMAX calibrated", "SARIMAX calibrated prediction"),
        ("ML", "ML prediction"),
        ("Group A mean", "Group A mean prediction"),
        ("Group B mean", "Group B mean prediction"),
    ]
    for label, prediction_col in prediction_error_columns:
        signed_col = f"{label} signed error"
        absolute_col = f"{label} absolute error"
        week_level[signed_col] = week_level[prediction_col] - week_level["Target price"]
        week_level[absolute_col] = week_level[signed_col].abs()
    week_level = week_level[
        [
            "Week label",
            "Start date",
            "End date",
            "Target price",
            "Naive prediction",
            "Naive signed error",
            "Naive absolute error",
            "SARIMAX raw prediction if available",
            "SARIMAX raw signed error",
            "SARIMAX raw absolute error",
            "SARIMAX calibrated prediction",
            "SARIMAX calibrated signed error",
            "SARIMAX calibrated absolute error",
            "ML prediction",
            "ML signed error",
            "ML absolute error",
            "Group A mean prediction",
            "Group A mean signed error",
            "Group A mean absolute error",
            "Group B mean prediction",
            "Group B mean signed error",
            "Group B mean absolute error",
        ]
    ]
    week_level = save_table("WEEK_LEVEL_PREDICTIONS_AND_ERRORS", week_level, priority=True)

    method_specs = [
        ("Booking-informed ML uplift model", "model", "ML prediction", "ML signed error"),
        ("Group B human mean participant", "human", "Group B mean prediction", "Group B mean signed error"),
        ("Calibrated strict daily SARIMAX model", "model", "SARIMAX calibrated prediction", "SARIMAX calibrated signed error"),
        ("Naive benchmark", "model", "Naive prediction", "Naive signed error"),
        ("Group A human mean participant", "human", "Group A mean prediction", "Group A mean signed error"),
    ]
    final_rows = []
    target_series = week_level["Target price"]
    naive_mae = float(naive_summary["mae"].iloc[0])
    human_metric_overrides = {
        "Group A human mean participant": human_group_summary[human_group_summary["group"].eq("A")].iloc[0],
        "Group B human mean participant": human_group_summary[human_group_summary["group"].eq("B")].iloc[0],
    }
    model_metric_overrides = {
        "Booking-informed ML uplift model": ml_summary.iloc[0],
        "Calibrated strict daily SARIMAX model": cal_sarimax_summary.iloc[0],
        "Naive benchmark": naive_summary.iloc[0],
    }
    for method, category, pred_col, error_col in method_specs:
        scores = compute_scores(week_level[error_col], target_series, week_level[pred_col])
        if method in human_metric_overrides:
            human_metrics = human_metric_overrides[method]
            scores["MAE"] = human_metrics["mean_mae"]
            scores["RMSE"] = human_metrics["mean_rmse"]
            scores["MAPE"] = human_metrics["mean_mape_pct"]
            scores["Mean bias"] = human_metrics["mean_bias"]
            scores["Mean prediction"] = human_metrics["mean_prediction"]
        if method in model_metric_overrides:
            model_metrics = model_metric_overrides[method]
            scores["MAE"] = model_metrics["mae"]
            scores["RMSE"] = model_metrics["rmse"]
            scores["MAPE"] = model_metrics["mape_pct"]
            scores["Mean bias"] = model_metrics["mean_bias"]
            scores["Mean prediction"] = model_metrics["mean_prediction"]
        scores["Rank"] = np.nan
        scores["Method/group"] = method
        scores["Category: model or human"] = category
        scores["Improvement versus naive %"] = (naive_mae - scores["MAE"]) / naive_mae * 100
        final_rows.append(scores)
    final_ranking = pd.DataFrame(final_rows).sort_values("MAE").reset_index(drop=True)
    final_ranking["Rank"] = np.arange(1, len(final_ranking) + 1)
    final_ranking = final_ranking[
        [
            "Rank",
            "Method/group",
            "Category: model or human",
            "MAE",
            "RMSE",
            "MAPE",
            "Mean bias",
            "Mean prediction",
            "Underpriced weeks",
            "Overpriced weeks",
            "Weeks within EUR 5",
            "Weeks within EUR 10",
            "Weeks within EUR 15",
            "Improvement versus naive %",
        ]
    ]
    final_ranking = save_table("FINAL_MODEL_HUMAN_RANKING", final_ranking, priority=True)

    improvement = final_ranking[final_ranking["Method/group"].ne("Naive benchmark")][["Method/group", "MAE"]].copy()
    improvement["Naive MAE"] = naive_mae
    improvement["Absolute MAE reduction"] = improvement["Naive MAE"] - improvement["MAE"]
    improvement["Percentage improvement versus naive"] = improvement["Absolute MAE reduction"] / improvement["Naive MAE"] * 100
    improvement["Interpretation"] = improvement.apply(lambda row: interpretation_for_improvement(row["Method/group"], row["Percentage improvement versus naive"]), axis=1)
    improvement = save_table("IMPROVEMENT_VERSUS_NAIVE", improvement)

    participant_level = participant_responses.merge(participant_eval, on=["participant_code", "group", "background", "pricing_familiarity_1_5", "strategy", "comfort_1_5"], how="left")
    participant_level = participant_level.rename(
        columns={
            "participant_code": "Participant ID",
            "group": "Group",
            "w7_price": "Prediction w7",
            "w8_price": "Prediction w8",
            "w9_price": "Prediction w9",
            "w10_price": "Prediction w10",
            "w11_price": "Prediction w11",
            "w12_price": "Prediction w12",
            "mae": "Participant MAE",
            "rmse": "Participant RMSE",
            "mape_pct": "Participant MAPE",
            "mean_bias": "Participant mean bias",
            "mean_prediction": "Mean prediction",
            "pricing_familiarity_1_5": "Pricing familiarity score",
            "comfort_1_5": "Pricing comfort score",
            "background": "Any other experience/context score",
            "reasoning_notes": "Notes/exclusions if any",
        }
    )
    participant_level["Time taken if available"] = np.nan
    participant_level = participant_level[
        [
            "Participant ID",
            "Group",
            "Prediction w7",
            "Prediction w8",
            "Prediction w9",
            "Prediction w10",
            "Prediction w11",
            "Prediction w12",
            "Participant MAE",
            "Participant RMSE",
            "Participant MAPE",
            "Participant mean bias",
            "Mean prediction",
            "Pricing familiarity score",
            "Pricing comfort score",
            "Any other experience/context score",
            "Time taken if available",
            "Notes/exclusions if any",
        ]
    ]
    participant_level = save_table("PARTICIPANT_LEVEL_RESULTS", participant_level, priority=True)

    group_distribution = (
        participant_level.groupby("Group")
        .agg(
            **{
                "Participants": ("Participant ID", "nunique"),
                "Mean MAE": ("Participant MAE", "mean"),
                "Median MAE": ("Participant MAE", "median"),
                "Standard deviation MAE": ("Participant MAE", "std"),
                "Minimum MAE": ("Participant MAE", "min"),
                "Maximum MAE": ("Participant MAE", "max"),
                "Q1 MAE": ("Participant MAE", lambda x: x.quantile(0.25)),
                "Q3 MAE": ("Participant MAE", lambda x: x.quantile(0.75)),
                "Mean RMSE": ("Participant RMSE", "mean"),
                "Mean MAPE": ("Participant MAPE", "mean"),
                "Mean bias": ("Participant mean bias", "mean"),
                "Mean familiarity": ("Pricing familiarity score", "mean"),
                "Mean comfort": ("Pricing comfort score", "mean"),
            }
        )
        .reset_index()
    )
    group_distribution["Group"] = group_distribution["Group"].map({"A": "Group A", "B": "Group B"}).fillna(group_distribution["Group"])
    group_distribution = save_table("HUMAN_GROUP_DISTRIBUTION_SUMMARY", group_distribution, priority=True)

    stats_rows = []
    comparison_fields = [
        ("Participant MAE", "MAE"),
        ("Participant mean bias", "Bias"),
        ("Pricing familiarity score", "Familiarity"),
        ("Pricing comfort score", "Comfort"),
    ]
    for column, label in comparison_fields:
        group_a = participant_level[participant_level["Group"].eq("A")][column].astype(float)
        group_b = participant_level[participant_level["Group"].eq("B")][column].astype(float)
        t_stat, t_p = stats.ttest_ind(group_a, group_b, equal_var=False, nan_policy="omit")
        u_stat, u_p = stats.mannwhitneyu(group_a.dropna(), group_b.dropna(), alternative="two-sided")
        ci_low, ci_high = bootstrap_ci_mean_difference(group_a, group_b)
        stats_rows.append(
            {
                "Comparison": label,
                "Group A mean": group_a.mean(),
                "Group B mean": group_b.mean(),
                "Mean difference A minus B": group_a.mean() - group_b.mean(),
                "Median difference A minus B": group_a.median() - group_b.median(),
                "Independent-samples t statistic": t_stat,
                "Independent-samples t-test p-value": t_p,
                "Mann-Whitney U statistic": u_stat,
                "Mann-Whitney U p-value": u_p,
                "Cohen d A minus B": cohen_d(group_a, group_b),
                "Cliff delta A versus B": cliffs_delta(group_a, group_b),
                "Bootstrap 95% CI low A minus B": ci_low,
                "Bootstrap 95% CI high A minus B": ci_high,
            }
        )
    human_stats = save_table("HUMAN_GROUP_STATISTICAL_COMPARISON", pd.DataFrame(stats_rows))

    relationships = []
    relation_specs = [
        ("Familiarity score vs MAE", "Pricing familiarity score", "Participant MAE"),
        ("Comfort score vs MAE", "Pricing comfort score", "Participant MAE"),
        ("Familiarity score vs bias", "Pricing familiarity score", "Participant mean bias"),
        ("Comfort score vs bias", "Pricing comfort score", "Participant mean bias"),
    ]
    for label, x_col, y_col in relation_specs:
        clean = participant_level[[x_col, y_col]].dropna().astype(float)
        for corr_type, func in [("Pearson", stats.pearsonr), ("Spearman", stats.spearmanr)]:
            corr, p_value = func(clean[x_col], clean[y_col])
            direction = "positive" if corr > 0 else "negative" if corr < 0 else "flat"
            if y_col == "Participant MAE":
                interpretation = "Associated with lower error" if corr < 0 else "Associated with higher error" if corr > 0 else "No clear association"
            else:
                interpretation = "Associated with more positive bias" if corr > 0 else "Associated with more negative bias" if corr < 0 else "No clear association"
            relationships.append(
                {
                    "Relationship": label,
                    "Correlation type": corr_type,
                    "Correlation value": corr,
                    "p-value": p_value,
                    "Direction": direction,
                    "Interpretation": interpretation,
                }
            )
    relationships_table = save_table("HUMAN_CONTEXT_SCORE_RELATIONSHIPS", pd.DataFrame(relationships), priority=True)

    regression_frame = participant_level.copy()
    regression_frame["Group B dummy"] = regression_frame["Group"].eq("B").astype(int)
    regression_frame["Intercept"] = 1.0
    regression_frame["Group B x familiarity"] = regression_frame["Group B dummy"] * regression_frame["Pricing familiarity score"].astype(float)

    def ols_table(features: list[str], model_name: str) -> pd.DataFrame:
        clean = regression_frame[["Participant MAE"] + features].dropna().copy()
        y = clean["Participant MAE"].to_numpy(dtype=float)
        x = clean[features].to_numpy(dtype=float)
        beta = np.linalg.lstsq(x, y, rcond=None)[0]
        residuals = y - x @ beta
        dof = len(y) - len(features)
        sigma2 = (residuals @ residuals) / dof
        cov = sigma2 * np.linalg.inv(x.T @ x)
        se = np.sqrt(np.diag(cov))
        t_values = beta / se
        p_values = 2 * stats.t.sf(np.abs(t_values), df=dof)
        return pd.DataFrame(
            {
                "Model": model_name,
                "Term": features,
                "Coefficient": beta,
                "Std error": se,
                "t statistic": t_values,
                "p-value": p_values,
                "N": len(y),
            }
        )

    regression = pd.concat(
        [
            ols_table(["Intercept", "Group B dummy", "Pricing familiarity score", "Pricing comfort score"], "MAE = group + familiarity + comfort"),
            ols_table(["Intercept", "Group B dummy", "Pricing familiarity score", "Pricing comfort score", "Group B x familiarity"], "MAE = group + familiarity + comfort + group*familiarity"),
        ],
        ignore_index=True,
    )
    save_table("HUMAN_CONTEXT_SCORE_REGRESSION", regression)

    model_config = pd.DataFrame(
        [
            {
                "Model": "Naive benchmark",
                "Forecast grain": "Weekly w7-w12",
                "Training years": "2025 same-week prices only",
                "Target year": 2026,
                "Features used": "2025 same-week price",
                "Direct price features removed? yes/no": "not applicable",
                "Booking-derived features used? yes/no": "no",
                "Calibration used? yes/no": "no",
                "Final role in dissertation": "Simple baseline",
                "Reason": "Shows performance of last-year carry-forward pricing.",
            },
            {
                "Model": "Raw strict daily SARIMAX",
                "Forecast grain": "Daily forecast aggregated to weekly w7-w12",
                "Training years": "2023-2025",
                "Target year": 2026,
                "Features used": raw_sarimax_summary["included_exogenous_variables"].iloc[0],
                "Direct price features removed? yes/no": "yes",
                "Booking-derived features used? yes/no": "no",
                "Calibration used? yes/no": "no",
                "Final role in dissertation": "Diagnostic input to calibrated classical benchmark",
                "Reason": "Strict calendar-only classical model without direct price signals.",
            },
            {
                "Model": "Calibrated strict daily SARIMAX",
                "Forecast grain": "Daily forecast aggregated to weekly w7-w12",
                "Training years": "2023-2025",
                "Target year": 2026,
                "Features used": cal_sarimax_summary["included_exogenous_variables"].iloc[0],
                "Direct price features removed? yes/no": "yes",
                "Booking-derived features used? yes/no": "no",
                "Calibration used? yes/no": "yes",
                "Final role in dissertation": "Main classical benchmark",
                "Reason": "Uses conservative historical uplift calibration after removing direct price features.",
            },
            {
                "Model": "Booking-informed ML uplift model",
                "Forecast grain": "Daily uplift forecast aggregated to weekly w7-w12",
                "Training years": "2024-2025 uplift examples using 2023-2025 source data",
                "Target year": 2026,
                "Features used": ml_summary["included_features"].iloc[0],
                "Direct price features removed? yes/no": "not applicable",
                "Booking-derived features used? yes/no": "yes",
                "Calibration used? yes/no": "no",
                "Final role in dissertation": "Main best-performing forecasting model",
                "Reason": "Uses richer booking-informed previous-year demand and pricing signals.",
            },
            {
                "Model": "Weekly SARIMAX diagnostic",
                "Forecast grain": "Weekly w7-w12",
                "Training years": "2023-2025 weekly high-season prices",
                "Target year": 2026,
                "Features used": "Weekly historical prices only",
                "Direct price features removed? yes/no": "not applicable",
                "Booking-derived features used? yes/no": "no",
                "Calibration used? yes/no": "no",
                "Final role in dissertation": "Diagnostic only unless methodology is revised",
                "Reason": "Strong score but based on very small weekly training sample.",
            },
        ]
    )
    model_config = save_table("MODEL_CONFIGURATION_SUMMARY", model_config, priority=True)

    model_perf_specs = [
        ("Naive", naive, "predicted_price", "signed_error"),
        ("Raw SARIMAX", raw_sarimax, "predicted_price", "signed_error"),
        ("Calibrated SARIMAX", cal_sarimax, "predicted_price", "signed_error"),
        ("ML", ml_predictions, "predicted_price", "signed_error"),
        ("Weekly SARIMAX diagnostic", weekly_sarimax, "predicted_price", "signed_error"),
    ]
    perf_rows = []
    for label, frame, pred_col, error_col in model_perf_specs:
        scores = compute_scores(frame[error_col], frame["actual_2026_price"], frame[pred_col])
        scores["Model"] = label
        perf_rows.append(scores)
    model_perf = pd.DataFrame(perf_rows)[
        [
            "Model",
            "MAE",
            "RMSE",
            "MAPE",
            "Mean bias",
            "Mean prediction",
            "Minimum weekly error",
            "Maximum weekly error",
            "Standard deviation of weekly errors",
            "Underpriced weeks",
            "Overpriced weeks",
        ]
    ]
    model_perf = save_table("MODEL_PERFORMANCE_FULL", model_perf)

    sarimax_specific = pd.DataFrame(
        [
            {"Item": "Selected order", "Value": cal_sarimax_summary["selected_order"].iloc[0]},
            {"Item": "Selected seasonal order", "Value": cal_sarimax_summary["selected_seasonal_order"].iloc[0]},
            {"Item": "Exogenous variables used", "Value": cal_sarimax_summary["included_exogenous_variables"].iloc[0]},
            {"Item": "Variables removed", "Value": cal_sarimax_summary["removed_direct_price_features"].iloc[0]},
            {"Item": "Historical uplift calibration value", "Value": cal_sarimax_summary["uplift_calibration"].iloc[0]},
            {"Item": "Raw MAE", "Value": raw_sarimax_summary["mae"].iloc[0]},
            {"Item": "Calibrated MAE", "Value": cal_sarimax_summary["mae"].iloc[0]},
            {"Item": "Raw bias", "Value": raw_sarimax_summary["mean_bias"].iloc[0]},
            {"Item": "Calibrated bias", "Value": cal_sarimax_summary["mean_bias"].iloc[0]},
        ]
    )
    save_table("SARIMAX_SPECIFIC_ANALYSIS", sarimax_specific)

    ml_importance = ml_importance_raw.rename(
        columns={
            "feature": "Feature name",
            "permutation_importance_mean": "Importance",
        }
    )
    ml_importance["Feature type"] = ml_importance.apply(lambda row: feature_type(row["Feature name"], row.get("feature_group")), axis=1)
    ml_importance = ml_importance[["Feature name", "Importance", "Feature type"]].sort_values("Importance", ascending=False)
    ml_importance = save_table("ML_MODEL_FEATURE_IMPORTANCE", ml_importance, priority=True)

    ml_group_importance = (
        ml_importance.groupby("Feature type", as_index=False)
        .agg(
            **{
                "Feature group": ("Feature type", "first"),
                "Number of features": ("Feature name", "count"),
                "Total importance": ("Importance", "sum"),
                "Average importance": ("Importance", "mean"),
            }
        )
        .drop(columns="Feature type")
        .sort_values("Total importance", ascending=False)
    )
    ml_group_importance = save_table("ML_FEATURE_GROUP_IMPORTANCE", ml_group_importance, priority=True)

    ml_without_booking_summary, ml_without_booking_weekly = build_no_booking_ml(daily, target_weeks, training_long)
    save_table("ML_WITHOUT_BOOKING_FEATURES_COMPARISON", ml_without_booking_summary)
    save_table("ML_WITHOUT_BOOKING_FEATURES_WEEKLY_PREDICTIONS", ml_without_booking_weekly)

    robustness_rows = []

    def ranking_comment(check: str, frame: pd.DataFrame, metric: str, ascending: bool = True, main_conclusion: str = "Booking-informed ML uplift model") -> None:
        ranked = frame.sort_values(metric, ascending=ascending).reset_index(drop=True)
        best = ranked.iloc[0]["Method/group"]
        second = ranked.iloc[1]["Method/group"] if len(ranked) > 1 else "not available"
        robustness_rows.append(
            {
                "Check": check,
                "Best method": best,
                "Second-best method": second,
                "Does main conclusion change? yes/no": "no" if best == main_conclusion else "yes",
                "Comment": f"Ranking based on {metric}.",
            }
        )

    ranking_comment("Main ranking using MAE", final_ranking, "MAE")
    ranking_comment("Ranking using RMSE", final_ranking, "RMSE")
    ranking_comment("Ranking using MAPE", final_ranking, "MAPE")
    bias_rank_frame = final_ranking.assign(**{"Mean absolute bias": final_ranking["Mean bias"].abs()})
    ranking_comment("Ranking using mean absolute bias", bias_rank_frame, "Mean absolute bias")
    weekly_diag_row = pd.DataFrame(
        [
            {
                "Rank": np.nan,
                "Method/group": "Weekly SARIMAX diagnostic model",
                "Category: model or human": "diagnostic model",
                "MAE": weekly_sarimax_summary["mae"].iloc[0],
                "RMSE": weekly_sarimax_summary["rmse"].iloc[0],
                "MAPE": weekly_sarimax_summary["mape_pct"].iloc[0],
                "Mean bias": weekly_sarimax_summary["mean_bias"].iloc[0],
                "Mean prediction": weekly_sarimax_summary["mean_prediction"].iloc[0],
            }
        ]
    )
    ranking_comment("Ranking including weekly SARIMAX diagnostic", pd.concat([final_ranking, weekly_diag_row], ignore_index=True), "MAE")
    ranking_comment("Ranking excluding human groups", final_ranking[final_ranking["Category: model or human"].eq("model")], "MAE")
    ranking_comment("Ranking excluding models", final_ranking[final_ranking["Category: model or human"].eq("human")], "MAE", main_conclusion="Group B human mean participant")
    no_booking_row = pd.DataFrame(
        [
            {
                "Method/group": "ML without booking features",
                "MAE": ml_without_booking_summary.loc[ml_without_booking_summary["model"].eq("ML without booking features"), "MAE"].iloc[0],
            },
            {
                "Method/group": "Booking-informed ML uplift model",
                "MAE": ml_summary["mae"].iloc[0],
            },
        ]
    )
    ranking_comment("ML without booking features if available", no_booking_row, "MAE")
    raw_instead = final_ranking[~final_ranking["Method/group"].eq("Calibrated strict daily SARIMAX model")].copy()
    raw_instead = pd.concat(
        [
            raw_instead,
            pd.DataFrame(
                [
                    {
                        "Method/group": "Raw strict daily SARIMAX model",
                        "MAE": raw_sarimax_summary["mae"].iloc[0],
                        "RMSE": raw_sarimax_summary["rmse"].iloc[0],
                        "MAPE": raw_sarimax_summary["mape_pct"].iloc[0],
                        "Mean bias": raw_sarimax_summary["mean_bias"].iloc[0],
                    }
                ]
            ),
        ],
        ignore_index=True,
    )
    ranking_comment("SARIMAX raw instead of calibrated", raw_instead, "MAE")
    robustness = save_table("ROBUSTNESS_CHECKS", pd.DataFrame(robustness_rows), priority=True)

    room_night_map = target_context[["week_code", "same_week_room_nights"]].rename(columns={"week_code": "Week label"})
    revenue_rows = []
    revenue_methods = [
        ("Naive", "Naive signed error"),
        ("SARIMAX calibrated", "SARIMAX calibrated signed error"),
        ("ML", "ML signed error"),
        ("Group A", "Group A mean signed error"),
        ("Group B", "Group B mean signed error"),
    ]
    revenue_base = week_level.merge(room_night_map, on="Week label", how="left")
    total_room_nights = revenue_base["same_week_room_nights"].sum()
    for label, error_col in revenue_methods:
        approx_difference = (revenue_base[error_col] * revenue_base["same_week_room_nights"]).sum()
        mean_error = revenue_base[error_col].mean()
        revenue_rows.append(
            {
                "Method/group": label,
                "Mean signed price error": mean_error,
                "Total target-period room-nights": total_room_nights,
                "Approximate revenue difference": approx_difference,
                "Direction: underpricing or overpricing": "underpricing" if mean_error < 0 else "overpricing" if mean_error > 0 else "neutral",
                "Caution note": "Approximate only: uses 2025 same-week occupied room-nights as expected target-period room-night proxy.",
            }
        )
    revenue_implication = save_table("APPROXIMATE_REVENUE_IMPLICATION", pd.DataFrame(revenue_rows))

    weekly_by_year = daily.copy()
    weekly_by_year["week_of_season"] = np.ceil(weekly_by_year["day_of_season"] / 7).astype(int)
    weekly_by_year_summary = (
        weekly_by_year.groupby(["year", "week_of_season"], as_index=False)
        .agg(
            **{
                "Average public rate": ("public_rate", "mean"),
                "Average occupancy %": ("occupancy_pct", lambda x: x.mean() * 100),
            }
        )
        .rename(columns={"year": "Year", "week_of_season": "Week of season"})
    )
    save_table("WEEKLY_SEASONAL_RATE_OCCUPANCY_BY_YEAR", weekly_by_year_summary)

    # Figures: seasonal context.
    plt.figure(figsize=(9, 5))
    sns.lineplot(data=monthly, x="Month", y="Average occupancy %", hue="Year", marker="o", palette="tab10")
    plt.xticks(MONTH_ORDER, [MONTH_LABELS[m] for m in MONTH_ORDER])
    plt.title("Figure 1: Monthly Average Occupancy By Year")
    plt.ylabel("Average occupancy %")
    save_figure("FIGURE_01_MONTHLY_OCCUPANCY_BY_YEAR")

    plt.figure(figsize=(9, 5))
    sns.lineplot(data=monthly, x="Month", y="Average public rate", hue="Year", marker="o", palette="tab10")
    plt.xticks(MONTH_ORDER, [MONTH_LABELS[m] for m in MONTH_ORDER])
    plt.title("Figure 2: Monthly Average Public Rate By Year")
    plt.ylabel("Average public rate (EUR)")
    save_figure("FIGURE_02_MONTHLY_PUBLIC_RATE_BY_YEAR")

    plt.figure(figsize=(10, 5))
    sns.lineplot(data=weekly_by_year_summary, x="Week of season", y="Average public rate", hue="Year", palette="tab10")
    plt.title("Figure 1C: Weekly Average Public Rate Across The Season")
    plt.ylabel("Average public rate (EUR)")
    save_figure("FIGURE_01C_WEEKLY_PUBLIC_RATE_BY_YEAR")

    plt.figure(figsize=(10, 5))
    sns.lineplot(data=weekly_by_year_summary, x="Week of season", y="Average occupancy %", hue="Year", palette="tab10")
    plt.title("Figure 1D: Weekly Average Occupancy Across The Season")
    plt.ylabel("Average occupancy %")
    save_figure("FIGURE_01D_WEEKLY_OCCUPANCY_BY_YEAR")

    # Figures: week-level predictions and errors.
    prediction_long = week_level.melt(
        id_vars=["Week label", "Target price"],
        value_vars=[
            "Naive prediction",
            "SARIMAX calibrated prediction",
            "ML prediction",
            "Group A mean prediction",
            "Group B mean prediction",
        ],
        var_name="Method",
        value_name="Predicted price",
    )
    target_line = week_level[["Week label", "Target price"]].rename(columns={"Target price": "Predicted price"})
    target_line["Method"] = "Target price"
    prediction_plot = pd.concat([prediction_long, target_line], ignore_index=True)
    plt.figure(figsize=(10, 5.5))
    sns.lineplot(data=prediction_plot, x="Week label", y="Predicted price", hue="Method", marker="o")
    plt.title("Figure 3: Weekly Target Prices Versus Method And Group Predictions")
    plt.ylabel("EUR per room-night")
    save_figure("FIGURE_03_WEEKLY_TARGET_VERSUS_PREDICTIONS")

    heatmap_data = week_level.set_index("Week label")[[
        "Naive absolute error",
        "SARIMAX calibrated absolute error",
        "ML absolute error",
        "Group A mean absolute error",
        "Group B mean absolute error",
    ]].rename(
        columns={
            "Naive absolute error": "Naive",
            "SARIMAX calibrated absolute error": "SARIMAX calibrated",
            "ML absolute error": "ML",
            "Group A mean absolute error": "Group A",
            "Group B mean absolute error": "Group B",
        }
    )
    plt.figure(figsize=(8.5, 4.8))
    sns.heatmap(heatmap_data.T, annot=True, fmt=".1f", cmap="YlOrRd", cbar_kws={"label": "Absolute error (EUR)"})
    plt.title("Figure 4: Absolute Error By Method And Week")
    save_figure("FIGURE_04_ABSOLUTE_ERROR_HEATMAP")

    signed_long = week_level.melt(
        id_vars="Week label",
        value_vars=[
            "Naive signed error",
            "SARIMAX calibrated signed error",
            "ML signed error",
            "Group A mean signed error",
            "Group B mean signed error",
        ],
        var_name="Method",
        value_name="Signed error",
    )
    signed_long["Method"] = signed_long["Method"].str.replace(" signed error", "", regex=False).str.replace(" mean", "", regex=False)
    plt.figure(figsize=(10, 5.5))
    sns.barplot(data=signed_long, x="Week label", y="Signed error", hue="Method")
    plt.axhline(0, color="black", linewidth=1)
    plt.title("Figure 4B: Signed Error By Week And Method")
    plt.ylabel("Prediction minus target (EUR)")
    save_figure("FIGURE_04B_SIGNED_ERROR_BY_WEEK_AND_METHOD")

    plt.figure(figsize=(9, 5))
    sns.barplot(data=final_ranking.sort_values("MAE", ascending=False), x="MAE", y="Method/group", hue="Category: model or human", dodge=False)
    plt.title("Figure 5: Final MAE Ranking")
    plt.xlabel("MAE (EUR)")
    plt.ylabel("")
    save_figure("FIGURE_05_FINAL_MAE_RANKING")

    plt.figure(figsize=(9, 5))
    bias_plot = final_ranking.sort_values("Mean bias")
    sns.barplot(data=bias_plot, x="Mean bias", y="Method/group", hue="Category: model or human", dodge=False)
    plt.axvline(0, color="black", linewidth=1)
    plt.title("Figure 6: Mean Bias By Method And Group")
    plt.xlabel("Mean signed error (EUR)")
    plt.ylabel("")
    save_figure("FIGURE_06_MEAN_BIAS_BY_METHOD_GROUP")

    plt.figure(figsize=(8, 5))
    sns.boxplot(data=participant_level, x="Group", y="Participant MAE", hue="Group", palette="Set2", dodge=False, showfliers=False)
    sns.stripplot(data=participant_level, x="Group", y="Participant MAE", color="black", alpha=0.65, jitter=0.18, size=4)
    plt.title("Figure 7: Participant MAE Distribution By Group")
    save_figure("FIGURE_07_PARTICIPANT_MAE_DISTRIBUTION_BY_GROUP")

    plt.figure(figsize=(8, 5))
    sns.boxplot(data=participant_level, x="Group", y="Participant mean bias", hue="Group", palette="Set2", dodge=False, showfliers=False)
    sns.stripplot(data=participant_level, x="Group", y="Participant mean bias", color="black", alpha=0.65, jitter=0.18, size=4)
    plt.axhline(0, color="black", linewidth=1)
    plt.title("Figure 8: Participant Bias Distribution By Group")
    save_figure("FIGURE_08_PARTICIPANT_BIAS_DISTRIBUTION_BY_GROUP")

    plt.figure(figsize=(8, 5))
    sns.regplot(data=participant_level, x="Pricing familiarity score", y="Participant MAE", scatter=False, color="black")
    sns.scatterplot(data=participant_level, x="Pricing familiarity score", y="Participant MAE", hue="Group", palette="Set2", s=55)
    plt.title("Figure 9: Familiarity Score Versus MAE")
    save_figure("FIGURE_09_FAMILIARITY_SCORE_VERSUS_MAE")

    plt.figure(figsize=(8, 5))
    sns.regplot(data=participant_level, x="Pricing comfort score", y="Participant MAE", scatter=False, color="black")
    sns.scatterplot(data=participant_level, x="Pricing comfort score", y="Participant MAE", hue="Group", palette="Set2", s=55)
    plt.title("Figure 10: Comfort Score Versus MAE")
    save_figure("FIGURE_10_COMFORT_SCORE_VERSUS_MAE")

    sarimax_plot = week_level[["Week label", "Target price", "SARIMAX raw prediction if available", "SARIMAX calibrated prediction"]].melt(
        id_vars="Week label", var_name="Series", value_name="Price"
    )
    plt.figure(figsize=(9, 5))
    sns.lineplot(data=sarimax_plot, x="Week label", y="Price", hue="Series", marker="o")
    plt.title("Figure 11: Raw SARIMAX Versus Calibrated SARIMAX And Target")
    plt.ylabel("EUR per room-night")
    save_figure("FIGURE_11_RAW_VERSUS_CALIBRATED_SARIMAX")

    sarimax_mae_plot = pd.DataFrame(
        {
            "Model": ["Raw strict daily SARIMAX", "Calibrated strict daily SARIMAX"],
            "MAE": [raw_sarimax_summary["mae"].iloc[0], cal_sarimax_summary["mae"].iloc[0]],
        }
    )
    plt.figure(figsize=(7, 4.5))
    sns.barplot(data=sarimax_mae_plot, x="Model", y="MAE", color="#4C78A8")
    plt.xticks(rotation=15, ha="right")
    plt.title("Figure 11B: Raw And Calibrated SARIMAX MAE")
    plt.ylabel("MAE (EUR)")
    save_figure("FIGURE_11B_SARIMAX_RAW_CALIBRATED_MAE")

    plt.figure(figsize=(9, 6))
    top_features = ml_importance.head(15).sort_values("Importance")
    sns.barplot(data=top_features, x="Importance", y="Feature name", hue="Feature type", dodge=False)
    plt.title("Figure 12: Top 15 ML Feature Importances")
    plt.ylabel("")
    save_figure("FIGURE_12_ML_TOP_15_FEATURE_IMPORTANCES")

    plt.figure(figsize=(8, 5))
    sns.barplot(data=ml_group_importance.sort_values("Total importance"), x="Total importance", y="Feature group", color="#59A14F")
    plt.title("Figure 13: Total Feature Importance By Feature Group")
    plt.ylabel("")
    save_figure("FIGURE_13_ML_FEATURE_GROUP_IMPORTANCE")

    plt.figure(figsize=(8, 5))
    sns.barplot(data=improvement.sort_values("Percentage improvement versus naive"), x="Percentage improvement versus naive", y="Method/group", color="#F28E2B")
    plt.axvline(0, color="black", linewidth=1)
    plt.title("Figure 14: Improvement Versus Naive Benchmark")
    plt.xlabel("Improvement versus naive (%)")
    plt.ylabel("")
    save_figure("FIGURE_14_IMPROVEMENT_VERSUS_NAIVE")

    plt.figure(figsize=(8, 5))
    sns.barplot(data=revenue_implication.sort_values("Approximate revenue difference"), x="Approximate revenue difference", y="Method/group", color="#E15759")
    plt.axvline(0, color="black", linewidth=1)
    plt.title("Figure 15: Approximate Revenue Implication")
    plt.xlabel("Approximate revenue difference (EUR)")
    plt.ylabel("")
    save_figure("FIGURE_15_APPROXIMATE_REVENUE_IMPLICATION")

    # Excel workbook with all requested tables and useful supplements.
    table_files = sorted(TABLE_DIR.glob("*.csv"))
    excel_path = OUTPUT_DIR / "dissertation_results_tables.xlsx"
    try:
        with pd.ExcelWriter(excel_path) as writer:
            for table_file in table_files:
                sheet_name = table_file.stem[:31]
                pd.read_csv(table_file).to_excel(writer, sheet_name=sheet_name, index=False)
        excel_status = f"Excel workbook written: {excel_path.name}"
    except Exception as exc:
        excel_status = f"Excel workbook not written: {exc}"

    manifest = pd.DataFrame(
        {
            "Output type": ["table"] * len(table_files) + ["figure"] * len(list(FIGURE_DIR.glob("*.png"))),
            "File": [str(path.relative_to(OUTPUT_DIR)) for path in table_files] + [str(path.relative_to(OUTPUT_DIR)) for path in sorted(FIGURE_DIR.glob("*.png"))],
        }
    )
    manifest.to_csv(OUTPUT_DIR / "PACKAGE_MANIFEST.csv", index=False)

    readme = OUTPUT_DIR / "README_RESULTS_PACKAGE.md"
    readme.write_text(
        "# Dissertation Results Package\n\n"
        "Generated from the current submission-facing files in `data/`.\n\n"
        "## Priority Tables\n\n"
        "The user's requested priority tables are copied into `priority_tables/` and also appear in `tables/`.\n\n"
        "1. `WEEK_LEVEL_PREDICTIONS_AND_ERRORS.csv`\n"
        "2. `PARTICIPANT_LEVEL_RESULTS.csv`\n"
        "3. `HUMAN_GROUP_DISTRIBUTION_SUMMARY.csv`\n"
        "4. `FINAL_MODEL_HUMAN_RANKING.csv`\n"
        "5. `ML_MODEL_FEATURE_IMPORTANCE.csv`\n"
        "6. `ML_FEATURE_GROUP_IMPORTANCE.csv`\n"
        "7. `MODEL_CONFIGURATION_SUMMARY.csv`\n"
        "8. `ROBUSTNESS_CHECKS.csv`\n\n"
        "## Notes\n\n"
        "- Signed error is prediction minus target, so negative values mean underpricing.\n"
        "- `MODEL_PERFORMANCE_FULL` uses absolute weekly errors for the min, max, and standard deviation weekly-error columns.\n"
        "- Approximate revenue implication uses 2025 same-week occupied room-nights as a proxy for target-period room-nights.\n"
        "- Weekly SARIMAX is included as a diagnostic model, not as the main classical model.\n\n"
        f"{excel_status}\n",
        encoding="utf-8",
    )

    print("Generated dissertation results package")
    print(f"Output directory: {OUTPUT_DIR}")
    print(f"Tables: {len(table_files)}")
    print(f"Figures: {len(list(FIGURE_DIR.glob('*.png')))}")
    print(excel_status)


if __name__ == "__main__":
    main()