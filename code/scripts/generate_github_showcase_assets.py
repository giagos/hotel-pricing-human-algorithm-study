from __future__ import annotations

import html
import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
TABLE_DIR = ROOT / "dissertation_results_package" / "tables"
OUTPUT_DIR = ROOT / "dissertation_results_package" / "github_showcase"
AUTHOR = "Giagkos Kapetanakis"

SERIES = {
    "Target price": {"column": "Target price", "color": "#111827"},
    "Booking-informed ML": {"column": "ML prediction", "color": "#00856f"},
    "Group B human": {"column": "Group B mean prediction", "color": "#7c3aed"},
    "Calibrated SARIMAX": {"column": "SARIMAX calibrated prediction", "color": "#2563eb"},
    "Naive benchmark": {"column": "Naive prediction", "color": "#ef4444"},
    "Group A human": {"column": "Group A mean prediction", "color": "#f59e0b"},
}

METHOD_COLORS = {
    "Booking-informed ML uplift model": "#00856f",
    "Group B human mean participant": "#7c3aed",
    "Calibrated strict daily SARIMAX model": "#2563eb",
    "Naive benchmark": "#ef4444",
    "Group A human mean participant": "#f59e0b",
}


def table(name: str) -> pd.DataFrame:
    return pd.read_csv(TABLE_DIR / f"{name}.csv")


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def fmt(value: float, digits: int = 2) -> str:
    return f"{value:.{digits}f}"


def money(value: float) -> str:
    return f"EUR {value:,.0f}"


def svg_card(x: int, y: int, width: int, height: int, title: str, value: str, detail: str, color: str) -> str:
    return f"""
    <g filter="url(#softShadow)">
      <rect x="{x}" y="{y}" width="{width}" height="{height}" rx="22" fill="#ffffff" opacity="0.96"/>
      <rect x="{x}" y="{y}" width="7" height="{height}" rx="3.5" fill="{color}"/>
      <text x="{x + 26}" y="{y + 31}" class="card-title">{esc(title)}</text>
      <text x="{x + 26}" y="{y + 70}" class="card-value" fill="{color}">{esc(value)}</text>
      <text x="{x + 26}" y="{y + 91}" class="card-detail">{esc(detail)}</text>
    </g>
    """


def line_points(weekly: pd.DataFrame, column: str, x0: int, y0: int, width: int, height: int, min_y: float, max_y: float) -> list[tuple[float, float]]:
    points = []
    step = width / (len(weekly) - 1)
    for index, value in enumerate(weekly[column].astype(float)):
        x = x0 + index * step
        y = y0 + height - ((value - min_y) / (max_y - min_y) * height)
        points.append((x, y))
    return points


def polyline(points: list[tuple[float, float]], color: str, width: float = 4.0, dash: str | None = None) -> str:
    dash_part = f' stroke-dasharray="{dash}"' if dash else ""
    point_text = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    circles = "".join(
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5.5" fill="#ffffff" stroke="{color}" stroke-width="3"/>'
        for x, y in points
    )
    return f'<polyline points="{point_text}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"{dash_part}/>{circles}'


def make_hero(final_ranking: pd.DataFrame, weekly: pd.DataFrame, participant_count: int) -> None:
    ml = final_ranking.loc[final_ranking["Method/group"].eq("Booking-informed ML uplift model")].iloc[0]
    group_b = final_ranking.loc[final_ranking["Method/group"].eq("Group B human mean participant")].iloc[0]
    sarimax = final_ranking.loc[final_ranking["Method/group"].eq("Calibrated strict daily SARIMAX model")].iloc[0]
    naive = final_ranking.loc[final_ranking["Method/group"].eq("Naive benchmark")].iloc[0]

    chart_x = 682
    chart_y = 176
    chart_w = 392
    chart_h = 188
    min_y = 350
    max_y = 416

    chart_lines = []
    for label in ["Target price", "Booking-informed ML", "Group B human", "Calibrated SARIMAX", "Naive benchmark"]:
        config = SERIES[label]
        dash = "9 8" if label == "Target price" else None
        chart_lines.append(polyline(line_points(weekly, config["column"], chart_x, chart_y, chart_w, chart_h, min_y, max_y), config["color"], dash=dash))

    week_labels = "".join(
      f'<text x="{chart_x + index * chart_w / 5:.1f}" y="{chart_y + chart_h + 30}" class="axis-label" text-anchor="middle">{esc(label)}</text>'
        for index, label in enumerate(weekly["Week label"])
    )
    grid = "".join(
        f'<line x1="{chart_x}" y1="{chart_y + y}" x2="{chart_x + chart_w}" y2="{chart_y + y}" stroke="#dbe4f0" stroke-width="1"/>'
        for y in [0, 47, 94, 141, 188]
    )
    legend_items = [
        ("Target", "#111827", 658, 432, "9 8"),
        ("ML", "#00856f", 758, 432, None),
        ("Group B", "#7c3aed", 830, 432, None),
        ("SARIMAX", "#2563eb", 658, 462, None),
        ("Naive", "#ef4444", 805, 462, None),
    ]
    legend = "".join(
        f'<line x1="{x}" y1="{y}" x2="{x + 32}" y2="{y}" stroke="{color}" stroke-width="4" stroke-linecap="round" {f"stroke-dasharray=\"{dash}\"" if dash else ""}/><text x="{x + 40}" y="{y + 5}" class="legend-text">{esc(label)}</text>'
        for label, color, x, y, dash in legend_items
    )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="680" viewBox="0 0 1200 680" role="img" aria-labelledby="title desc">
  <title id="title">Hotel Pricing Human Algorithm Study thesis showcase</title>
  <desc id="desc">A GitHub README hero graphic for the thesis study by Giagkos Kapetanakis showing model and human pricing performance.</desc>
  <defs>
    <linearGradient id="heroGradient" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#103f5f"/>
      <stop offset="0.46" stop-color="#165a63"/>
      <stop offset="1" stop-color="#35245f"/>
    </linearGradient>
    <linearGradient id="accentGradient" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#2dd4bf"/>
      <stop offset="0.55" stop-color="#f59e0b"/>
      <stop offset="1" stop-color="#fb7185"/>
    </linearGradient>
    <filter id="softShadow" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="0" dy="14" stdDeviation="14" flood-color="#0f172a" flood-opacity="0.18"/>
    </filter>
    <style>
      .eyebrow {{ font: 700 18px Arial, sans-serif; letter-spacing: 3px; fill: #99f6e4; text-transform: uppercase; }}
      .title {{ font: 800 49px Arial, sans-serif; fill: #ffffff; }}
      .subtitle {{ font: 500 24px Arial, sans-serif; fill: #dbeafe; }}
      .byline {{ font: 700 24px Arial, sans-serif; fill: #ffffff; }}
      .small {{ font: 500 17px Arial, sans-serif; fill: #cbd5e1; }}
      .panel-title {{ font: 800 24px Arial, sans-serif; fill: #0f172a; }}
      .panel-subtitle {{ font: 500 15px Arial, sans-serif; fill: #475569; }}
      .card-title {{ font: 800 15px Arial, sans-serif; letter-spacing: 1px; fill: #64748b; text-transform: uppercase; }}
      .card-value {{ font: 800 37px Arial, sans-serif; }}
      .card-detail {{ font: 500 16px Arial, sans-serif; fill: #475569; }}
      .axis-label {{ font: 700 13px Arial, sans-serif; fill: #475569; }}
      .legend-text {{ font: 700 13px Arial, sans-serif; fill: #334155; }}
    </style>
  </defs>
  <rect width="1200" height="680" fill="#eef5f7"/>
  <rect x="34" y="34" width="1132" height="612" rx="32" fill="url(#heroGradient)"/>
  <path d="M34,502 C220,452 304,576 474,522 C646,468 705,363 878,414 C1039,462 1109,356 1166,330 L1166,646 L34,646 Z" fill="#ffffff" opacity="0.08"/>
  <rect x="82" y="87" width="276" height="6" rx="3" fill="url(#accentGradient)"/>
  <text x="82" y="130" class="eyebrow">Thesis Study</text>
  <text x="82" y="190" class="title">Hotel Pricing</text>
  <text x="82" y="248" class="title">Human Algorithm</text>
  <text x="82" y="306" class="title">Thesis Study</text>
  <text x="82" y="354" class="subtitle">Human judgement versus forecasting models</text>
  <text x="82" y="404" class="byline">By {esc(AUTHOR)}</text>
  <text x="82" y="443" class="small">Peak-season 2026 price forecasting for an</text>
  <text x="82" y="469" class="small">anonymized resort-hotel dataset.</text>

  <g filter="url(#softShadow)">
    <rect x="638" y="94" width="496" height="398" rx="28" fill="#ffffff" opacity="0.98"/>
    <text x="682" y="144" class="panel-title">Weekly price forecast story</text>
    <text x="682" y="169" class="panel-subtitle">Target, model forecasts, and human group means.</text>
    {grid}
    {''.join(chart_lines)}
    {week_labels}
    {legend}
  </g>

  {svg_card(82, 516, 235, 100, "Best model MAE", fmt(float(ml['MAE'])), "Booking-informed ML", "#00856f")}
  {svg_card(339, 516, 235, 100, "Best human MAE", fmt(float(group_b['MAE'])), "Group B benchmark", "#7c3aed")}
  {svg_card(596, 516, 235, 100, "Classical MAE", fmt(float(sarimax['MAE'])), "Calibrated SARIMAX", "#2563eb")}
  {svg_card(853, 516, 235, 100, "Participants", str(participant_count), "Evaluated responses", "#f59e0b")}
</svg>
"""
    (OUTPUT_DIR / "README_THESIS_HERO.svg").write_text(svg, encoding="utf-8")


def make_performance_story(final_ranking: pd.DataFrame, revenue: pd.DataFrame) -> None:
    width = 1200
    height = 650
    margin_left = 420
    bar_x = 450
    bar_max = 620
    max_mae = float(final_ranking["MAE"].max())
    rows = final_ranking.sort_values("MAE", ascending=True).reset_index(drop=True)
    bars = []
    for index, row in rows.iterrows():
        y = 150 + index * 82
        method = row["Method/group"]
        color = METHOD_COLORS.get(method, "#64748b")
        bar_width = max(20, float(row["MAE"]) / max_mae * bar_max)
        bars.append(
            f"""
  <g>
    <text x="{margin_left - 28}" y="{y + 28}" text-anchor="end" class="method">{esc(method)}</text>
    <rect x="{bar_x}" y="{y}" width="{bar_max}" height="36" rx="18" fill="#e2e8f0"/>
    <rect x="{bar_x}" y="{y}" width="{bar_width:.1f}" height="36" rx="18" fill="{color}"/>
    <text x="{bar_x + bar_width + 16:.1f}" y="{y + 25}" class="value">{fmt(float(row['MAE']))}</text>
    <text x="{bar_x - 22}" y="{y + 25}" text-anchor="end" class="rank">#{int(row['Rank'])}</text>
  </g>"""
        )

    ml_revenue = revenue.loc[revenue["Method/group"].eq("ML")].iloc[0]
    group_b_revenue = revenue.loc[revenue["Method/group"].eq("Group B")].iloc[0]
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">
  <title id="title">Final model and human MAE ranking</title>
  <desc id="desc">A custom README figure showing lower forecast error for the booking-informed machine-learning model.</desc>
  <defs>
    <filter id="softShadow" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="0" dy="12" stdDeviation="14" flood-color="#0f172a" flood-opacity="0.14"/>
    </filter>
    <style>
      .title {{ font: 800 44px Arial, sans-serif; fill: #102a43; }}
      .subtitle {{ font: 500 20px Arial, sans-serif; fill: #486581; }}
      .method {{ font: 700 17px Arial, sans-serif; fill: #243b53; }}
      .value {{ font: 800 18px Arial, sans-serif; fill: #102a43; }}
      .rank {{ font: 800 16px Arial, sans-serif; fill: #627d98; }}
      .pill-title {{ font: 800 15px Arial, sans-serif; letter-spacing: 1px; fill: #627d98; text-transform: uppercase; }}
      .pill-value {{ font: 800 31px Arial, sans-serif; fill: #102a43; }}
      .pill-note {{ font: 500 15px Arial, sans-serif; fill: #486581; }}
    </style>
  </defs>
  <rect width="{width}" height="{height}" fill="#f7fbfc"/>
  <text x="70" y="78" class="title">Forecasting performance, ranked by MAE</text>
  <text x="70" y="112" class="subtitle">Lower values indicate more accurate 2026 peak-season weekly price estimates.</text>
  <g filter="url(#softShadow)">
    <rect x="62" y="538" width="320" height="70" rx="20" fill="#ffffff"/>
    <text x="88" y="566" class="pill-title">ML revenue gap</text>
    <text x="88" y="596" class="pill-value">{money(float(ml_revenue['Approximate revenue difference']))}</text>
  </g>
  <g filter="url(#softShadow)">
    <rect x="408" y="538" width="320" height="70" rx="20" fill="#ffffff"/>
    <text x="434" y="566" class="pill-title">Group B revenue gap</text>
    <text x="434" y="596" class="pill-value">{money(float(group_b_revenue['Approximate revenue difference']))}</text>
  </g>
  <g filter="url(#softShadow)">
    <rect x="754" y="538" width="374" height="70" rx="20" fill="#ffffff"/>
    <text x="780" y="566" class="pill-title">Finding</text>
    <text x="780" y="596" class="pill-note">Booking signals improve the forecast most.</text>
  </g>
  {''.join(bars)}
</svg>
"""
    (OUTPUT_DIR / "README_PERFORMANCE_STORY.svg").write_text(svg, encoding="utf-8")


def make_weekly_strip(weekly: pd.DataFrame) -> None:
    chart_x = 82
    chart_y = 105
    chart_w = 1036
    chart_h = 238
    min_y = 350
    max_y = 416
    grid = "".join(
        f'<line x1="{chart_x}" y1="{chart_y + y}" x2="{chart_x + chart_w}" y2="{chart_y + y}" stroke="#e2e8f0" stroke-width="1"/>'
        for y in [0, 60, 120, 180, 240]
    )
    lines = []
    for label in ["Target price", "Booking-informed ML", "Group B human", "Calibrated SARIMAX", "Naive benchmark", "Group A human"]:
        config = SERIES[label]
        dash = "10 8" if label == "Target price" else None
        lines.append(polyline(line_points(weekly, config["column"], chart_x, chart_y, chart_w, chart_h, min_y, max_y), config["color"], width=4, dash=dash))
    labels = "".join(
        f'<text x="{chart_x + index * chart_w / 5:.1f}" y="{chart_y + chart_h + 42}" text-anchor="middle" class="axis">{esc(label)}</text>'
        for index, label in enumerate(weekly["Week label"])
    )
    legend_positions = [
      (82, 420),
      (258, 420),
      (488, 420),
      (690, 420),
      (908, 420),
      (82, 448),
    ]
    legend = "".join(
      f'<line x1="{x}" y1="{y}" x2="{x + 28}" y2="{y}" stroke="{config["color"]}" stroke-width="5" stroke-linecap="round"/>'
      f'<text x="{x + 38}" y="{y + 5}" class="legendText">{esc(label)}</text>'
      for (label, config), (x, y) in zip(SERIES.items(), legend_positions)
    )
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="460" viewBox="0 0 1200 460" role="img" aria-labelledby="title desc">
  <title id="title">Weekly 2026 target price forecast strip</title>
  <desc id="desc">A line plot comparing target prices with human and algorithmic predictions across six target weeks.</desc>
  <defs>
    <style>
      .title {{ font: 800 34px Arial, sans-serif; fill: #102a43; }}
      .subtitle {{ font: 500 18px Arial, sans-serif; fill: #486581; }}
      .axis {{ font: 800 15px Arial, sans-serif; fill: #486581; }}
      .legendText {{ font: 700 14px Arial, sans-serif; fill: #334155; }}
    </style>
  </defs>
  <rect width="1200" height="460" fill="#ffffff"/>
  <text x="82" y="58" class="title">Six-week peak-season forecast comparison</text>
  <text x="82" y="86" class="subtitle">The booking-informed model follows the held-out 2026 target more closely than the naive baseline.</text>
  {grid}
  {''.join(lines)}
  {labels}
  {legend}
</svg>
"""
    (OUTPUT_DIR / "README_WEEKLY_FORECAST_STRIP.svg").write_text(svg, encoding="utf-8")


HTML_TEMPLATE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Hotel Pricing Thesis Interactive Explorer</title>
  <style>
    :root {
      --ink: #102a43;
      --muted: #486581;
      --line: #d9e2ec;
      --page: #f7fbfc;
      --card: #ffffff;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: Arial, sans-serif;
      color: var(--ink);
      background: var(--page);
    }
    header {
      padding: 42px min(6vw, 72px) 28px;
      color: #fff;
      background: linear-gradient(135deg, #103f5f, #165a63 48%, #35245f);
    }
    header p { max-width: 920px; color: #dbeafe; font-size: 18px; line-height: 1.5; }
    h1 { margin: 0; font-size: clamp(34px, 5vw, 62px); line-height: 1.02; }
    h2 { margin: 0 0 18px; font-size: 28px; }
    main { padding: 28px min(6vw, 72px) 56px; display: grid; gap: 24px; }
    .grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 16px; }
    .card, .panel {
      background: var(--card);
      border: 1px solid #e6edf3;
      border-radius: 18px;
      box-shadow: 0 18px 40px rgba(16, 42, 67, 0.08);
    }
    .card { padding: 20px; }
    .label { color: var(--muted); font-size: 12px; font-weight: 800; letter-spacing: 1.1px; text-transform: uppercase; }
    .value { display: block; margin-top: 8px; font-size: 34px; font-weight: 800; }
    .note { color: var(--muted); margin-top: 4px; font-size: 14px; }
    .panel { padding: 22px; }
    .controls { display: flex; flex-wrap: wrap; gap: 10px; margin: 8px 0 20px; }
    button, label.toggle {
      border: 1px solid var(--line);
      background: #fff;
      border-radius: 999px;
      padding: 9px 13px;
      font-weight: 800;
      color: var(--ink);
      cursor: pointer;
    }
    label.toggle { display: inline-flex; align-items: center; gap: 8px; }
    input { accent-color: #00856f; }
    svg { width: 100%; height: auto; overflow: visible; }
    .tooltip {
      position: fixed;
      display: none;
      pointer-events: none;
      background: #102a43;
      color: #fff;
      padding: 9px 11px;
      border-radius: 10px;
      font-size: 13px;
      box-shadow: 0 12px 28px rgba(16, 42, 67, 0.22);
      z-index: 20;
    }
    .footer-note { color: var(--muted); line-height: 1.45; }
    @media (max-width: 840px) {
      .grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    }
    @media (max-width: 520px) {
      .grid { grid-template-columns: 1fr; }
      header, main { padding-left: 18px; padding-right: 18px; }
    }
  </style>
</head>
<body>
  <header>
    <div class="label" style="color:#99f6e4">Thesis study by Giagkos Kapetanakis</div>
    <h1>Hotel Pricing Human Algorithm Study</h1>
    <p>Explore how human pricing decisions compare with a naive baseline, calibrated SARIMAX, and a booking-informed machine-learning uplift model across six held-out 2026 peak-season target weeks.</p>
  </header>
  <main>
    <section class="grid" id="summaryCards"></section>

    <section class="panel">
      <h2>Weekly Forecast Explorer</h2>
      <div class="controls" id="seriesControls"></div>
      <svg id="lineChart" viewBox="0 0 1040 470" role="img" aria-label="Interactive weekly forecast line chart"></svg>
    </section>

    <section class="panel">
      <h2>Final Ranking</h2>
      <svg id="rankingChart" viewBox="0 0 1040 430" role="img" aria-label="Interactive MAE ranking chart"></svg>
    </section>

    <p class="footer-note">This standalone explorer uses only local HTML, CSS, SVG, and JavaScript. GitHub README pages cannot run JavaScript inline, so this file is designed to be opened directly in a browser or published through GitHub Pages.</p>
  </main>
  <div class="tooltip" id="tooltip"></div>
  <script>
    const weeklyData = __WEEKLY_DATA__;
    const rankingData = __RANKING_DATA__;
    const seriesConfig = __SERIES_CONFIG__;

    const summaryCards = document.querySelector('#summaryCards');
    const topModel = rankingData.find(row => row.method === 'Booking-informed ML uplift model');
    const groupB = rankingData.find(row => row.method === 'Group B human mean participant');
    const sarimax = rankingData.find(row => row.method === 'Calibrated strict daily SARIMAX model');
    const naive = rankingData.find(row => row.method === 'Naive benchmark');
    const cards = [
      ['Best model MAE', topModel.mae.toFixed(2), 'Booking-informed ML'],
      ['Best human MAE', groupB.mae.toFixed(2), 'Group B benchmark'],
      ['Classical MAE', sarimax.mae.toFixed(2), 'Calibrated SARIMAX'],
      ['Naive baseline MAE', naive.mae.toFixed(2), 'Prior-year carry-forward']
    ];
    summaryCards.innerHTML = cards.map(card => `<article class="card"><span class="label">${card[0]}</span><span class="value">${card[1]}</span><div class="note">${card[2]}</div></article>`).join('');

    const controls = document.querySelector('#seriesControls');
    controls.innerHTML = seriesConfig.map(item => `<label class="toggle"><input type="checkbox" value="${item.key}" ${item.defaultOn ? 'checked' : ''}> ${item.label}</label>`).join('');
    controls.addEventListener('change', drawLineChart);

    const tooltip = document.querySelector('#tooltip');
    function showTip(event, text) {
      tooltip.textContent = text;
      tooltip.style.left = `${event.clientX + 14}px`;
      tooltip.style.top = `${event.clientY + 14}px`;
      tooltip.style.display = 'block';
    }
    function hideTip() { tooltip.style.display = 'none'; }
    function svgEl(name, attrs = {}) {
      const el = document.createElementNS('http://www.w3.org/2000/svg', name);
      Object.entries(attrs).forEach(([key, value]) => el.setAttribute(key, value));
      return el;
    }
    function addText(svg, x, y, text, attrs = {}) {
      const el = svgEl('text', { x, y, ...attrs });
      el.textContent = text;
      svg.appendChild(el);
      return el;
    }
    function drawLineChart() {
      const svg = document.querySelector('#lineChart');
      svg.innerHTML = '';
      const selected = [...controls.querySelectorAll('input:checked')].map(input => input.value);
      const activeSeries = seriesConfig.filter(item => selected.includes(item.key));
      const x0 = 82, y0 = 38, w = 860, h = 310, minY = 350, maxY = 416;
      for (let i = 0; i <= 4; i++) {
        const y = y0 + (h / 4) * i;
        svg.appendChild(svgEl('line', { x1: x0, y1: y, x2: x0 + w, y2: y, stroke: '#d9e2ec', 'stroke-width': 1 }));
        addText(svg, 34, y + 5, String(Math.round(maxY - ((maxY - minY) / 4) * i)), { fill: '#486581', 'font-size': 13, 'font-weight': 700 });
      }
      weeklyData.forEach((row, index) => {
        const x = x0 + (w / (weeklyData.length - 1)) * index;
        addText(svg, x, y0 + h + 36, row.week, { fill: '#486581', 'font-size': 14, 'font-weight': 800, 'text-anchor': 'middle' });
      });
      activeSeries.forEach(series => {
        const points = weeklyData.map((row, index) => {
          const x = x0 + (w / (weeklyData.length - 1)) * index;
          const y = y0 + h - ((row[series.key] - minY) / (maxY - minY) * h);
          return [x, y, row[series.key], row.week];
        });
        const path = svgEl('polyline', {
          points: points.map(point => `${point[0]},${point[1]}`).join(' '),
          fill: 'none', stroke: series.color, 'stroke-width': 4, 'stroke-linecap': 'round', 'stroke-linejoin': 'round',
          'stroke-dasharray': series.key === 'target' ? '10 8' : ''
        });
        svg.appendChild(path);
        points.forEach(point => {
          const circle = svgEl('circle', { cx: point[0], cy: point[1], r: 7, fill: '#fff', stroke: series.color, 'stroke-width': 3 });
          circle.addEventListener('mousemove', event => showTip(event, `${series.label} ${point[3]}: EUR ${point[2].toFixed(2)}`));
          circle.addEventListener('mouseleave', hideTip);
          svg.appendChild(circle);
        });
      });
      activeSeries.forEach((series, index) => {
        const x = 84 + (index % 3) * 275;
        const y = 415 + Math.floor(index / 3) * 28;
        svg.appendChild(svgEl('line', { x1: x, y1: y, x2: x + 34, y2: y, stroke: series.color, 'stroke-width': 5, 'stroke-linecap': 'round' }));
        addText(svg, x + 44, y + 5, series.label, { fill: '#334155', 'font-size': 14, 'font-weight': 800 });
      });
    }
    function drawRankingChart() {
      const svg = document.querySelector('#rankingChart');
      svg.innerHTML = '';
      const x0 = 360, y0 = 46, maxW = 580;
      const maxMAE = Math.max(...rankingData.map(row => row.mae));
      rankingData.forEach((row, index) => {
        const y = y0 + index * 70;
        const barW = (row.mae / maxMAE) * maxW;
        addText(svg, x0 - 22, y + 28, `#${row.rank}`, { fill: '#627d98', 'font-size': 15, 'font-weight': 800, 'text-anchor': 'end' });
        addText(svg, x0 - 58, y + 28, row.method, { fill: '#243b53', 'font-size': 15, 'font-weight': 800, 'text-anchor': 'end' });
        svg.appendChild(svgEl('rect', { x: x0, y, width: maxW, height: 34, rx: 17, fill: '#e2e8f0' }));
        const bar = svgEl('rect', { x: x0, y, width: barW, height: 34, rx: 17, fill: row.color });
        bar.addEventListener('mousemove', event => showTip(event, `${row.method}: MAE ${row.mae.toFixed(2)}, bias ${row.bias.toFixed(2)}`));
        bar.addEventListener('mouseleave', hideTip);
        svg.appendChild(bar);
        addText(svg, x0 + barW + 14, y + 24, row.mae.toFixed(2), { fill: '#102a43', 'font-size': 16, 'font-weight': 800 });
      });
    }
    drawLineChart();
    drawRankingChart();
  </script>
</body>
</html>
"""


def make_interactive_html(final_ranking: pd.DataFrame, weekly: pd.DataFrame) -> None:
    weekly_records = []
    for _, row in weekly.iterrows():
        weekly_records.append(
            {
                "week": row["Week label"],
                "target": float(row["Target price"]),
                "ml": float(row["ML prediction"]),
                "groupB": float(row["Group B mean prediction"]),
                "sarimax": float(row["SARIMAX calibrated prediction"]),
                "naive": float(row["Naive prediction"]),
                "groupA": float(row["Group A mean prediction"]),
            }
        )
    ranking_records = []
    for _, row in final_ranking.sort_values("MAE", ascending=True).iterrows():
        method = row["Method/group"]
        ranking_records.append(
            {
                "rank": int(row["Rank"]),
                "method": method,
                "category": row["Category: model or human"],
                "mae": float(row["MAE"]),
                "bias": float(row["Mean bias"]),
                "color": METHOD_COLORS.get(method, "#64748b"),
            }
        )
    series_config = [
        {"key": "target", "label": "Target price", "color": "#111827", "defaultOn": True},
        {"key": "ml", "label": "Booking-informed ML", "color": "#00856f", "defaultOn": True},
        {"key": "groupB", "label": "Group B human", "color": "#7c3aed", "defaultOn": True},
        {"key": "sarimax", "label": "Calibrated SARIMAX", "color": "#2563eb", "defaultOn": True},
        {"key": "naive", "label": "Naive benchmark", "color": "#ef4444", "defaultOn": False},
        {"key": "groupA", "label": "Group A human", "color": "#f59e0b", "defaultOn": False},
    ]
    html_text = (
        HTML_TEMPLATE.replace("__WEEKLY_DATA__", json.dumps(weekly_records, indent=2))
        .replace("__RANKING_DATA__", json.dumps(ranking_records, indent=2))
        .replace("__SERIES_CONFIG__", json.dumps(series_config, indent=2))
    )
    (OUTPUT_DIR / "interactive_performance_explorer.html").write_text(html_text, encoding="utf-8")


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    final_ranking = table("FINAL_MODEL_HUMAN_RANKING")
    weekly = table("WEEK_LEVEL_PREDICTIONS_AND_ERRORS")
    revenue = table("APPROXIMATE_REVENUE_IMPLICATION")
    participant_count = len(table("PARTICIPANT_LEVEL_RESULTS"))

    make_hero(final_ranking, weekly, participant_count)
    make_performance_story(final_ranking, revenue)
    make_weekly_strip(weekly)
    make_interactive_html(final_ranking, weekly)

    manifest = pd.DataFrame(
        [
            {"asset": "README_THESIS_HERO.svg", "type": "static SVG", "purpose": "Front-page thesis hero graphic"},
            {"asset": "README_PERFORMANCE_STORY.svg", "type": "static SVG", "purpose": "Custom MAE ranking and impact summary"},
            {"asset": "README_WEEKLY_FORECAST_STRIP.svg", "type": "static SVG", "purpose": "Weekly target versus forecast comparison"},
            {"asset": "interactive_performance_explorer.html", "type": "interactive HTML", "purpose": "Standalone forecast and ranking explorer"},
        ]
    )
    manifest.to_csv(OUTPUT_DIR / "GITHUB_SHOWCASE_MANIFEST.csv", index=False)
    print(f"Wrote GitHub showcase assets to {OUTPUT_DIR}")


if __name__ == "__main__":
    main()