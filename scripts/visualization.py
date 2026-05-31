"""Generate executive-level SVG visualization assets.

This project ships Matplotlib/Seaborn in requirements for a standard analyst
environment. The local Codex runtime used to build this artifact may not include
those plotting packages, so this script creates polished SVG chart assets using
Pandas plus native SVG.
"""

from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
CHART_DIR = PROJECT_ROOT / "outputs" / "charts"
TABLEAU_SCREENSHOT_DIR = PROJECT_ROOT / "tableau" / "dashboard_screenshots"

BG = "#07111f"
PANEL = "#0d1b2e"
PANEL_2 = "#11233a"
TEXT = "#f4f7fb"
MUTED = "#9fb0c7"
GRID = "#22344d"
CYAN = "#22d3ee"
BLUE = "#3b82f6"
PURPLE = "#a855f7"
EMERALD = "#34d399"
RED = "#fb4d67"
AMBER = "#f59e0b"
PINK = "#ec4899"
PALETTE = [CYAN, PURPLE, EMERALD, BLUE, RED, AMBER, PINK, "#14b8a6"]


def fmt_num(value: float) -> str:
    value = float(value)
    if abs(value) >= 1_000_000_000:
        return f"{value / 1_000_000_000:.2f}B"
    if abs(value) >= 1_000_000:
        return f"{value / 1_000_000:.2f}M"
    if abs(value) >= 1_000:
        return f"{value / 1_000:.1f}K"
    return f"{value:.0f}"


def pct(value: float) -> str:
    return f"{float(value):.1f}%"


def ensure_dirs() -> None:
    for path in [CHART_DIR, TABLEAU_SCREENSHOT_DIR]:
        path.mkdir(parents=True, exist_ok=True)


def svg_shell(title: str, subtitle: str, body: str, width: int = 1200, height: int = 720) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
  <defs>
    <linearGradient id="bg" x1="0" x2="1" y1="0" y2="1">
      <stop offset="0%" stop-color="#07111f"/>
      <stop offset="44%" stop-color="#111827"/>
      <stop offset="100%" stop-color="#151029"/>
    </linearGradient>
    <linearGradient id="accent" x1="0" x2="1">
      <stop offset="0%" stop-color="{CYAN}"/>
      <stop offset="50%" stop-color="{PURPLE}"/>
      <stop offset="100%" stop-color="{EMERALD}"/>
    </linearGradient>
    <filter id="glow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="5" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
  </defs>
  <rect width="{width}" height="{height}" fill="url(#bg)"/>
  <rect x="28" y="26" width="{width - 56}" height="{height - 52}" rx="8" fill="{PANEL}" opacity="0.82" stroke="#26364f"/>
  <rect x="28" y="26" width="{width - 56}" height="5" fill="url(#accent)"/>
  <text x="54" y="72" fill="{TEXT}" font-family="Inter, Segoe UI, Arial, sans-serif" font-size="30" font-weight="800">{escape(title)}</text>
  <text x="54" y="103" fill="{MUTED}" font-family="Inter, Segoe UI, Arial, sans-serif" font-size="15">{escape(subtitle)}</text>
  {body}
  <text x="{width - 54}" y="{height - 35}" fill="{MUTED}" text-anchor="end" font-family="Inter, Segoe UI, Arial, sans-serif" font-size="12">Spotify Streaming &amp; Music Trend Analysis</text>
</svg>"""


def save(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8")


def horizontal_bar_chart(data: pd.DataFrame, label_col: str, value_col: str, title: str, subtitle: str, path: Path) -> None:
    chart = data[[label_col, value_col]].head(12).copy()
    chart[value_col] = pd.to_numeric(chart[value_col], errors="coerce").fillna(0)
    max_value = max(chart[value_col].max(), 1)
    left, top = 270, 150
    row_h, bar_h = 42, 24
    plot_w = 820
    rows = []
    for i, row in chart.iterrows():
        y = top + i * row_h
        w = max(4, row[value_col] / max_value * plot_w)
        color = PALETTE[i % len(PALETTE)]
        label = escape(str(row[label_col])[:34])
        rows.append(f'<text x="64" y="{y + 18}" fill="{TEXT}" font-family="Inter, Segoe UI, Arial" font-size="15">{label}</text>')
        rows.append(f'<rect x="{left}" y="{y}" width="{plot_w}" height="{bar_h}" rx="6" fill="#17263d"/>')
        rows.append(f'<rect x="{left}" y="{y}" width="{w:.1f}" height="{bar_h}" rx="6" fill="{color}" filter="url(#glow)" opacity="0.92"/>')
        rows.append(f'<text x="{left + w + 10:.1f}" y="{y + 17}" fill="{MUTED}" font-family="Inter, Segoe UI, Arial" font-size="13">{fmt_num(row[value_col])}</text>')
    save(path, svg_shell(title, subtitle, "\n  ".join(rows)))


def line_chart(data: pd.DataFrame, date_col: str, value_col: str, title: str, subtitle: str, path: Path) -> None:
    chart = data[[date_col, value_col]].copy()
    chart[date_col] = pd.to_datetime(chart[date_col])
    chart[value_col] = pd.to_numeric(chart[value_col], errors="coerce").fillna(0)
    left, top, width, height = 82, 150, 1040, 420
    min_v, max_v = chart[value_col].min(), chart[value_col].max()
    if max_v == min_v:
        max_v += 1
    points = []
    for idx, row in chart.reset_index(drop=True).iterrows():
        x = left + idx / max(len(chart) - 1, 1) * width
        y = top + height - ((row[value_col] - min_v) / (max_v - min_v) * height)
        points.append((x, y, row))
    polyline = " ".join(f"{x:.1f},{y:.1f}" for x, y, _ in points)
    area = f"{left},{top + height} " + polyline + f" {left + width},{top + height}"
    elements = [
        f'<polygon points="{area}" fill="{CYAN}" opacity="0.11"/>',
        f'<polyline points="{polyline}" fill="none" stroke="{CYAN}" stroke-width="4" filter="url(#glow)"/>',
    ]
    for i in range(6):
        y = top + i * height / 5
        value = max_v - i * (max_v - min_v) / 5
        elements.append(f'<line x1="{left}" y1="{y:.1f}" x2="{left + width}" y2="{y:.1f}" stroke="{GRID}" stroke-width="1"/>')
        elements.append(f'<text x="{left - 12}" y="{y + 4:.1f}" fill="{MUTED}" text-anchor="end" font-family="Inter, Segoe UI, Arial" font-size="12">{fmt_num(value)}</text>')
    for idx, (x, y, row) in enumerate(points):
        if idx in {0, len(points) - 1} or idx % 4 == 0:
            elements.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{EMERALD}" stroke="{BG}" stroke-width="2"/>')
            label = pd.to_datetime(row[date_col]).strftime("%b %Y")
            elements.append(f'<text x="{x:.1f}" y="{top + height + 34}" fill="{MUTED}" text-anchor="middle" font-family="Inter, Segoe UI, Arial" font-size="11">{label}</text>')
    save(path, svg_shell(title, subtitle, "\n  ".join(elements)))


def donut_chart(data: pd.DataFrame, label_col: str, value_col: str, title: str, subtitle: str, path: Path) -> None:
    chart = data[[label_col, value_col]].head(8).copy()
    total = chart[value_col].sum()
    if total == 0:
        total = 1
    cx, cy, radius = 390, 365, 160
    circumference = 2 * np.pi * radius
    offset = 0
    elements = [f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="none" stroke="#17263d" stroke-width="42"/>']
    legend = []
    for i, row in chart.reset_index(drop=True).iterrows():
        share = row[value_col] / total
        dash = share * circumference
        color = PALETTE[i % len(PALETTE)]
        elements.append(
            f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="none" stroke="{color}" stroke-width="42" '
            f'stroke-dasharray="{dash:.1f} {circumference - dash:.1f}" stroke-dashoffset="{-offset:.1f}" '
            f'transform="rotate(-90 {cx} {cy})" opacity="0.94"/>'
        )
        offset += dash
        y = 185 + i * 46
        legend.append(f'<rect x="700" y="{y}" width="18" height="18" rx="4" fill="{color}"/>')
        legend.append(f'<text x="732" y="{y + 14}" fill="{TEXT}" font-family="Inter, Segoe UI, Arial" font-size="15">{escape(str(row[label_col])[:30])}</text>')
        legend.append(f'<text x="1068" y="{y + 14}" fill="{MUTED}" text-anchor="end" font-family="Inter, Segoe UI, Arial" font-size="14">{pct(share * 100)}</text>')
    elements.append(f'<text x="{cx}" y="{cy - 8}" fill="{TEXT}" text-anchor="middle" font-family="Inter, Segoe UI, Arial" font-size="30" font-weight="800">{fmt_num(total)}</text>')
    elements.append(f'<text x="{cx}" y="{cy + 24}" fill="{MUTED}" text-anchor="middle" font-family="Inter, Segoe UI, Arial" font-size="14">Total Streams</text>')
    save(path, svg_shell(title, subtitle, "\n  ".join(elements + legend)))


def heatmap(data: pd.DataFrame, title: str, subtitle: str, path: Path) -> None:
    df = data.copy()
    label_col = df.columns[0]
    df = df.set_index(label_col)
    values = df.to_numpy(dtype=float)
    max_v = max(values.max(), 1)
    left, top = 250, 160
    cell_w, cell_h = 125, 48
    elements = []
    for c, col in enumerate(df.columns):
        elements.append(f'<text x="{left + c * cell_w + cell_w / 2}" y="{top - 18}" fill="{MUTED}" text-anchor="middle" font-family="Inter, Segoe UI, Arial" font-size="12">{escape(col[:16])}</text>')
    for r, idx in enumerate(df.index):
        y = top + r * cell_h
        elements.append(f'<text x="{left - 18}" y="{y + 30}" fill="{TEXT}" text-anchor="end" font-family="Inter, Segoe UI, Arial" font-size="13">{escape(str(idx)[:24])}</text>')
        for c, col in enumerate(df.columns):
            value = df.loc[idx, col]
            intensity = np.sqrt(value / max_v)
            red = int(20 + 50 * intensity)
            green = int(90 + 130 * intensity)
            blue = int(120 + 115 * intensity)
            color = f"rgb({red},{green},{blue})"
            x = left + c * cell_w
            elements.append(f'<rect x="{x}" y="{y}" width="{cell_w - 5}" height="{cell_h - 5}" rx="6" fill="{color}" opacity="0.90"/>')
            elements.append(f'<text x="{x + cell_w / 2 - 3}" y="{y + 28}" fill="{TEXT}" text-anchor="middle" font-family="Inter, Segoe UI, Arial" font-size="11">{fmt_num(value)}</text>')
    save(path, svg_shell(title, subtitle, "\n  ".join(elements)))


def histogram(data: pd.DataFrame, value_col: str, title: str, subtitle: str, path: Path) -> None:
    series = pd.to_numeric(data[value_col], errors="coerce").dropna()
    bins = pd.cut(series, bins=[0, 20, 40, 60, 70, 80, 90, 100], include_lowest=True)
    hist = bins.value_counts().sort_index()
    chart = pd.DataFrame({"bucket": [str(idx).replace("(", "").replace("]", "") for idx in hist.index], "count": hist.values})
    horizontal_bar_chart(chart, "bucket", "count", title, subtitle, path)


def correlation_heatmap(corr: pd.DataFrame, title: str, subtitle: str, path: Path) -> None:
    selected = [
        "streams",
        "views",
        "likes",
        "comments",
        "popularity_score",
        "viral_index",
        "danceability",
        "energy",
        "valence",
    ]
    corr = corr.loc[selected, selected]
    left, top = 260, 150
    cell = 64
    elements = []
    for c, col in enumerate(corr.columns):
        elements.append(f'<text x="{left + c * cell + cell / 2}" y="{top - 16}" fill="{MUTED}" text-anchor="middle" font-family="Inter, Segoe UI, Arial" font-size="10">{escape(col[:10])}</text>')
    for r, idx in enumerate(corr.index):
        y = top + r * cell
        elements.append(f'<text x="{left - 14}" y="{y + 38}" fill="{TEXT}" text-anchor="end" font-family="Inter, Segoe UI, Arial" font-size="12">{escape(idx[:18])}</text>')
        for c, col in enumerate(corr.columns):
            value = corr.loc[idx, col]
            if value >= 0:
                color = f"rgba(34,211,238,{0.22 + abs(value) * 0.78:.2f})"
            else:
                color = f"rgba(251,77,103,{0.22 + abs(value) * 0.78:.2f})"
            x = left + c * cell
            elements.append(f'<rect x="{x}" y="{y}" width="{cell - 4}" height="{cell - 4}" rx="6" fill="{color}"/>')
            elements.append(f'<text x="{x + cell / 2 - 2}" y="{y + 37}" fill="{TEXT}" text-anchor="middle" font-family="Inter, Segoe UI, Arial" font-size="11">{value:.2f}</text>')
    save(path, svg_shell(title, subtitle, "\n  ".join(elements), height=800))


def build_visualizations() -> None:
    ensure_dirs()
    df = pd.read_csv(PROCESSED_DIR / "spotify_streaming_master.csv", parse_dates=["simulated_month"])
    monthly = pd.read_csv(PROCESSED_DIR / "monthly_kpi_summary.csv", parse_dates=["month"])
    genre = pd.read_csv(PROCESSED_DIR / "genre_performance_summary.csv")
    artist = pd.read_csv(PROCESSED_DIR / "artist_performance_summary.csv")
    regional = pd.read_csv(PROCESSED_DIR / "regional_streaming_summary.csv")
    listener = pd.read_csv(PROCESSED_DIR / "listener_segment_summary.csv")
    genre_region = pd.read_csv(PROCESSED_DIR / "genre_region_matrix.csv")
    corr = pd.read_csv(PROCESSED_DIR / "audio_engagement_correlation_matrix.csv", index_col=0)

    line_chart(
        monthly,
        "month",
        "monthly_streams",
        "Streaming Trends Over Time",
        "Simulated monthly stream performance across the full processed catalog",
        CHART_DIR / "streaming_trends_over_time.svg",
    )
    horizontal_bar_chart(
        artist.head(12),
        "artist",
        "total_streams",
        "Top Artists by Streams",
        "Artist ranking view for partnership and catalog prioritization",
        CHART_DIR / "top_artists_by_streams.svg",
    )
    donut_chart(
        genre,
        "inferred_genre",
        "total_streams",
        "Genre Market Share",
        "Audio-derived genre segments ranked by stream share",
        CHART_DIR / "genre_market_share.svg",
    )
    horizontal_bar_chart(
        regional,
        "simulated_region",
        "total_streams",
        "Regional Streaming Behavior",
        "Deterministic regional proxy used for market preference analysis",
        CHART_DIR / "regional_streaming_behavior.svg",
    )
    histogram(
        df,
        "popularity_score",
        "Popularity Distribution",
        "Weighted popularity score distribution across processed tracks",
        CHART_DIR / "popularity_distribution.svg",
    )
    correlation_heatmap(
        corr,
        "Audio Feature Correlation Heatmap",
        "Relationship between audio attributes, reach, and engagement metrics",
        CHART_DIR / "audio_feature_correlation_heatmap.svg",
    )
    horizontal_bar_chart(
        listener,
        "listener_segment",
        "total_streams",
        "Listener Behavior Analysis",
        "Stream share by deterministic listener behavior segment",
        CHART_DIR / "listener_segment_analysis.svg",
    )
    viral = pd.read_csv(PROCESSED_DIR / "viral_tracks_watchlist.csv")
    viral["track_label"] = viral["artist"].astype(str).str.slice(0, 16) + " - " + viral["track"].astype(str).str.slice(0, 22)
    horizontal_bar_chart(
        viral.head(12),
        "track_label",
        "viral_index",
        "Viral Music Trend Detection",
        "Highest viral-index tracks for short-window promotion monitoring",
        CHART_DIR / "viral_music_trends.svg",
    )
    heatmap(
        genre_region,
        "Regional Genre Preference Heatmap",
        "Genre x region proxy stream matrix for localized recommendation strategy",
        CHART_DIR / "regional_genre_heatmap.svg",
    )
    period = (
        df.groupby("listening_period", as_index=False)["streams"].sum().sort_values("streams", ascending=False)
    )
    horizontal_bar_chart(
        period,
        "listening_period",
        "streams",
        "Peak Listening Periods",
        "Streaming distribution by simulated peak listening period",
        CHART_DIR / "listening_period_distribution.svg",
    )


def main() -> None:
    build_visualizations()
    print(f"Visualization assets created in {CHART_DIR}")


if __name__ == "__main__":
    main()