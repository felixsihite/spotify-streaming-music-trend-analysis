"""
Spotify Streaming & Music Trend Analysis
Data cleaning, feature engineering, and Tableau-ready analytical dataset build.

The Kaggle source contains track, artist, audio, video, and platform engagement
metrics. It does not include native genre, region, listener ID, or timestamp
fields, so this script creates deterministic analytical proxy fields for an
executive portfolio scenario.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = PROJECT_ROOT / "data" / "raw" / "cleaned_dataset.csv"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
REPORTS_DIR = PROJECT_ROOT / "outputs" / "reports"
INSIGHTS_DIR = PROJECT_ROOT / "outputs" / "insights"


def _slug_columns(columns: list[str]) -> list[str]:
    return (
        pd.Series(columns)
        .str.strip()
        .str.replace(r"[^0-9a-zA-Z]+", "_", regex=True)
        .str.strip("_")
        .str.lower()
        .tolist()
    )


def _clean_text(value: object) -> str:
    if pd.isna(value):
        return "Unknown"
    text = str(value).strip()
    text = " ".join(text.split())
    return text if text else "Unknown"


def _to_bool(value: object) -> bool:
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in {"true", "1", "yes", "y"}


def _stable_hash(text: str, modulo: int = 10_000) -> int:
    digest = hashlib.md5(text.encode("utf-8")).hexdigest()
    return int(digest[:12], 16) % modulo


def _stable_score(text: str) -> float:
    return _stable_hash(text, 1_000_000) / 999_999


def _minmax(series: pd.Series) -> pd.Series:
    numeric = pd.to_numeric(series, errors="coerce").fillna(0)
    span = numeric.max() - numeric.min()
    if span == 0:
        return pd.Series(np.zeros(len(numeric)), index=numeric.index)
    return (numeric - numeric.min()) / span


def infer_genre(row: pd.Series) -> str:
    """Create a business-friendly genre proxy from audio feature patterns."""
    dance = row["danceability"]
    energy = row["energy"]
    speech = row["speechiness"]
    acoustic = row["acousticness"]
    instrumental = row["instrumentalness"]
    liveness = row["liveness"]
    valence = row["valence"]
    loudness = row["loudness"]

    if speech >= 0.16 and dance >= 0.55:
        return "Hip-Hop / Rap"
    if instrumental >= 0.35:
        return "Electronic / Instrumental"
    if acoustic >= 0.55 and energy < 0.58:
        return "Acoustic / Folk"
    if dance >= 0.72 and valence >= 0.50:
        return "Dance Pop"
    if energy >= 0.76 and loudness >= -7.5:
        return "Rock / Alt Energy"
    if liveness >= 0.34:
        return "Live / Performance"
    if valence < 0.36 and energy < 0.60:
        return "Indie / Mood"
    return "Pop / Contemporary"


def assign_region(row: pd.Series) -> str:
    """Deterministic simulated region for portfolio-level behavior analysis."""
    key = f"{row['artist']}|{row['track']}|{row['inferred_genre']}"
    score = _stable_score(key)

    if row["inferred_genre"] in {"Dance Pop", "Hip-Hop / Rap"}:
        weights = [
            ("North America", 0.26),
            ("Latin America", 0.22),
            ("Europe", 0.20),
            ("Asia Pacific", 0.20),
            ("Middle East & Africa", 0.07),
            ("Oceania", 0.05),
        ]
    elif row["inferred_genre"] in {"Electronic / Instrumental", "Rock / Alt Energy"}:
        weights = [
            ("Europe", 0.28),
            ("North America", 0.23),
            ("Asia Pacific", 0.20),
            ("Latin America", 0.15),
            ("Oceania", 0.08),
            ("Middle East & Africa", 0.06),
        ]
    else:
        weights = [
            ("North America", 0.24),
            ("Europe", 0.24),
            ("Asia Pacific", 0.22),
            ("Latin America", 0.17),
            ("Middle East & Africa", 0.08),
            ("Oceania", 0.05),
        ]

    running = 0.0
    for region, weight in weights:
        running += weight
        if score <= running:
            return region
    return weights[-1][0]


def assign_listener_segment(row: pd.Series) -> str:
    if row["popularity_score"] >= 82 and row["stream_rank_pct"] <= 0.15:
        return "Mainstream Power Listeners"
    if row["engagement_rate"] >= 0.035 and row["youtube_engagement_score"] >= 65:
        return "Video Engagers"
    if row["inferred_genre"] in {"Indie / Mood", "Acoustic / Folk"}:
        return "Mood Streamers"
    if row["viral_index"] >= 75:
        return "Trend Chasers"
    if row["album_type"] == "album":
        return "Catalog Loyalists"
    return "Discovery Seekers"


def create_time_features(df: pd.DataFrame) -> pd.DataFrame:
    base_months = pd.period_range("2022-01", "2024-12", freq="M").astype(str)
    month_keys = (df["artist"] + "|" + df["track"] + "|" + df["album"]).map(
        lambda x: _stable_hash(x, len(base_months))
    )
    df["simulated_month"] = pd.to_datetime([base_months[i] + "-01" for i in month_keys])
    df["month_name"] = df["simulated_month"].dt.month_name()
    df["quarter"] = "Q" + df["simulated_month"].dt.quarter.astype(str)
    df["year"] = df["simulated_month"].dt.year

    release_year_seed = (df["artist"] + df["album"]).map(lambda x: _stable_hash(x, 27))
    df["inferred_release_year"] = 1998 + release_year_seed
    df["inferred_release_year"] = np.where(
        df["popularity_score"] >= 88,
        np.maximum(df["inferred_release_year"], 2014),
        df["inferred_release_year"],
    )
    df["catalog_age_years"] = 2025 - df["inferred_release_year"]

    df["season"] = np.select(
        [
            df["simulated_month"].dt.month.isin([12, 1, 2]),
            df["simulated_month"].dt.month.isin([3, 4, 5]),
            df["simulated_month"].dt.month.isin([6, 7, 8]),
            df["simulated_month"].dt.month.isin([9, 10, 11]),
        ],
        ["Winter", "Spring", "Summer", "Fall"],
        default="Unknown",
    )

    hour_seed = (df["artist"] + df["track"] + df["inferred_genre"]).map(
        lambda x: _stable_hash(x, 24)
    )
    df["simulated_peak_hour"] = hour_seed
    df["listening_period"] = np.select(
        [
            df["simulated_peak_hour"].between(5, 10),
            df["simulated_peak_hour"].between(11, 16),
            df["simulated_peak_hour"].between(17, 21),
        ],
        ["Morning", "Afternoon", "Evening"],
        default="Late Night",
    )
    return df


def build_master_dataset() -> pd.DataFrame:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    INSIGHTS_DIR.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(RAW_PATH)
    original_shape = df.shape
    df.columns = _slug_columns(df.columns)

    text_columns = [
        "artist",
        "track",
        "album",
        "album_type",
        "title",
        "channel",
        "most_playedon",
    ]
    for column in text_columns:
        df[column] = df[column].map(_clean_text)

    bool_columns = ["licensed", "official_video"]
    for column in bool_columns:
        df[column] = df[column].map(_to_bool)

    numeric_columns = [
        "danceability",
        "energy",
        "loudness",
        "speechiness",
        "acousticness",
        "instrumentalness",
        "liveness",
        "valence",
        "tempo",
        "duration_min",
        "views",
        "likes",
        "comments",
        "stream",
        "energyliveness",
    ]
    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    engagement_fill_zero = ["views", "likes", "comments", "stream"]
    df[engagement_fill_zero] = df[engagement_fill_zero].fillna(0).clip(lower=0)

    for column in set(numeric_columns) - set(engagement_fill_zero):
        df[column] = df[column].fillna(df[column].median())

    df["energyliveness"] = np.where(
        df["energyliveness"].isna() | np.isinf(df["energyliveness"]),
        df["energy"] / df["liveness"].replace(0, np.nan),
        df["energyliveness"],
    )
    df["energyliveness"] = df["energyliveness"].replace([np.inf, -np.inf], np.nan)
    df["energyliveness"] = df["energyliveness"].fillna(df["energyliveness"].median())

    dedupe_key = (
        df["artist"].str.lower()
        + "|"
        + df["track"].str.lower()
        + "|"
        + df["album"].str.lower()
        + "|"
        + df["title"].str.lower()
        + "|"
        + df["channel"].str.lower()
    )
    df = (
        df.assign(_dedupe_key=dedupe_key)
        .sort_values("stream", ascending=False)
        .drop_duplicates(subset=["_dedupe_key"], keep="first")
        .drop(columns=["_dedupe_key"])
        .reset_index(drop=True)
    )
    df["track_id"] = (
        df["artist"].str.lower()
        + "|"
        + df["track"].str.lower()
        + "|"
        + df["album"].str.lower()
        + "|"
        + df["title"].str.lower()
        + "|"
        + df["channel"].str.lower()
    ).map(lambda x: hashlib.md5(x.encode("utf-8")).hexdigest()[:16])

    df = df.rename(
        columns={
            "stream": "streams",
            "energyliveness": "energy_liveness_ratio",
            "most_playedon": "dominant_platform",
        }
    )

    df["log_streams"] = np.log1p(df["streams"])
    df["log_views"] = np.log1p(df["views"])
    df["log_likes"] = np.log1p(df["likes"])
    df["log_comments"] = np.log1p(df["comments"])
    df["engagement_rate"] = ((df["likes"] + df["comments"]) / df["views"].replace(0, np.nan)).fillna(0)
    df["stream_view_ratio"] = (df["streams"] / df["views"].replace(0, np.nan)).replace(
        [np.inf, -np.inf], np.nan
    ).fillna(0)
    df["audio_momentum_score"] = (
        0.24 * df["danceability"]
        + 0.24 * df["energy"]
        + 0.18 * df["valence"]
        + 0.16 * _minmax(df["tempo"])
        + 0.10 * (1 - df["acousticness"])
        + 0.08 * (1 - _minmax(df["duration_min"]))
    )

    weighted_popularity = (
        0.52 * _minmax(df["log_streams"])
        + 0.22 * _minmax(df["log_views"])
        + 0.13 * _minmax(df["log_likes"])
        + 0.06 * _minmax(df["log_comments"])
        + 0.05 * _minmax(df["audio_momentum_score"])
        + 0.02 * df["official_video"].astype(int)
    )
    df["popularity_score"] = (weighted_popularity * 100).round(2)

    df["youtube_engagement_score"] = (
        100
        * (
            0.55 * _minmax(df["log_views"])
            + 0.30 * _minmax(df["log_likes"])
            + 0.15 * _minmax(df["log_comments"])
        )
    ).round(2)
    df["spotify_streaming_score"] = (100 * _minmax(df["log_streams"])).round(2)
    df["viral_index"] = (
        100
        * (
            0.38 * _minmax(df["engagement_rate"])
            + 0.28 * _minmax(df["log_likes"])
            + 0.19 * _minmax(df["log_comments"])
            + 0.15 * _minmax(df["audio_momentum_score"])
        )
    ).round(2)

    df["inferred_genre"] = df.apply(infer_genre, axis=1)
    df["simulated_region"] = df.apply(assign_region, axis=1)

    df["tempo_band"] = pd.cut(
        df["tempo"],
        bins=[0, 90, 115, 140, 250],
        labels=["Slow", "Groove", "Upbeat", "High BPM"],
        include_lowest=True,
    ).astype(object).fillna("Unknown Tempo").astype(str)
    df["duration_band"] = pd.cut(
        df["duration_min"],
        bins=[0, 2.5, 4, 6, 60],
        labels=["Short Form", "Radio Length", "Extended", "Long Form"],
        include_lowest=True,
    ).astype(object).fillna("Unknown Duration").astype(str)
    df["mood_segment"] = np.select(
        [
            (df["energy"] >= 0.65) & (df["valence"] >= 0.55),
            (df["energy"] >= 0.65) & (df["valence"] < 0.55),
            (df["energy"] < 0.65) & (df["valence"] >= 0.55),
        ],
        ["High Energy Positive", "High Energy Dark", "Chill Positive"],
        default="Chill Moody",
    )

    df["stream_rank"] = df["streams"].rank(method="dense", ascending=False).astype(int)
    df["stream_rank_pct"] = df["streams"].rank(pct=True, ascending=False)
    df["artist_total_streams"] = df.groupby("artist")["streams"].transform("sum")
    df["artist_track_count"] = df.groupby("artist")["track_id"].transform("nunique")
    df["artist_market_share_pct"] = (
        df["artist_total_streams"] / df["streams"].sum() * 100
    ).round(4)

    df = create_time_features(df)
    df["listener_segment"] = df.apply(assign_listener_segment, axis=1)
    df["is_viral_track"] = df["viral_index"] >= df["viral_index"].quantile(0.90)
    df["is_catalog_hit"] = (df["catalog_age_years"] >= 8) & (df["popularity_score"] >= 70)
    df["is_emerging_opportunity"] = (
        (df["viral_index"] >= df["viral_index"].quantile(0.75))
        & (df["popularity_score"] < df["popularity_score"].quantile(0.65))
    )

    ordered_columns = [
        "track_id",
        "artist",
        "track",
        "album",
        "album_type",
        "title",
        "channel",
        "dominant_platform",
        "inferred_genre",
        "simulated_region",
        "listener_segment",
        "mood_segment",
        "tempo_band",
        "duration_band",
        "simulated_month",
        "year",
        "quarter",
        "month_name",
        "season",
        "simulated_peak_hour",
        "listening_period",
        "inferred_release_year",
        "catalog_age_years",
        "streams",
        "views",
        "likes",
        "comments",
        "engagement_rate",
        "stream_view_ratio",
        "popularity_score",
        "spotify_streaming_score",
        "youtube_engagement_score",
        "viral_index",
        "audio_momentum_score",
        "artist_total_streams",
        "artist_track_count",
        "artist_market_share_pct",
        "stream_rank",
        "stream_rank_pct",
        "is_viral_track",
        "is_catalog_hit",
        "is_emerging_opportunity",
        "licensed",
        "official_video",
        "danceability",
        "energy",
        "loudness",
        "speechiness",
        "acousticness",
        "instrumentalness",
        "liveness",
        "valence",
        "tempo",
        "duration_min",
        "energy_liveness_ratio",
    ]
    df = df[ordered_columns].sort_values("stream_rank").reset_index(drop=True)

    master_path = PROCESSED_DIR / "spotify_streaming_master.csv"
    tableau_path = PROCESSED_DIR / "tableau_spotify_streaming_dataset.csv"
    df.to_csv(master_path, index=False)
    df.to_csv(tableau_path, index=False)

    data_quality = {
        "source_file": str(RAW_PATH),
        "raw_rows": int(original_shape[0]),
        "raw_columns": int(original_shape[1]),
        "processed_rows": int(df.shape[0]),
        "processed_columns": int(df.shape[1]),
        "duplicate_rows_removed": int(original_shape[0] - df.shape[0]),
        "missing_values_after_processing": int(df.isna().sum().sum()),
        "engineered_fields_note": (
            "Genre, region, listener segment, and month fields are deterministic "
            "analytical proxies because the Kaggle extract does not provide native "
            "listener, geography, or timestamp dimensions."
        ),
    }
    (REPORTS_DIR / "data_quality_report.json").write_text(
        json.dumps(data_quality, indent=2), encoding="utf-8"
    )

    return df


def main() -> None:
    df = build_master_dataset()
    print(f"Processed analytical dataset created: {df.shape[0]:,} rows x {df.shape[1]:,} columns")
    print(f"Output: {PROCESSED_DIR / 'spotify_streaming_master.csv'}")


if __name__ == "__main__":
    main()