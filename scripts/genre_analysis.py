"""Genre intelligence analysis for the Spotify streaming portfolio project."""

from __future__ import annotations

from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
INSIGHTS_DIR = PROJECT_ROOT / "outputs" / "insights"


def run_genre_analysis() -> dict[str, Path]:
    INSIGHTS_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(PROCESSED_DIR / "spotify_streaming_master.csv", parse_dates=["simulated_month"])
    monthly_fact = pd.read_csv(PROCESSED_DIR / "monthly_track_streaming_fact.csv", parse_dates=["month"])

    genre_summary = (
        df.groupby("inferred_genre", as_index=False)
        .agg(
            total_streams=("streams", "sum"),
            total_views=("views", "sum"),
            total_likes=("likes", "sum"),
            total_comments=("comments", "sum"),
            total_tracks=("track_id", "nunique"),
            total_artists=("artist", "nunique"),
            avg_popularity=("popularity_score", "mean"),
            avg_viral_index=("viral_index", "mean"),
            avg_engagement_rate=("engagement_rate", "mean"),
            avg_danceability=("danceability", "mean"),
            avg_energy=("energy", "mean"),
            avg_valence=("valence", "mean"),
        )
        .sort_values("total_streams", ascending=False)
    )
    genre_summary["stream_share_pct"] = (
        genre_summary["total_streams"] / genre_summary["total_streams"].sum() * 100
    ).round(2)
    genre_summary["genre_rank"] = range(1, len(genre_summary) + 1)
    genre_summary["inferred_genre"] = genre_summary["inferred_genre"].fillna("Unknown Genre")
    for column in [
        "total_streams",
        "total_views",
        "total_likes",
        "total_comments",
        "avg_popularity",
        "avg_viral_index",
        "avg_engagement_rate",
        "avg_danceability",
        "avg_energy",
        "avg_valence",
        "stream_share_pct",
    ]:
        genre_summary[column] = pd.to_numeric(genre_summary[column], errors="coerce").fillna(0).round(2)
    for column in ["total_tracks", "total_artists", "genre_rank"]:
        genre_summary[column] = pd.to_numeric(genre_summary[column], errors="coerce").fillna(0).astype(int)
    genre_summary_path = PROCESSED_DIR / "genre_performance_summary.csv"
    genre_summary.to_csv(genre_summary_path, index=False)

    genre_region_matrix = (
        df.pivot_table(
            index="inferred_genre",
            columns="simulated_region",
            values="streams",
            aggfunc="sum",
            fill_value=0,
        )
        .reset_index()
        .sort_values("inferred_genre")
    )
    matrix_path = PROCESSED_DIR / "genre_region_matrix.csv"
    genre_region_matrix.to_csv(matrix_path, index=False)

    genre_monthly = (
        monthly_fact.groupby(["month", "inferred_genre"], as_index=False)
        .agg(
            monthly_streams=("monthly_streams", "sum"),
            monthly_views=("monthly_views", "sum"),
            active_tracks=("track_id", "nunique"),
            avg_popularity=("popularity_score", "mean"),
            avg_viral_index=("viral_index", "mean"),
        )
        .sort_values(["inferred_genre", "month"])
    )
    genre_monthly["genre_stream_growth_pct"] = (
        genre_monthly.groupby("inferred_genre")["monthly_streams"].pct_change().fillna(0) * 100
    ).round(2)
    for column in ["monthly_streams", "monthly_views", "avg_popularity", "avg_viral_index", "genre_stream_growth_pct"]:
        genre_monthly[column] = pd.to_numeric(genre_monthly[column], errors="coerce").fillna(0).round(2)
    genre_monthly["active_tracks"] = pd.to_numeric(genre_monthly["active_tracks"], errors="coerce").fillna(0).astype(int)
    genre_monthly["inferred_genre"] = genre_monthly["inferred_genre"].fillna("Unknown Genre")
    genre_monthly_path = PROCESSED_DIR / "genre_monthly_trends.csv"
    genre_monthly.to_csv(genre_monthly_path, index=False)

    recommendations = [
        "# Genre Intelligence Recommendations",
        "",
        f"1. Prioritize playlist placement for {genre_summary.iloc[0]['inferred_genre']}, the leading stream-share segment.",
        f"2. Use {genre_summary.sort_values('avg_viral_index', ascending=False).iloc[0]['inferred_genre']} for short-window campaign testing because it has the strongest viral index.",
        f"3. Regionalize recommendations around {genre_summary.iloc[0]['inferred_genre']} and validate against the genre-region matrix before campaign launch.",
        "4. Separate catalog-heavy genres from viral genres in dashboard filters so executives can distinguish durable engagement from short-term spikes.",
    ]
    rec_path = INSIGHTS_DIR / "genre_intelligence_recommendations.md"
    rec_path.write_text("\n".join(recommendations), encoding="utf-8")

    return {
        "genre_summary": genre_summary_path,
        "genre_region_matrix": matrix_path,
        "genre_monthly": genre_monthly_path,
        "recommendations": rec_path,
    }


def main() -> None:
    outputs = run_genre_analysis()
    for name, path in outputs.items():
        print(f"{name}: {path}")


if __name__ == "__main__":
    main()