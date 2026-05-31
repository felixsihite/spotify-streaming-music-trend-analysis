"""Artist and track intelligence analysis for executive streaming decisions."""

from __future__ import annotations

from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
INSIGHTS_DIR = PROJECT_ROOT / "outputs" / "insights"


def run_artist_analysis() -> dict[str, Path]:
    INSIGHTS_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(PROCESSED_DIR / "spotify_streaming_master.csv", parse_dates=["simulated_month"])
    monthly_fact = pd.read_csv(PROCESSED_DIR / "monthly_track_streaming_fact.csv", parse_dates=["month"])

    artist_primary_genre = (
        df.groupby(["artist", "inferred_genre"], as_index=False)
        .agg(genre_streams=("streams", "sum"))
        .sort_values(["artist", "genre_streams"], ascending=[True, False])
        .drop_duplicates("artist")
        .loc[:, ["artist", "inferred_genre"]]
        .rename(columns={"inferred_genre": "primary_genre"})
    )

    artist_summary = (
        df.groupby("artist", as_index=False)
        .agg(
            total_streams=("streams", "sum"),
            total_views=("views", "sum"),
            total_likes=("likes", "sum"),
            total_comments=("comments", "sum"),
            track_count=("track_id", "nunique"),
            genre_count=("inferred_genre", "nunique"),
            avg_popularity=("popularity_score", "mean"),
            avg_viral_index=("viral_index", "mean"),
            avg_engagement_rate=("engagement_rate", "mean"),
            catalog_hits=("is_catalog_hit", "sum"),
            emerging_opportunities=("is_emerging_opportunity", "sum"),
        )
        .merge(artist_primary_genre, on="artist", how="left")
        .sort_values("total_streams", ascending=False)
    )
    ordered_artist_columns = [
        "artist",
        "total_streams",
        "total_views",
        "total_likes",
        "total_comments",
        "track_count",
        "genre_count",
        "primary_genre",
        "avg_popularity",
        "avg_viral_index",
        "avg_engagement_rate",
        "catalog_hits",
        "emerging_opportunities",
    ]
    artist_summary = artist_summary[ordered_artist_columns]
    artist_summary["stream_share_pct"] = (
        artist_summary["total_streams"] / artist_summary["total_streams"].sum() * 100
    ).round(3)
    artist_summary["artist_rank"] = range(1, len(artist_summary) + 1)
    artist_summary["primary_genre"] = artist_summary["primary_genre"].fillna("Unknown Genre")
    numeric_rounding = {
        "total_streams": 0,
        "total_views": 0,
        "total_likes": 0,
        "total_comments": 0,
        "avg_popularity": 2,
        "avg_viral_index": 2,
        "avg_engagement_rate": 4,
        "stream_share_pct": 3,
    }
    for column, decimals in numeric_rounding.items():
        artist_summary[column] = pd.to_numeric(artist_summary[column], errors="coerce").fillna(0).round(decimals)
    integer_columns = [
        "track_count",
        "genre_count",
        "catalog_hits",
        "emerging_opportunities",
        "artist_rank",
    ]
    for column in integer_columns:
        artist_summary[column] = pd.to_numeric(artist_summary[column], errors="coerce").fillna(0).astype(int)
    artist_summary_path = PROCESSED_DIR / "artist_performance_summary.csv"
    artist_summary.to_csv(artist_summary_path, index=False)

    top_tracks = (
        df.sort_values(["streams", "popularity_score"], ascending=False)
        .loc[
            :,
            [
                "stream_rank",
                "artist",
                "track",
                "album",
                "inferred_genre",
                "simulated_region",
                "streams",
                "views",
                "popularity_score",
                "viral_index",
                "listener_segment",
                "dominant_platform",
            ],
        ]
        .head(250)
    )
    for column in ["streams", "views"]:
        top_tracks[column] = pd.to_numeric(top_tracks[column], errors="coerce").fillna(0).round(0)
    for column in ["popularity_score", "viral_index"]:
        top_tracks[column] = pd.to_numeric(top_tracks[column], errors="coerce").fillna(0).round(2)
    top_tracks_path = PROCESSED_DIR / "top_tracks_by_popularity.csv"
    top_tracks.to_csv(top_tracks_path, index=False)

    artist_monthly = (
        monthly_fact.groupby(["month", "artist"], as_index=False)
        .agg(
            monthly_streams=("monthly_streams", "sum"),
            monthly_views=("monthly_views", "sum"),
            active_tracks=("track_id", "nunique"),
            avg_popularity=("popularity_score", "mean"),
            avg_viral_index=("viral_index", "mean"),
        )
        .sort_values(["artist", "month"])
    )
    artist_monthly["artist_stream_growth_pct"] = (
        artist_monthly.groupby("artist")["monthly_streams"].pct_change().fillna(0) * 100
    ).round(2)
    top_artists = set(artist_summary.head(120)["artist"])
    artist_monthly = artist_monthly[artist_monthly["artist"].isin(top_artists)]
    for column in ["monthly_streams", "monthly_views", "avg_popularity", "avg_viral_index", "artist_stream_growth_pct"]:
        artist_monthly[column] = pd.to_numeric(artist_monthly[column], errors="coerce").fillna(0).round(2)
    artist_monthly["active_tracks"] = pd.to_numeric(artist_monthly["active_tracks"], errors="coerce").fillna(0).astype(int)
    artist_monthly_path = PROCESSED_DIR / "artist_monthly_performance.csv"
    artist_monthly.to_csv(artist_monthly_path, index=False)

    artist_genre = (
        df.groupby(["artist", "inferred_genre"], as_index=False)
        .agg(streams=("streams", "sum"), tracks=("track_id", "nunique"), avg_popularity=("popularity_score", "mean"))
        .sort_values(["artist", "streams"], ascending=[True, False])
    )
    artist_genre["inferred_genre"] = artist_genre["inferred_genre"].fillna("Unknown Genre")
    artist_genre["streams"] = pd.to_numeric(artist_genre["streams"], errors="coerce").fillna(0).round(0)
    artist_genre["tracks"] = pd.to_numeric(artist_genre["tracks"], errors="coerce").fillna(0).astype(int)
    artist_genre["avg_popularity"] = (
        pd.to_numeric(artist_genre["avg_popularity"], errors="coerce").fillna(0).round(2)
    )
    artist_genre_path = PROCESSED_DIR / "artist_genre_portfolio.csv"
    artist_genre.to_csv(artist_genre_path, index=False)

    insight_text = f"""# Artist Intelligence Insights

## Executive Signals
- Leading artist by streams: {artist_summary.iloc[0]['artist']} with {artist_summary.iloc[0]['total_streams']:,.0f} streams.
- Highest average viral artist among top 50: {artist_summary.head(50).sort_values('avg_viral_index', ascending=False).iloc[0]['artist']}.
- Most common top-artist genre: {artist_summary.head(50)['primary_genre'].mode().iat[0]}.

## Business Interpretation
Artist concentration is a strategic lever for playlist placement, partnership
selection, and recommendation tuning. High-stream artists drive platform traffic,
while high-viral-index artists deserve campaign testing and short-window
promotion experiments.
"""
    insight_path = INSIGHTS_DIR / "artist_intelligence_insights.md"
    insight_path.write_text(insight_text, encoding="utf-8")

    return {
        "artist_summary": artist_summary_path,
        "top_tracks": top_tracks_path,
        "artist_monthly": artist_monthly_path,
        "artist_genre": artist_genre_path,
        "insight": insight_path,
    }


def main() -> None:
    outputs = run_artist_analysis()
    for name, path in outputs.items():
        print(f"{name}: {path}")


if __name__ == "__main__":
    main()