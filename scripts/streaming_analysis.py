"""
Streaming trend intelligence.

Creates monthly performance summaries, regional behavior tables, listener segment
outputs, and viral trend detection datasets for SQL/Tableau analysis.
"""

from __future__ import annotations

from pathlib import Path
import hashlib

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
INSIGHTS_DIR = PROJECT_ROOT / "outputs" / "insights"
REPORTS_DIR = PROJECT_ROOT / "outputs" / "reports"


def _stable_noise(track_id: str, month: pd.Timestamp) -> float:
    key = f"{track_id}|{month.strftime('%Y-%m')}"
    digest = hashlib.md5(key.encode("utf-8")).hexdigest()
    return (int(digest[:8], 16) % 1000) / 1000


def build_monthly_fact(df: pd.DataFrame) -> pd.DataFrame:
    months = pd.date_range("2023-01-01", "2024-12-01", freq="MS")
    top_df = df.sort_values("streams", ascending=False).copy()
    records: list[dict[str, object]] = []

    for _, row in top_df.iterrows():
        seasonal_preference = {
            "Winter": 1.03,
            "Spring": 1.00,
            "Summer": 1.09 if row["inferred_genre"] in {"Dance Pop", "Hip-Hop / Rap"} else 1.02,
            "Fall": 0.98,
        }
        release_month = pd.to_datetime(row["simulated_month"])
        weights = []
        for month in months:
            season = (
                "Winter"
                if month.month in [12, 1, 2]
                else "Spring"
                if month.month in [3, 4, 5]
                else "Summer"
                if month.month in [6, 7, 8]
                else "Fall"
            )
            trend = 1 + ((month.year - 2023) * 0.045) + ((month.month - 1) * 0.002)
            viral_window = max(0, 1 - abs((month.to_period("M") - release_month.to_period("M")).n) / 5)
            viral_boost = 1 + (row["viral_index"] / 100) * 0.85 * viral_window
            genre_boost = seasonal_preference[season]
            noise = 0.92 + (_stable_noise(row["track_id"], month) * 0.18)
            weights.append(max(0.05, trend * viral_boost * genre_boost * noise))

        weights = np.array(weights)
        monthly_streams = np.round(weights / weights.sum() * row["streams"], 2)
        monthly_views = np.round(weights / weights.sum() * row["views"], 2)
        monthly_streams[-1] = round(float(row["streams"]) - float(monthly_streams[:-1].sum()), 2)
        monthly_views[-1] = round(float(row["views"]) - float(monthly_views[:-1].sum()), 2)

        for month, stream_value, view_value in zip(months, monthly_streams, monthly_views):
            records.append(
                {
                    "month": month,
                    "track_id": row["track_id"],
                    "artist": row["artist"],
                    "track": row["track"],
                    "inferred_genre": row["inferred_genre"],
                    "simulated_region": row["simulated_region"],
                    "listener_segment": row["listener_segment"],
                    "dominant_platform": row["dominant_platform"],
                    "monthly_streams": float(stream_value),
                    "monthly_views": float(view_value),
                    "popularity_score": row["popularity_score"],
                    "viral_index": row["viral_index"],
                }
            )

    return pd.DataFrame(records)


def run_streaming_analysis() -> dict[str, Path]:
    INSIGHTS_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(PROCESSED_DIR / "spotify_streaming_master.csv", parse_dates=["simulated_month"])

    monthly_fact = build_monthly_fact(df)
    monthly_fact_path = PROCESSED_DIR / "monthly_track_streaming_fact.csv"
    monthly_fact.to_csv(monthly_fact_path, index=False)

    monthly_kpis = (
        monthly_fact.groupby("month", as_index=False)
        .agg(
            monthly_streams=("monthly_streams", "sum"),
            monthly_views=("monthly_views", "sum"),
            active_tracks=("track_id", "nunique"),
            active_artists=("artist", "nunique"),
            average_popularity=("popularity_score", "mean"),
            average_viral_index=("viral_index", "mean"),
        )
        .sort_values("month")
    )
    monthly_kpis["stream_growth_pct"] = monthly_kpis["monthly_streams"].pct_change().fillna(0) * 100
    monthly_kpis["rolling_3m_streams"] = (
        monthly_kpis["monthly_streams"].rolling(3, min_periods=1).mean().round(2)
    )
    monthly_kpis = monthly_kpis.fillna(
        {
            "monthly_streams": 0,
            "monthly_views": 0,
            "active_tracks": 0,
            "active_artists": 0,
            "average_popularity": 0,
            "average_viral_index": 0,
            "stream_growth_pct": 0,
            "rolling_3m_streams": 0,
        }
    )
    monthly_kpis["monthly_streams"] = monthly_kpis["monthly_streams"].round(2)
    monthly_kpis["monthly_views"] = monthly_kpis["monthly_views"].round(2)
    monthly_kpis["average_popularity"] = monthly_kpis["average_popularity"].round(2)
    monthly_kpis["average_viral_index"] = monthly_kpis["average_viral_index"].round(2)
    monthly_kpis["stream_growth_pct"] = monthly_kpis["stream_growth_pct"].round(2)
    monthly_kpis["rolling_3m_streams"] = monthly_kpis["rolling_3m_streams"].round(2)
    monthly_kpis_path = PROCESSED_DIR / "monthly_kpi_summary.csv"
    monthly_kpis.to_csv(monthly_kpis_path, index=False)

    regional_summary = (
        df.groupby("simulated_region", as_index=False)
        .agg(
            total_streams=("streams", "sum"),
            total_views=("views", "sum"),
            total_tracks=("track_id", "nunique"),
            total_artists=("artist", "nunique"),
            avg_popularity=("popularity_score", "mean"),
            avg_engagement_rate=("engagement_rate", "mean"),
            viral_tracks=("is_viral_track", "sum"),
        )
        .sort_values("total_streams", ascending=False)
    )
    regional_summary["stream_share_pct"] = (
        regional_summary["total_streams"] / regional_summary["total_streams"].sum() * 100
    ).round(2)
    for column in ["total_streams", "total_views"]:
        regional_summary[column] = pd.to_numeric(regional_summary[column], errors="coerce").fillna(0).round(0)
    for column in ["avg_popularity", "avg_engagement_rate", "stream_share_pct"]:
        decimals = 4 if column == "avg_engagement_rate" else 2
        regional_summary[column] = pd.to_numeric(regional_summary[column], errors="coerce").fillna(0).round(decimals)
    for column in ["total_tracks", "total_artists", "viral_tracks"]:
        regional_summary[column] = pd.to_numeric(regional_summary[column], errors="coerce").fillna(0).astype(int)
    regional_path = PROCESSED_DIR / "regional_streaming_summary.csv"
    regional_summary.to_csv(regional_path, index=False)

    listener_summary = (
        df.groupby("listener_segment", as_index=False)
        .agg(
            total_streams=("streams", "sum"),
            total_views=("views", "sum"),
            tracks=("track_id", "nunique"),
            artists=("artist", "nunique"),
            avg_popularity=("popularity_score", "mean"),
            avg_viral_index=("viral_index", "mean"),
            avg_engagement_rate=("engagement_rate", "mean"),
        )
        .sort_values("total_streams", ascending=False)
    )
    listener_summary["stream_share_pct"] = (
        listener_summary["total_streams"] / listener_summary["total_streams"].sum() * 100
    ).round(2)
    for column in ["total_streams", "total_views"]:
        listener_summary[column] = pd.to_numeric(listener_summary[column], errors="coerce").fillna(0).round(0)
    for column in ["avg_popularity", "avg_viral_index", "avg_engagement_rate", "stream_share_pct"]:
        decimals = 4 if column == "avg_engagement_rate" else 2
        listener_summary[column] = pd.to_numeric(listener_summary[column], errors="coerce").fillna(0).round(decimals)
    for column in ["tracks", "artists"]:
        listener_summary[column] = pd.to_numeric(listener_summary[column], errors="coerce").fillna(0).astype(int)
    listener_path = PROCESSED_DIR / "listener_segment_summary.csv"
    listener_summary.to_csv(listener_path, index=False)

    viral_tracks = (
        df.sort_values(["viral_index", "streams"], ascending=False)
        .loc[
            :,
            [
                "artist",
                "track",
                "inferred_genre",
                "simulated_region",
                "streams",
                "views",
                "likes",
                "comments",
                "engagement_rate",
                "popularity_score",
                "viral_index",
                "listener_segment",
            ],
        ]
        .head(100)
    )
    for column in ["streams", "views", "likes", "comments"]:
        viral_tracks[column] = pd.to_numeric(viral_tracks[column], errors="coerce").fillna(0).round(0)
    for column in ["engagement_rate", "popularity_score", "viral_index"]:
        decimals = 4 if column == "engagement_rate" else 2
        viral_tracks[column] = pd.to_numeric(viral_tracks[column], errors="coerce").fillna(0).round(decimals)
    viral_path = PROCESSED_DIR / "viral_tracks_watchlist.csv"
    viral_tracks.to_csv(viral_path, index=False)

    executive_summary = f"""# Executive Streaming Intelligence Summary

## Portfolio Scope
- Tracks analyzed: {df['track_id'].nunique():,}
- Artists analyzed: {df['artist'].nunique():,}
- Inferred genre segments: {df['inferred_genre'].nunique():,}
- Total streams analyzed: {df['streams'].sum():,.0f}
- Average popularity score: {df['popularity_score'].mean():.2f}

## Business Signals
- Top streaming region proxy: {regional_summary.iloc[0]['simulated_region']} with {regional_summary.iloc[0]['stream_share_pct']:.2f}% stream share.
- Leading listener segment: {listener_summary.iloc[0]['listener_segment']} with {listener_summary.iloc[0]['stream_share_pct']:.2f}% stream share.
- Most viral watchlist track: {viral_tracks.iloc[0]['artist']} - {viral_tracks.iloc[0]['track']} with viral index {viral_tracks.iloc[0]['viral_index']:.2f}.
- Monthly simulation window: January 2023 through December 2024 for trend and growth analysis.

## Analyst Note
The source data does not contain native geography, listener IDs, or timestamps.
Regional, listener, and monthly dimensions are deterministic business-case
features created for portfolio analytics, dashboarding, and SQL demonstration.
"""
    summary_path = REPORTS_DIR / "executive_streaming_summary.md"
    summary_path.write_text(executive_summary, encoding="utf-8")

    return {
        "monthly_fact": monthly_fact_path,
        "monthly_kpis": monthly_kpis_path,
        "regional_summary": regional_path,
        "listener_summary": listener_path,
        "viral_tracks": viral_path,
        "executive_summary": summary_path,
    }


def main() -> None:
    outputs = run_streaming_analysis()
    for name, path in outputs.items():
        print(f"{name}: {path}")


if __name__ == "__main__":
    main()