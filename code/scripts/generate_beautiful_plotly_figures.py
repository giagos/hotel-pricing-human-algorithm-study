from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


ROOT = Path(__file__).resolve().parents[1]
PACKAGE_DIR = ROOT / "dissertation_results_package"
TABLE_DIR = PACKAGE_DIR / "tables"
OUTPUT_DIR = PACKAGE_DIR / "figures_plotly_beautiful"

WIDTH = 1300
HEIGHT = 760
BAR_HEIGHT = 820

METHOD_COLORS = {
    "Target price": "#111827",
    "Naive prediction": "#EF4444",
    "SARIMAX calibrated prediction": "#2563EB",
    "ML prediction": "#059669",
    "Group A mean prediction": "#F59E0B",
    "Group B mean prediction": "#7C3AED",
    "Naive": "#EF4444",
    "SARIMAX calibrated": "#2563EB",
    "ML": "#059669",
    "Group A": "#F59E0B",
    "Group B": "#7C3AED",
}


def table(name: str) -> pd.DataFrame:
    return pd.read_csv(TABLE_DIR / f"{name}.csv")


def clean_label(text: str) -> str:
    return (
        text.replace(" prediction", "")
        .replace(" mean", "")
        .replace(" absolute error", "")
        .replace(" signed error", "")
        .replace("SARIMAX calibrated", "Calibrated SARIMAX")
    )


def finish(fig: go.Figure, title: str, x_title: str | None = None, y_title: str | None = None, height: int = HEIGHT) -> go.Figure:
    fig.update_layout(
        template="plotly_white",
        title={"text": title, "x": 0.02, "xanchor": "left", "font": {"size": 24, "family": "Arial"}},
        width=WIDTH,
        height=height,
        font={"family": "Arial", "size": 15, "color": "#1F2937"},
        paper_bgcolor="white",
        plot_bgcolor="white",
        margin={"l": 90, "r": 45, "t": 95, "b": 85},
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.02, "xanchor": "right", "x": 1},
        hovermode="x unified",
    )
    fig.update_xaxes(title=x_title, showline=True, linewidth=1, linecolor="#CBD5E1", gridcolor="#E5E7EB")
    fig.update_yaxes(title=y_title, showline=True, linewidth=1, linecolor="#CBD5E1", gridcolor="#E5E7EB")
    return fig


def save(fig: go.Figure, name: str) -> None:
    html_path = OUTPUT_DIR / f"{name}.html"
    png_path = OUTPUT_DIR / f"{name}.png"
    fig.write_html(html_path, include_plotlyjs="cdn", full_html=True)
    fig.write_image(png_path, scale=2)


def line_fig(df: pd.DataFrame, x: str, y: str, color: str, title: str, y_title: str, name: str, markers: bool = True) -> None:
    fig = px.line(df, x=x, y=y, color=color, markers=markers, color_discrete_sequence=px.colors.qualitative.Safe)
    fig.update_traces(line={"width": 3}, marker={"size": 8})
    finish(fig, title, x_title=x, y_title=y_title)
    save(fig, name)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    monthly = table("MONTHLY_OCCUPANCY_AND_RATE_BY_YEAR")
    weekly = table("WEEKLY_SEASONAL_RATE_OCCUPANCY_BY_YEAR")
    week_level = table("WEEK_LEVEL_PREDICTIONS_AND_ERRORS")
    final_ranking = table("FINAL_MODEL_HUMAN_RANKING")
    participant = table("PARTICIPANT_LEVEL_RESULTS")
    ml_importance = table("ML_MODEL_FEATURE_IMPORTANCE")
    ml_group_importance = table("ML_FEATURE_GROUP_IMPORTANCE")
    improvement = table("IMPROVEMENT_VERSUS_NAIVE")
    revenue = table("APPROXIMATE_REVENUE_IMPLICATION")
    model_perf = table("MODEL_PERFORMANCE_FULL")

    # Figure 1 and 2: Monthly seasonal context.
    line_fig(
        monthly,
        "Month label",
        "Average occupancy %",
        "Year",
        "Figure 1: Monthly Average Occupancy By Year",
        "Average occupancy (%)",
        "FIGURE_01_MONTHLY_OCCUPANCY_BY_YEAR_PLOTLY",
    )
    line_fig(
        monthly,
        "Month label",
        "Average public rate",
        "Year",
        "Figure 2: Monthly Average Public Rate By Year",
        "Average public rate (EUR)",
        "FIGURE_02_MONTHLY_PUBLIC_RATE_BY_YEAR_PLOTLY",
    )

    line_fig(
        weekly,
        "Week of season",
        "Average public rate",
        "Year",
        "Figure 1C: Weekly Average Public Rate Across The Season",
        "Average public rate (EUR)",
        "FIGURE_01C_WEEKLY_PUBLIC_RATE_BY_YEAR_PLOTLY",
    )
    line_fig(
        weekly,
        "Week of season",
        "Average occupancy %",
        "Year",
        "Figure 1D: Weekly Average Occupancy Across The Season",
        "Average occupancy (%)",
        "FIGURE_01D_WEEKLY_OCCUPANCY_BY_YEAR_PLOTLY",
    )

    # Figure 3: Target versus all major predictions.
    prediction_cols = [
        "Target price",
        "Naive prediction",
        "SARIMAX calibrated prediction",
        "ML prediction",
        "Group A mean prediction",
        "Group B mean prediction",
    ]
    prediction_long = week_level.melt(id_vars="Week label", value_vars=prediction_cols, var_name="Series", value_name="EUR")
    prediction_long["Series"] = prediction_long["Series"].map(clean_label)
    fig = px.line(
        prediction_long,
        x="Week label",
        y="EUR",
        color="Series",
        markers=True,
        color_discrete_map={clean_label(k): v for k, v in METHOD_COLORS.items()},
    )
    fig.update_traces(line={"width": 3}, marker={"size": 9})
    finish(fig, "Figure 3: Weekly Target Prices Versus Predictions", "Target week", "EUR per room-night")
    save(fig, "FIGURE_03_WEEKLY_TARGET_VERSUS_PREDICTIONS_PLOTLY")

    # Figure 4: Absolute error heatmap.
    abs_cols = [
        "Naive absolute error",
        "SARIMAX calibrated absolute error",
        "ML absolute error",
        "Group A mean absolute error",
        "Group B mean absolute error",
    ]
    heatmap = week_level.set_index("Week label")[abs_cols].T
    heatmap.index = [clean_label(i) for i in heatmap.index]
    fig = px.imshow(
        heatmap,
        text_auto=".1f",
        aspect="auto",
        color_continuous_scale="YlOrRd",
        labels={"x": "Week", "y": "Method/group", "color": "Absolute error"},
    )
    finish(fig, "Figure 4: Absolute Error Heatmap By Method And Week", "Week", "Method/group", height=690)
    save(fig, "FIGURE_04_ABSOLUTE_ERROR_HEATMAP_PLOTLY")

    # Figure 4B: Signed error by week.
    signed_cols = [
        "Naive signed error",
        "SARIMAX calibrated signed error",
        "ML signed error",
        "Group A mean signed error",
        "Group B mean signed error",
    ]
    signed_long = week_level.melt(id_vars="Week label", value_vars=signed_cols, var_name="Method", value_name="Signed error")
    signed_long["Method"] = signed_long["Method"].map(clean_label)
    fig = px.bar(
        signed_long,
        x="Week label",
        y="Signed error",
        color="Method",
        barmode="group",
        color_discrete_map={clean_label(k): v for k, v in METHOD_COLORS.items()},
    )
    fig.add_hline(y=0, line_color="#111827", line_width=1.5)
    finish(fig, "Figure 4B: Signed Error By Week And Method", "Target week", "Prediction minus target (EUR)")
    save(fig, "FIGURE_04B_SIGNED_ERROR_BY_WEEK_AND_METHOD_PLOTLY")

    # Figure 5 and 6: Ranking and bias.
    ranking_plot = final_ranking.sort_values("MAE", ascending=True)
    fig = px.bar(
        ranking_plot,
        x="MAE",
        y="Method/group",
        orientation="h",
        color="Category: model or human",
        text="MAE",
        color_discrete_map={"model": "#2563EB", "human": "#7C3AED"},
    )
    fig.update_traces(texttemplate="%{text:.2f}", textposition="outside")
    finish(fig, "Figure 5: Final MAE Ranking", "MAE (EUR)", "", height=BAR_HEIGHT)
    save(fig, "FIGURE_05_FINAL_MAE_RANKING_PLOTLY")

    bias_plot = final_ranking.sort_values("Mean bias", ascending=True)
    fig = px.bar(
        bias_plot,
        x="Mean bias",
        y="Method/group",
        orientation="h",
        color="Category: model or human",
        text="Mean bias",
        color_discrete_map={"model": "#2563EB", "human": "#7C3AED"},
    )
    fig.add_vline(x=0, line_color="#111827", line_width=1.5)
    fig.update_traces(texttemplate="%{text:.2f}", textposition="outside")
    finish(fig, "Figure 6: Mean Bias By Method And Group", "Mean signed error (EUR)", "", height=BAR_HEIGHT)
    save(fig, "FIGURE_06_MEAN_BIAS_BY_METHOD_GROUP_PLOTLY")

    # Human participant figures.
    fig = px.box(
        participant,
        x="Group",
        y="Participant MAE",
        color="Group",
        points="all",
        color_discrete_map={"A": "#F59E0B", "B": "#7C3AED"},
    )
    finish(fig, "Figure 7: Participant MAE Distribution By Group", "Group", "Participant MAE (EUR)")
    save(fig, "FIGURE_07_PARTICIPANT_MAE_DISTRIBUTION_BY_GROUP_PLOTLY")

    fig = px.box(
        participant,
        x="Group",
        y="Participant mean bias",
        color="Group",
        points="all",
        color_discrete_map={"A": "#F59E0B", "B": "#7C3AED"},
    )
    fig.add_hline(y=0, line_color="#111827", line_width=1.5)
    finish(fig, "Figure 8: Participant Bias Distribution By Group", "Group", "Participant mean bias (EUR)")
    save(fig, "FIGURE_08_PARTICIPANT_BIAS_DISTRIBUTION_BY_GROUP_PLOTLY")

    fig = px.scatter(
        participant,
        x="Pricing familiarity score",
        y="Participant MAE",
        color="Group",
        trendline="ols",
        hover_name="Participant ID",
        color_discrete_map={"A": "#F59E0B", "B": "#7C3AED"},
    )
    fig.update_traces(marker={"size": 10, "line": {"width": 1, "color": "white"}}, selector={"mode": "markers"})
    finish(fig, "Figure 9: Familiarity Score Versus MAE", "Pricing familiarity score", "Participant MAE (EUR)")
    save(fig, "FIGURE_09_FAMILIARITY_SCORE_VERSUS_MAE_PLOTLY")

    fig = px.scatter(
        participant,
        x="Pricing comfort score",
        y="Participant MAE",
        color="Group",
        trendline="ols",
        hover_name="Participant ID",
        color_discrete_map={"A": "#F59E0B", "B": "#7C3AED"},
    )
    fig.update_traces(marker={"size": 10, "line": {"width": 1, "color": "white"}}, selector={"mode": "markers"})
    finish(fig, "Figure 10: Comfort Score Versus MAE", "Pricing comfort score", "Participant MAE (EUR)")
    save(fig, "FIGURE_10_COMFORT_SCORE_VERSUS_MAE_PLOTLY")

    # SARIMAX figures.
    sarimax_cols = ["Target price", "SARIMAX raw prediction if available", "SARIMAX calibrated prediction"]
    sarimax_long = week_level.melt(id_vars="Week label", value_vars=sarimax_cols, var_name="Series", value_name="EUR")
    sarimax_long["Series"] = sarimax_long["Series"].replace(
        {
            "Target price": "Target price",
            "SARIMAX raw prediction if available": "Raw strict daily SARIMAX",
            "SARIMAX calibrated prediction": "Calibrated strict daily SARIMAX",
        }
    )
    fig = px.line(sarimax_long, x="Week label", y="EUR", color="Series", markers=True, color_discrete_sequence=["#111827", "#93C5FD", "#2563EB"])
    fig.update_traces(line={"width": 3}, marker={"size": 9})
    finish(fig, "Figure 11: Raw SARIMAX Versus Calibrated SARIMAX And Target", "Target week", "EUR per room-night")
    save(fig, "FIGURE_11_RAW_VERSUS_CALIBRATED_SARIMAX_PLOTLY")

    sarimax_perf = model_perf[model_perf["Model"].isin(["Raw SARIMAX", "Calibrated SARIMAX"])]
    fig = px.bar(sarimax_perf, x="Model", y="MAE", text="MAE", color="Model", color_discrete_sequence=["#93C5FD", "#2563EB"])
    fig.update_traces(texttemplate="%{text:.2f}", textposition="outside")
    finish(fig, "Figure 11B: Raw And Calibrated SARIMAX MAE", "Model", "MAE (EUR)", height=650)
    save(fig, "FIGURE_11B_SARIMAX_RAW_CALIBRATED_MAE_PLOTLY")

    # ML feature figures.
    top_features = ml_importance.sort_values("Importance", ascending=False).head(15).sort_values("Importance")
    fig = px.bar(
        top_features,
        x="Importance",
        y="Feature name",
        color="Feature type",
        orientation="h",
        text="Importance",
        color_discrete_sequence=px.colors.qualitative.Safe,
    )
    fig.update_traces(texttemplate="%{text:.3f}", textposition="outside")
    finish(fig, "Figure 12: Top 15 ML Feature Importances", "Permutation importance", "", height=900)
    save(fig, "FIGURE_12_ML_TOP_15_FEATURE_IMPORTANCES_PLOTLY")

    group_plot = ml_group_importance.sort_values("Total importance")
    fig = px.bar(
        group_plot,
        x="Total importance",
        y="Feature group",
        orientation="h",
        text="Total importance",
        color="Feature group",
        color_discrete_sequence=px.colors.qualitative.Safe,
    )
    fig.update_traces(texttemplate="%{text:.3f}", textposition="outside")
    finish(fig, "Figure 13: Total Feature Importance By Feature Group", "Total importance", "", height=690)
    save(fig, "FIGURE_13_ML_FEATURE_GROUP_IMPORTANCE_PLOTLY")

    # Improvement and revenue implication.
    improvement_plot = improvement.sort_values("Percentage improvement versus naive")
    fig = px.bar(
        improvement_plot,
        x="Percentage improvement versus naive",
        y="Method/group",
        orientation="h",
        text="Percentage improvement versus naive",
        color="Percentage improvement versus naive",
        color_continuous_scale="RdYlGn",
    )
    fig.add_vline(x=0, line_color="#111827", line_width=1.5)
    fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
    finish(fig, "Figure 14: Improvement Versus Naive Benchmark", "Improvement versus naive (%)", "", height=730)
    save(fig, "FIGURE_14_IMPROVEMENT_VERSUS_NAIVE_PLOTLY")

    revenue_plot = revenue.sort_values("Approximate revenue difference")
    fig = px.bar(
        revenue_plot,
        x="Approximate revenue difference",
        y="Method/group",
        orientation="h",
        text="Approximate revenue difference",
        color="Direction: underpricing or overpricing",
        color_discrete_map={"underpricing": "#EF4444", "overpricing": "#7C3AED"},
    )
    fig.add_vline(x=0, line_color="#111827", line_width=1.5)
    fig.update_traces(texttemplate="%{text:,.0f}", textposition="outside")
    finish(fig, "Figure 15: Approximate Revenue Implication", "Approximate revenue difference (EUR)", "", height=760)
    save(fig, "FIGURE_15_APPROXIMATE_REVENUE_IMPLICATION_PLOTLY")

    manifest = pd.DataFrame(
        {
            "figure_file": sorted(path.name for path in OUTPUT_DIR.glob("*.png")),
            "html_file": sorted(path.name for path in OUTPUT_DIR.glob("*.html")),
        }
    )
    manifest.to_csv(OUTPUT_DIR / "BEAUTIFUL_FIGURE_MANIFEST.csv", index=False)
    print(f"Generated {len(list(OUTPUT_DIR.glob('*.png')))} PNG figures and {len(list(OUTPUT_DIR.glob('*.html')))} HTML figures")
    print(f"Output directory: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()