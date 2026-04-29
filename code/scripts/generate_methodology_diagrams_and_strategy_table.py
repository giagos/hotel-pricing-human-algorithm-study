from __future__ import annotations

from pathlib import Path
from textwrap import fill

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT / "methodology_diagrams"

DARK = "#222222"
MID = "#555555"
LIGHT_LINE = "#B8B8B8"
WHITE = "#FFFFFF"
PALE = "#F6F6F6"
PALE_ALT = "#FAFAFA"


def setup_figure(width: float, height: float):
    fig, ax = plt.subplots(figsize=(width, height), dpi=260)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    fig.patch.set_facecolor(WHITE)
    ax.set_facecolor(WHITE)
    return fig, ax


def diagram_title(ax, text: str):
    ax.text(
        0.5,
        0.965,
        text,
        ha="center",
        va="top",
        fontsize=9.4,
        fontweight="bold",
        color=DARK,
    )
    ax.plot([0.24, 0.76], [0.932, 0.932], color=LIGHT_LINE, linewidth=0.45)


def box(ax, x, y, w, h, heading, body="", fill=WHITE, edge=DARK, heading_size=6.8, body_size=5.6):
    rect = Rectangle(
        (x - w / 2, y - h / 2),
        w,
        h,
        linewidth=0.62,
        edgecolor=edge,
        facecolor=fill,
        joinstyle="miter",
    )
    ax.add_patch(rect)
    if body:
        ax.text(
            x,
            y + h * 0.18,
            heading,
            ha="center",
            va="center",
            fontsize=heading_size,
            fontweight="bold",
            color=DARK,
        )
        ax.text(
            x,
            y - h * 0.22,
            body,
            ha="center",
            va="center",
            fontsize=body_size,
            color=MID,
            linespacing=1.18,
        )
    else:
        ax.text(
            x,
            y,
            heading,
            ha="center",
            va="center",
            fontsize=heading_size,
            fontweight="bold",
            color=DARK,
            linespacing=1.15,
        )
    return rect


def arrow(ax, start, end, rad=0.0, lw=0.85):
    patch = FancyArrowPatch(
        start,
        end,
        arrowstyle="-|>",
        mutation_scale=7.5,
        linewidth=lw,
        color=MID,
        connectionstyle=f"arc3,rad={rad}",
        shrinkA=3,
        shrinkB=3,
    )
    ax.add_patch(patch)
    return patch


def wrapped(text: str, width: int = 42) -> str:
    return fill(text, width=width)


def save(fig, filename: str):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUTPUT_DIR / filename, bbox_inches="tight", facecolor=WHITE, dpi=320)
    plt.close(fig)


def diagram_01_data_analysis_workflow():
    fig, ax = setup_figure(5.4, 6.7)
    diagram_title(ax, "Diagram 1. Data analysis workflow")
    nodes = [
        ("I", "Hotel data", "Booking and room-night records"),
        ("II", "Preparation", "Cleaning, anonymisation, price transformation"),
        ("III", "Validation", "Capacity, duplicate, missingness, season checks"),
        ("IV", "Aggregation", "Daily, weekly, and participant-level tables"),
        ("V", "Algorithmic modelling", "Naive benchmark, SARIMAX, booking-informed ML"),
        ("VI", "Human decision study", "Group A and Group B price recommendations"),
        ("VII", "Evaluation", "MAE, RMSE, MAPE, bias, revenue proxy"),
        ("VIII", "Interpretation", "Comparison of model and human judgement"),
    ]
    ys = [0.85, 0.755, 0.66, 0.565, 0.47, 0.375, 0.28, 0.185]
    w = 0.66
    h = 0.064
    for index, (label, heading, body) in enumerate(nodes):
        y = ys[index]
        fill_colour = PALE if index % 2 else WHITE
        box(ax, 0.54, y, w, h, heading, wrapped(body, 48), fill=fill_colour, heading_size=6.8, body_size=5.4)
        ax.text(0.15, y, label, ha="center", va="center", fontsize=6.2, color=DARK, fontweight="bold")
        ax.plot([0.18, 0.235], [y, y], color=LIGHT_LINE, linewidth=0.45)
        if index < len(ys) - 1:
            arrow(ax, (0.54, y - h / 2), (0.54, ys[index + 1] + h / 2), lw=0.58)
    save(fig, "DIAGRAM_01_DATA_ANALYSIS_WORKFLOW.png")


def diagram_02_human_design():
    fig, ax = setup_figure(6.6, 4.55)
    diagram_title(ax, "Diagram 2. Human decision-study design")
    box(ax, 0.5, 0.84, 0.26, 0.058, "Participant pool", fill=WHITE)
    box(ax, 0.5, 0.72, 0.26, 0.058, "Allocation", fill=PALE)
    arrow(ax, (0.5, 0.81), (0.5, 0.75), lw=0.62)

    box(ax, 0.27, 0.55, 0.30, 0.082, "Group A", "Historical information only", fill=WHITE)
    box(ax, 0.73, 0.55, 0.30, 0.082, "Group B", "Historical information + context", fill=WHITE)
    arrow(ax, (0.5, 0.69), (0.27, 0.593), rad=0.05, lw=0.62)
    arrow(ax, (0.5, 0.69), (0.73, 0.593), rad=-0.05, lw=0.62)

    box(ax, 0.27, 0.36, 0.30, 0.066, "Weekly price choices", "w7-w12", fill=PALE_ALT)
    box(ax, 0.73, 0.36, 0.30, 0.066, "Weekly price choices", "w7-w12", fill=PALE_ALT)
    arrow(ax, (0.27, 0.508), (0.27, 0.394), lw=0.62)
    arrow(ax, (0.73, 0.508), (0.73, 0.394), lw=0.62)

    box(ax, 0.5, 0.20, 0.38, 0.058, "Comparison with target prices", fill=WHITE)
    arrow(ax, (0.27, 0.327), (0.5, 0.233), rad=-0.05, lw=0.62)
    arrow(ax, (0.73, 0.327), (0.5, 0.233), rad=0.05, lw=0.62)

    box(ax, 0.5, 0.09, 0.30, 0.052, "MAE, RMSE, MAPE, bias", fill=PALE, heading_size=6.4)
    arrow(ax, (0.5, 0.171), (0.5, 0.116), lw=0.62)
    save(fig, "DIAGRAM_02_HUMAN_DECISION_STUDY_DESIGN.png")


def diagram_03_algorithmic_pipeline():
    fig, ax = setup_figure(7.8, 5.1)
    diagram_title(ax, "Diagram 3. Algorithmic modelling pipeline")
    box(ax, 0.5, 0.84, 0.27, 0.064, "Training data", "2023-2025", fill=WHITE)
    box(ax, 0.5, 0.705, 0.48, 0.074, "Feature construction", "Calendar, seasonal, lagged, and booking-derived variables", fill=PALE)
    arrow(ax, (0.5, 0.807), (0.5, 0.742), lw=0.62)

    x_positions = [0.20, 0.50, 0.80]
    model_nodes = [
        ("Naive", "2025 same-week benchmark"),
        ("SARIMAX", "Strict daily model with calibration"),
        ("Booking-informed ML", "Uplift model using booking signals"),
    ]
    for x, (heading, body) in zip(x_positions, model_nodes):
        box(ax, x, 0.505, 0.23, 0.122, heading, wrapped(body, 29), fill=WHITE, heading_size=6.7, body_size=5.4)
        arrow(ax, (0.5, 0.668), (x, 0.568), rad=0.07 if x < 0.5 else -0.07 if x > 0.5 else 0, lw=0.62)
        box(ax, x, 0.305, 0.21, 0.054, "Weekly predictions", fill=PALE_ALT, heading_size=6.2)
        arrow(ax, (x, 0.443), (x, 0.333), lw=0.62)

    box(ax, 0.5, 0.155, 0.36, 0.064, "Evaluation window", "2026 w7-w12", fill=WHITE)
    for x in x_positions:
        arrow(ax, (x, 0.278), (0.5, 0.188), rad=-0.04 if x < 0.5 else 0.04 if x > 0.5 else 0, lw=0.62)

    box(ax, 0.5, 0.055, 0.28, 0.048, "MAE, RMSE, MAPE, bias", fill=PALE, heading_size=6.2)
    arrow(ax, (0.5, 0.123), (0.5, 0.081), lw=0.62)
    save(fig, "DIAGRAM_03_ALGORITHMIC_MODELLING_PIPELINE.png")


def diagram_04_evaluation_logic():
    fig, ax = setup_figure(5.1, 5.35)
    diagram_title(ax, "Diagram 4. Evaluation logic")
    nodes = [
        ("Prediction - target", ""),
        ("Signed error", "Direction of over- or under-pricing"),
        ("Absolute error", "Magnitude of pricing mistake"),
        ("Summary metrics", "MAE, RMSE, MAPE, mean bias"),
        ("Commercial translation", "Error x proxy room-nights"),
        ("Approximate revenue implication", "Directional managerial estimate"),
    ]
    ys = [0.81, 0.675, 0.54, 0.405, 0.27, 0.135]
    h = 0.068
    for index, (heading, body) in enumerate(nodes):
        y = ys[index]
        fill_colour = PALE if index % 2 else WHITE
        box(ax, 0.5, y, 0.58, h, heading, body, fill=fill_colour, heading_size=6.9, body_size=5.5)
        if index < len(nodes) - 1:
            arrow(ax, (0.5, y - h / 2), (0.5, ys[index + 1] + h / 2), lw=0.58)
    save(fig, "DIAGRAM_04_EVALUATION_LOGIC.png")


def strategy_table():
    rows = [
        {
            "Analysis stage": "Data validation",
            "Input data": "Booking-level, daily-level, room-night-level, target, and participant files",
            "Method used": "Capacity checks, duplicate checks, active-month checks, missing-value checks, adults-only consistency checks",
            "Output": "Dataset structure and validation evidence",
            "Dissertation purpose": "Protects the methodology by showing that each dataset level is coherent and suitable for analysis",
        },
        {
            "Analysis stage": "Seasonal descriptive analysis",
            "Input data": "Daily hotel operating records and historical weekly training prices",
            "Method used": "Monthly and weekly aggregation of occupancy, public rate, occupied rooms, and revenue",
            "Output": "Seasonality tables and figures",
            "Dissertation purpose": "Demonstrates that the hotel pricing task is seasonal and commercially meaningful",
        },
        {
            "Analysis stage": "Naive benchmark",
            "Input data": "2025 same-week prices and 2026 answer-key prices",
            "Method used": "Same-week carry-forward forecast",
            "Output": "Naive predictions and error metrics",
            "Dissertation purpose": "Provides a simple baseline for judging whether more advanced methods add value",
        },
        {
            "Analysis stage": "SARIMAX modelling",
            "Input data": "Daily public-rate series and calendar/season-position variables",
            "Method used": "Strict daily SARIMAX with direct price-signal variables removed and historical uplift calibration applied",
            "Output": "Raw and calibrated SARIMAX predictions and diagnostics",
            "Dissertation purpose": "Provides an interpretable classical forecasting benchmark",
        },
        {
            "Analysis stage": "Booking-informed ML modelling",
            "Input data": "Daily hotel records, lagged previous-year signals, and booking-derived features",
            "Method used": "Random Forest uplift modelling with feature importance analysis",
            "Output": "ML predictions, model ranking, and feature-importance tables",
            "Dissertation purpose": "Tests whether richer booking-informed information improves forecasting accuracy",
        },
        {
            "Analysis stage": "Human Group A analysis",
            "Input data": "Group A participant responses",
            "Method used": "Participant-level and group-level error scoring",
            "Output": "Group A MAE, RMSE, MAPE, bias, and distribution summaries",
            "Dissertation purpose": "Evaluates human judgement under limited historical-information conditions",
        },
        {
            "Analysis stage": "Human Group B analysis",
            "Input data": "Group B participant responses",
            "Method used": "Participant-level and group-level error scoring",
            "Output": "Group B MAE, RMSE, MAPE, bias, and distribution summaries",
            "Dissertation purpose": "Evaluates whether enriched business/property context is associated with better pricing judgement",
        },
        {
            "Analysis stage": "Statistical group comparison",
            "Input data": "Participant-level Group A and Group B performance records",
            "Method used": "t-test, Mann-Whitney U test, Cohen's d, Cliff's delta, bootstrap confidence intervals, correlations, and regression",
            "Output": "Statistical comparison and context-score relationship tables",
            "Dissertation purpose": "Tests whether the observed human-group differences are statistically meaningful",
        },
        {
            "Analysis stage": "Revenue implication analysis",
            "Input data": "Signed price errors and proxy room-night counts",
            "Method used": "Approximate signed error multiplied by proxy room-nights",
            "Output": "Approximate revenue implication table and figure",
            "Dissertation purpose": "Translates forecasting error into managerial pricing significance",
        },
        {
            "Analysis stage": "Robustness checks",
            "Input data": "Model, human, diagnostic, and sensitivity results",
            "Method used": "Alternative rankings using MAE, RMSE, MAPE, absolute bias, diagnostic inclusion/exclusion, and feature exclusion",
            "Output": "Robustness-check table",
            "Dissertation purpose": "Prepares the findings for examiner scrutiny by testing whether conclusions change under alternative comparisons",
        },
    ]
    table = pd.DataFrame(rows)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    table.to_csv(OUTPUT_DIR / "TABLE_ANALYSIS_STRATEGY_SUMMARY.csv", index=False)


def main():
    plt.rcParams.update(
        {
            "font.family": "DejaVu Serif",
            "axes.edgecolor": DARK,
            "savefig.dpi": 320,
        }
    )
    diagram_01_data_analysis_workflow()
    diagram_02_human_design()
    diagram_03_algorithmic_pipeline()
    diagram_04_evaluation_logic()
    strategy_table()
    print("Generated classical methodology diagrams and strategy table")
    print("DIAGRAM_01_DATA_ANALYSIS_WORKFLOW.png")
    print("DIAGRAM_02_HUMAN_DECISION_STUDY_DESIGN.png")
    print("DIAGRAM_03_ALGORITHMIC_MODELLING_PIPELINE.png")
    print("DIAGRAM_04_EVALUATION_LOGIC.png")
    print("TABLE_ANALYSIS_STRATEGY_SUMMARY.csv")


if __name__ == "__main__":
    main()