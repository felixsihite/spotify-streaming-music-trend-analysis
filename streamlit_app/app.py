from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data" / "processed"

COLOR_SEQUENCE = [
    "#22D3EE",
    "#8B5CF6",
    "#34D399",
    "#F59E0B",
    "#FB7185",
    "#60A5FA",
    "#A3E635",
    "#F472B6",
]


st.set_page_config(
    page_title="Spotify Streaming & Music Trend Analysis",
    layout="wide",
)


def read_csv_smart(path: Path) -> pd.DataFrame:
    sample = path.read_text(encoding="utf-8-sig", errors="replace")[:4096]
    delimiter = ";" if sample.count(";") > sample.count(",") else ","
    return pd.read_csv(path, sep=delimiter, encoding="utf-8-sig")


@st.cache_data(show_spinner=False)
def load_data() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    master = read_csv_smart(DATA_DIR / "tableau_spotify_streaming_dataset.csv")
    monthly = read_csv_smart(DATA_DIR / "monthly_track_streaming_fact.csv")
    viral = read_csv_smart(DATA_DIR / "viral_tracks_watchlist.csv")

    master["simulated_month"] = pd.to_datetime(master["simulated_month"], errors="coerce")
    monthly["month"] = pd.to_datetime(monthly["month"], errors="coerce")

    numeric_cols = [
        "streams",
        "views",
        "likes",
        "comments",
        "engagement_rate",
        "popularity_score",
        "viral_index",
        "spotify_streaming_score",
        "youtube_engagement_score",
    ]
    for frame in (master, viral):
        for col in numeric_cols:
            if col in frame.columns:
                frame[col] = pd.to_numeric(frame[col], errors="coerce").fillna(0)

    for col in ["monthly_streams", "monthly_views", "popularity_score", "viral_index"]:
        if col in monthly.columns:
            monthly[col] = pd.to_numeric(monthly[col], errors="coerce").fillna(0)

    return master, monthly, viral


def abbreviate_number(value: float) -> str:
    value = float(value)
    abs_value = abs(value)
    if abs_value >= 1_000_000_000_000:
        return f"{value / 1_000_000_000_000:.2f}T"
    if abs_value >= 1_000_000_000:
        return f"{value / 1_000_000_000:.2f}B"
    if abs_value >= 1_000_000:
        return f"{value / 1_000_000:.2f}M"
    if abs_value >= 1_000:
        return f"{value / 1_000:.2f}K"
    return f"{value:,.0f}"


def filter_frame(
    frame: pd.DataFrame,
    regions: list[str],
    genres: list[str],
    segments: list[str],
) -> pd.DataFrame:
    filtered = frame.copy()
    if regions and "simulated_region" in filtered.columns:
        filtered = filtered[filtered["simulated_region"].isin(regions)]
    if genres and "inferred_genre" in filtered.columns:
        filtered = filtered[filtered["inferred_genre"].isin(genres)]
    if segments and "listener_segment" in filtered.columns:
        filtered = filtered[filtered["listener_segment"].isin(segments)]
    return filtered


def horizontal_bar(
    data: pd.DataFrame,
    x: str,
    y: str,
    title: str,
    color: str | None = None,
    labels: dict[str, str] | None = None,
):
    fig = px.bar(
        data,
        x=x,
        y=y,
        orientation="h",
        color=color,
        color_discrete_sequence=COLOR_SEQUENCE,
        color_continuous_scale=["#1E293B", "#22D3EE", "#8B5CF6"],
        title=title,
        labels=labels or {},
        template="plotly_dark",
    )
    fig.update_layout(
        height=420,
        margin=dict(l=10, r=10, t=58, b=35),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(15,23,42,0.35)",
        title_font_size=20,
        showlegend=False,
        yaxis=dict(autorange="reversed"),
    )
    fig.update_xaxes(gridcolor="rgba(148,163,184,0.16)", zeroline=False)
    fig.update_yaxes(gridcolor="rgba(148,163,184,0.08)")
    return fig


master_df, monthly_df, viral_df = load_data()

st.sidebar.title("Navigation")
page = st.sidebar.radio(
    "Select analysis page",
    [
        "Executive Overview",
        "Music Trends",
        "Artist Intelligence",
        "Genre Intelligence",
        "Listener Analytics",
    ],
)

st.sidebar.title("Filters")
region_options = sorted(master_df["simulated_region"].dropna().unique().tolist())
genre_options = sorted(master_df["inferred_genre"].dropna().unique().tolist())
segment_options = sorted(master_df["listener_segment"].dropna().unique().tolist())

selected_regions = st.sidebar.multiselect("Region", region_options, default=region_options)
selected_genres = st.sidebar.multiselect("Genre", genre_options, default=genre_options)
selected_segments = st.sidebar.multiselect("Listener Segment", segment_options, default=segment_options)

filtered_master = filter_frame(master_df, selected_regions, selected_genres, selected_segments)
filtered_monthly = filter_frame(monthly_df, selected_regions, selected_genres, selected_segments)
filtered_viral = filter_frame(viral_df, selected_regions, selected_genres, selected_segments)

st.title("Spotify Streaming & Music Trend Analysis")
st.caption("Executive streaming intelligence built with Python, SQL, Tableau, and Streamlit")

if filtered_master.empty:
    st.warning("No data available for the selected filters.")
    st.stop()

total_streams = filtered_master["streams"].sum()
total_artists = filtered_master["artist"].nunique()
total_genres = filtered_master["inferred_genre"].nunique()
avg_popularity = filtered_master["popularity_score"].mean()

if page == "Executive Overview":
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Streams", abbreviate_number(total_streams))
    col2.metric("Total Artists", f"{total_artists:,}")
    col3.metric("Total Genres", f"{total_genres:,}")
    col4.metric("Average Popularity", f"{avg_popularity:.1f}")

    monthly_trend = (
        filtered_monthly.groupby("month", as_index=False)["monthly_streams"]
        .sum()
        .sort_values("month")
    )
    genre_share = (
        filtered_master.groupby("inferred_genre", as_index=False)["streams"]
        .sum()
        .sort_values("streams", ascending=False)
    )
    genre_share["stream_share_pct"] = genre_share["streams"] / genre_share["streams"].sum() * 100

    left, right = st.columns([1, 1.45])
    with left:
        fig = px.line(
            monthly_trend,
            x="month",
            y="monthly_streams",
            markers=True,
            title="Monthly Streaming Trend",
            labels={"month": "Month", "monthly_streams": "Monthly Streams"},
            template="plotly_dark",
            color_discrete_sequence=["#22D3EE"],
        )
        fig.update_layout(
            height=420,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(15,23,42,0.35)",
            margin=dict(l=10, r=10, t=58, b=35),
        )
        fig.update_yaxes(gridcolor="rgba(148,163,184,0.16)", tickformat=".2s")
        fig.update_xaxes(gridcolor="rgba(148,163,184,0.08)")
        st.plotly_chart(fig, use_container_width=True)

    with right:
        fig = horizontal_bar(
            genre_share,
            x="streams",
            y="inferred_genre",
            title="Genre Market Share",
            color="inferred_genre",
            labels={"streams": "Streams", "inferred_genre": "Genre"},
        )
        fig.update_traces(
            text=genre_share["stream_share_pct"].map(lambda value: f"{value:.1f}%"),
            textposition="outside",
        )
        st.plotly_chart(fig, use_container_width=True)

    top_artists = (
        filtered_master.groupby("artist", as_index=False)
        .agg(streams=("streams", "sum"), avg_popularity=("popularity_score", "mean"))
        .sort_values("streams", ascending=False)
        .head(10)
    )
    st.plotly_chart(
        horizontal_bar(
            top_artists,
            x="streams",
            y="artist",
            title="Top Artists by Streams",
            color="avg_popularity",
            labels={"streams": "Streams", "artist": "Artist", "avg_popularity": "Avg Popularity"},
        ),
        use_container_width=True,
    )

elif page == "Music Trends":
    st.subheader("Music Trends")
    trend = (
        filtered_monthly.groupby(["month", "inferred_genre"], as_index=False)["monthly_streams"]
        .sum()
        .sort_values("month")
    )
    fig = px.line(
        trend,
        x="month",
        y="monthly_streams",
        color="inferred_genre",
        title="Monthly Streams by Genre",
        labels={"month": "Month", "monthly_streams": "Monthly Streams", "inferred_genre": "Genre"},
        template="plotly_dark",
        color_discrete_sequence=COLOR_SEQUENCE,
    )
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(15,23,42,0.35)")
    st.plotly_chart(fig, use_container_width=True)

    trending_tracks = (
        filtered_master.sort_values(["viral_index", "popularity_score"], ascending=False)
        .loc[:, ["artist", "track", "inferred_genre", "streams", "popularity_score", "viral_index"]]
        .head(25)
    )
    st.dataframe(trending_tracks, use_container_width=True, hide_index=True)

elif page == "Artist Intelligence":
    st.subheader("Artist Intelligence")
    artists = (
        filtered_master.groupby("artist", as_index=False)
        .agg(
            streams=("streams", "sum"),
            tracks=("track", "nunique"),
            avg_popularity=("popularity_score", "mean"),
            avg_viral_index=("viral_index", "mean"),
        )
        .sort_values("streams", ascending=False)
        .head(25)
    )
    st.plotly_chart(
        horizontal_bar(
            artists.head(15),
            x="streams",
            y="artist",
            title="Artist Ranking by Streams",
            color="avg_popularity",
            labels={"streams": "Streams", "artist": "Artist"},
        ),
        use_container_width=True,
    )
    st.dataframe(artists, use_container_width=True, hide_index=True)

elif page == "Genre Intelligence":
    st.subheader("Genre Intelligence")
    genres = (
        filtered_master.groupby("inferred_genre", as_index=False)
        .agg(
            streams=("streams", "sum"),
            tracks=("track", "nunique"),
            artists=("artist", "nunique"),
            avg_popularity=("popularity_score", "mean"),
            avg_viral_index=("viral_index", "mean"),
        )
        .sort_values("streams", ascending=False)
    )
    st.plotly_chart(
        horizontal_bar(
            genres,
            x="streams",
            y="inferred_genre",
            title="Genre Performance",
            color="avg_popularity",
            labels={"streams": "Streams", "inferred_genre": "Genre"},
        ),
        use_container_width=True,
    )
    st.dataframe(genres, use_container_width=True, hide_index=True)

elif page == "Listener Analytics":
    st.subheader("Listener Analytics")
    col1, col2 = st.columns(2)

    regional = (
        filtered_master.groupby("simulated_region", as_index=False)
        .agg(streams=("streams", "sum"), avg_popularity=("popularity_score", "mean"))
        .sort_values("streams", ascending=False)
    )
    segments = (
        filtered_master.groupby("listener_segment", as_index=False)
        .agg(
            streams=("streams", "sum"),
            tracks=("track", "nunique"),
            artists=("artist", "nunique"),
            avg_engagement=("engagement_rate", "mean"),
        )
        .sort_values("streams", ascending=False)
    )

    with col1:
        st.plotly_chart(
            horizontal_bar(
                regional,
                x="streams",
                y="simulated_region",
                title="Regional Streaming Behavior",
                color="avg_popularity",
                labels={"streams": "Streams", "simulated_region": "Region"},
            ),
            use_container_width=True,
        )

    with col2:
        st.plotly_chart(
            horizontal_bar(
                segments,
                x="streams",
                y="listener_segment",
                title="Listener Segment Performance",
                color="avg_engagement",
                labels={"streams": "Streams", "listener_segment": "Listener Segment"},
            ),
            use_container_width=True,
        )

    viral_view = (
        filtered_viral.sort_values("viral_index", ascending=False)
        .loc[:, ["artist", "track", "inferred_genre", "simulated_region", "streams", "popularity_score", "viral_index"]]
        .head(25)
    )
    st.dataframe(viral_view, use_container_width=True, hide_index=True)

st.download_button(
    "Download Filtered Master Dataset",
    data=filtered_master.to_csv(index=False).encode("utf-8"),
    file_name="filtered_spotify_streaming_dataset.csv",
    mime="text/csv",
)