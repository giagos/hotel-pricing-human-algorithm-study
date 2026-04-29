from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "anonymized_augmented_daily_room_nights.csv"
OUTPUT_DIR = ROOT / "price_occupancy_regression"


def regression_metrics(y_actual: np.ndarray, y_predicted: np.ndarray, parameter_count: int) -> dict[str, float]:
    residuals = y_actual - y_predicted
    sample_size = y_actual.size
    rss = float(np.sum(residuals**2))
    rmse = float(np.sqrt(rss / sample_size))
    mae = float(np.mean(np.abs(residuals)))
    tss = float(np.sum((y_actual - np.mean(y_actual)) ** 2))
    r_squared = float(1 - rss / tss) if tss else np.nan
    aic = float(sample_size * np.log(rss / sample_size) + 2 * parameter_count) if rss > 0 else float("-inf")
    bic = float(sample_size * np.log(rss / sample_size) + parameter_count * np.log(sample_size)) if rss > 0 else float("-inf")
    return {
        "sample_size": sample_size,
        "rmse": rmse,
        "mae": mae,
        "r_squared": r_squared,
        "aic": aic,
        "bic": bic,
    }


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    daily = pd.read_csv(DATA_PATH, parse_dates=["date"])

    regression_data = daily[["date", "year", "source_period", "occupancy_pct", "public_rate"]].copy()
    regression_data["occupancy_percent"] = regression_data["occupancy_pct"] * 100
    regression_data = regression_data.dropna(subset=["occupancy_percent", "public_rate"])
    regression_data = regression_data[(regression_data["occupancy_percent"] > 0) & (regression_data["public_rate"] > 0)]
    regression_data = regression_data[np.abs(np.log(regression_data["occupancy_percent"])) > 1e-12].copy()

    x = regression_data["occupancy_percent"].to_numpy(dtype=float)
    y = regression_data["public_rate"].to_numpy(dtype=float)
    log_x = np.log(x)

    model_predictions: dict[str, np.ndarray] = {}
    model_rows: list[dict[str, object]] = []

    candidate_specs = [
        ("Linear", "price = a + b * occupancy_percent", x, y, False),
        ("Logarithmic", "price = a + b * ln(occupancy_percent)", log_x, y, False),
        ("Inverse logarithmic", "price = a + b / ln(occupancy_percent)", 1 / log_x, y, False),
        ("Exponential", "price = a * exp(b * occupancy_percent)", x, np.log(y), True),
    ]

    for model_name, formula, predictor, target, exponentiate in candidate_specs:
        design = np.column_stack([np.ones_like(predictor), predictor])
        coefficients = np.linalg.lstsq(design, target, rcond=None)[0]
        fitted = design @ coefficients
        yhat = np.exp(fitted) if exponentiate else fitted
        metrics = regression_metrics(y, yhat, parameter_count=2)
        model_predictions[model_name] = yhat
        if exponentiate:
            intercept = float(np.exp(coefficients[0]))
            slope = float(coefficients[1])
        else:
            intercept = float(coefficients[0])
            slope = float(coefficients[1])
        model_rows.append(
            {
                "model": model_name,
                "formula": formula,
                "intercept_or_a": intercept,
                "slope_or_b": slope,
                **metrics,
            }
        )

    comparison = pd.DataFrame(model_rows).sort_values("rmse").reset_index(drop=True)
    comparison.insert(0, "rank_by_rmse", np.arange(1, len(comparison) + 1))
    comparison.to_csv(OUTPUT_DIR / "PRICE_OCCUPANCY_REGRESSION_MODEL_COMPARISON.csv", index=False)

    grid = np.linspace(x.min(), x.max(), 250)
    grid_log = np.log(grid)
    curve_rows = []
    for _, row in comparison.iterrows():
        model_name = row["model"]
        if model_name == "Linear":
            y_grid = row["intercept_or_a"] + row["slope_or_b"] * grid
        elif model_name == "Logarithmic":
            y_grid = row["intercept_or_a"] + row["slope_or_b"] * grid_log
        elif model_name == "Inverse logarithmic":
            y_grid = row["intercept_or_a"] + row["slope_or_b"] / grid_log
        elif model_name == "Exponential":
            y_grid = row["intercept_or_a"] * np.exp(row["slope_or_b"] * grid)
        else:
            raise ValueError(f"Unknown model: {model_name}")
        curve_rows.append(pd.DataFrame({"occupancy_percent": grid, "predicted_public_rate": y_grid, "model": model_name}))
    curves = pd.concat(curve_rows, ignore_index=True)
    curves.to_csv(OUTPUT_DIR / "PRICE_OCCUPANCY_REGRESSION_CURVE_PREDICTIONS.csv", index=False)

    best_model = str(comparison.loc[0, "model"])
    palette = {
        "Linear": "#455A64",
        "Logarithmic": "#2E7D32",
        "Inverse logarithmic": "#B8651B",
        "Exponential": "#1F4E79",
    }
    line_widths = {model: 2.0 for model in palette}
    line_widths[best_model] = 3.4

    sns.set_theme(style="whitegrid")
    fig, ax = plt.subplots(figsize=(12, 7))
    sns.scatterplot(
        data=regression_data,
        x="occupancy_percent",
        y="public_rate",
        hue="year",
        palette="viridis",
        alpha=0.52,
        edgecolor="none",
        ax=ax,
    )
    for model_name, model_curve in curves.groupby("model"):
        ax.plot(
            model_curve["occupancy_percent"],
            model_curve["predicted_public_rate"],
            label=f"{model_name} fit",
            color=palette[model_name],
            linewidth=line_widths[model_name],
        )
    ax.set_title("Public Rate vs Occupancy Percentage: Candidate Regression Curves")
    ax.set_xlabel("Occupancy percentage")
    ax.set_ylabel("Public rate, EUR per room-night")
    ax.legend(loc="best", frameon=True)
    plt.tight_layout()
    fig.savefig(OUTPUT_DIR / "PRICE_OCCUPANCY_REGRESSION_CURVES.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    residual_table = regression_data[["date", "year", "source_period", "occupancy_percent", "public_rate"]].copy()
    for model_name, yhat in model_predictions.items():
        residual_table[f"{model_name.lower().replace(' ', '_')}_prediction"] = yhat
        residual_table[f"{model_name.lower().replace(' ', '_')}_residual"] = y - yhat
    residual_table.to_csv(OUTPUT_DIR / "PRICE_OCCUPANCY_REGRESSION_RESIDUALS.csv", index=False)

    fig, ax = plt.subplots(figsize=(12, 6))
    residual_column = f"{best_model.lower().replace(' ', '_')}_residual"
    sns.scatterplot(
        data=residual_table,
        x="occupancy_percent",
        y=residual_column,
        hue="year",
        palette="viridis",
        alpha=0.55,
        edgecolor="none",
        ax=ax,
    )
    ax.axhline(0, color="black", linewidth=1.2, linestyle="--")
    ax.set_title(f"Residuals For Best Price-Occupancy Regression: {best_model}")
    ax.set_xlabel("Occupancy percentage")
    ax.set_ylabel("Actual public rate minus fitted public rate")
    plt.tight_layout()
    fig.savefig(OUTPUT_DIR / "PRICE_OCCUPANCY_REGRESSION_RESIDUALS.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    print("Price-occupancy regression complete")
    print(f"Rows used: {len(regression_data)}")
    print(f"Best model by RMSE: {best_model}")
    print(comparison[["rank_by_rmse", "model", "rmse", "mae", "r_squared", "aic"]].round(4).to_string(index=False))


if __name__ == "__main__":
    main()