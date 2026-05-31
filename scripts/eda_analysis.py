"""Exploratory data analysis and executive insight generation."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
REPORTS_DIR = PROJECT_ROOT / "outputs" / "reports"
INSIGHTS_DIR = PROJECT_ROOT / "outputs" / "insights"


def currencyless_number(value: float) -> str:
    if value >= 1_000_000_000:
        return f"{value / 1_000_000_000:.2f}B"
    if value >= 1_000_000:
        return f"{value / 1_000_000:.2f}M"
    if value >= 1_000:
        return f"{value / 1_000:.2f}K"
    return f"{value:.0f}"


def run_eda() -> dict[str, Path]:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    INSIGHTS_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(PROCESSED_DIR / "spotify_streaming_master.csv", parse_dates=["simulated_month"])

    kpis = {
        "total_streams": float(df["streams"].sum()),
        "total_views": float(df["views"].sum()),
        "total_artists": int(df["artist"].nunique()),
        "total_tracks": int(df["track_id"].nunique()),
        "total_genres": int(df["inferred_genre"].nunique()),
        "total_regions": int(df["simulated_region"].nunique()),
        "average_popularity_score": round(float(df["popularity_score"].mean()), 2),
        "average_engagement_rate": round(float(df["engagement_rate"].mean()), 4),
        "viral_track_count": int(df["is_viral_track"].sum()),
        "catalog_hit_count": int(df["is_catalog_hit"].sum()),
    }
    kpi_path = PROCESSED_DIR / "executive_kpis.csv"
    pd.DataFrame([kpis]).to_csv(kpi_path, index=False)

    distribution = (
        df[
            [
                "streams",
                "views",
                "likes",
                "comments",
                "popularity_score",
                "viral_index",
                "danceability",
                "energy",
                "valence",
                "tempo",
                "duration_min",
            ]
        ]
        .describe(percentiles=[0.10, 0.25, 0.50, 0.75, 0.90, 0.95])
        .T.reset_index()
        .rename(columns={"index": "metric"})
    )
    distribution_path = PROCESSED_DIR / "metric_distribution_summary.csv"
    distribution.to_csv(distribution_path, index=False)

    corr = df[
        [
            "streams",
            "views",
            "likes",
            "comments",
            "popularity_score",
            "viral_index",
            "danceability",
            "energy",
            "speechiness",
            "acousticness",
            "instrumentalness",
            "liveness",
            "valence",
            "tempo",
            "duration_min",
        ]
    ].corr(numeric_only=True)
    corr = corr.replace([np.inf, -np.inf], np.nan).fillna(0)
    for metric in corr.index:
        corr.loc[metric, metric] = 1.0
    corr_path = PROCESSED_DIR / "audio_engagement_correlation_matrix.csv"
    corr.to_csv(corr_path, index_label="metric")

    top_genre = (
        df.groupby("inferred_genre")["streams"].sum().sort_values(ascending=False).index[0]
    )
    top_artist = df.groupby("artist")["streams"].sum().sort_values(ascending=False).index[0]
    top_region = (
        df.groupby("simulated_region")["streams"].sum().sort_values(ascending=False).index[0]
    )
    top_segment = (
        df.groupby("listener_segment")["streams"].sum().sort_values(ascending=False).index[0]
    )

    insight_payload = {
        "headline": "Spotify streaming engagement is concentrated around a small set of high-scale artists, viral tracks, and genre-led listening patterns.",
        "top_artist_by_streams": top_artist,
        "top_genre_by_streams": top_genre,
        "top_region_proxy": top_region,
        "top_listener_segment": top_segment,
        "total_streams_readable": currencyless_number(kpis["total_streams"]),
        "average_popularity_score": kpis["average_popularity_score"],
        "recommendations": [
            "Use genre-level stream share to prioritize playlist surfaces and campaign inventory.",
            "Use artist concentration analysis to identify partnership candidates and catalog anchors.",
            "Use regional preference proxies to localize recommendation modules and promotion calendars.",
            "Use viral index monitoring to detect tracks that deserve short-cycle editorial boosts.",
            "Segment catalog hits separately from emerging opportunities to balance durable retention and discovery.",
        ],
    }
    insight_json_path = INSIGHTS_DIR / "executive_insights.json"
    insight_json_path.write_text(json.dumps(insight_payload, indent=2), encoding="utf-8")

    narrative = f"""# Executive EDA Findings

## Core Performance
- Total streams analyzed: {currencyless_number(kpis['total_streams'])}
- Total tracks: {kpis['total_tracks']:,}
- Total artists: {kpis['total_artists']:,}
- Average popularity score: {kpis['average_popularity_score']:.2f}

## Strategic Findings
1. {top_artist} leads artist-level stream concentration and should be treated as a catalog traffic anchor.
2. {top_genre} is the strongest inferred genre segment by total streams.
3. {top_region} is the strongest simulated regional market, useful for localized campaign planning.
4. {top_segment} is the largest listener behavior segment by stream volume.
5. Viral tracks create short-window engagement spikes and should be reviewed separately from stable catalog hits.

## Portfolio Transparency
The raw Kaggle extract provides audio and engagement variables but does not include
native geography, listener IDs, timestamps, or official genre labels. This project
creates deterministic analytical proxies for those dimensions to simulate a
real-world streaming intelligence workflow.
"""
    narrative_path = REPORTS_DIR / "eda_findings.md"
    narrative_path.write_text(narrative, encoding="utf-8")

    return {
        "kpis": kpi_path,
        "distribution": distribution_path,
        "correlation": corr_path,
        "insights_json": insight_json_path,
        "eda_report": narrative_path,
    }


def main() -> None:
    outputs = run_eda()
    for name, path in outputs.items():
        print(f"{name}: {path}")


if __name__ == "__main__":
    main()