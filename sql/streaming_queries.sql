-- Spotify Streaming & Music Trend Analysis
-- SQL Business Intelligence Query Suite
-- Dialect: DuckDB-compatible SQL. Adjust read_csv_auto paths if running from another directory.

CREATE OR REPLACE VIEW spotify_master AS
SELECT *
FROM read_csv_auto('../data/processed/spotify_streaming_master.csv', header = true);

CREATE OR REPLACE VIEW monthly_kpis AS
SELECT *
FROM read_csv_auto('../data/processed/monthly_kpi_summary.csv', header = true);

CREATE OR REPLACE VIEW monthly_track_fact AS
SELECT *
FROM read_csv_auto('../data/processed/monthly_track_streaming_fact.csv', header = true);

-- 1. Executive KPI scorecard
SELECT
    SUM(streams) AS total_streams,
    SUM(views) AS total_video_views,
    COUNT(DISTINCT track_id) AS total_tracks,
    COUNT(DISTINCT artist) AS total_artists,
    COUNT(DISTINCT inferred_genre) AS total_genres,
    COUNT(DISTINCT simulated_region) AS total_regions,
    ROUND(AVG(popularity_score), 2) AS avg_popularity_score,
    ROUND(AVG(engagement_rate), 4) AS avg_engagement_rate,
    SUM(CASE WHEN is_viral_track THEN 1 ELSE 0 END) AS viral_track_count,
    SUM(CASE WHEN is_catalog_hit THEN 1 ELSE 0 END) AS catalog_hit_count
FROM spotify_master;

-- 2. Monthly streaming growth and rolling trend
SELECT
    month,
    monthly_streams,
    monthly_views,
    active_tracks,
    active_artists,
    ROUND(stream_growth_pct, 2) AS stream_growth_pct,
    rolling_3m_streams
FROM monthly_kpis
ORDER BY month;

-- 3. Top streamed tracks with engagement signals
SELECT
    stream_rank,
    artist,
    track,
    inferred_genre,
    simulated_region,
    dominant_platform,
    streams,
    views,
    ROUND(popularity_score, 2) AS popularity_score,
    ROUND(viral_index, 2) AS viral_index,
    ROUND(engagement_rate * 100, 2) AS engagement_rate_pct
FROM spotify_master
ORDER BY streams DESC
LIMIT 50;

-- 4. Platform performance comparison
SELECT
    dominant_platform,
    COUNT(DISTINCT track_id) AS tracks,
    COUNT(DISTINCT artist) AS artists,
    SUM(streams) AS total_streams,
    SUM(views) AS total_views,
    ROUND(AVG(popularity_score), 2) AS avg_popularity_score,
    ROUND(AVG(viral_index), 2) AS avg_viral_index
FROM spotify_master
GROUP BY dominant_platform
ORDER BY total_streams DESC;

-- 5. Listener behavior KPI table
SELECT
    listener_segment,
    COUNT(DISTINCT track_id) AS tracks,
    COUNT(DISTINCT artist) AS artists,
    SUM(streams) AS total_streams,
    ROUND(SUM(streams) * 100.0 / SUM(SUM(streams)) OVER (), 2) AS stream_share_pct,
    ROUND(AVG(popularity_score), 2) AS avg_popularity_score,
    ROUND(AVG(viral_index), 2) AS avg_viral_index,
    ROUND(AVG(engagement_rate) * 100, 2) AS avg_engagement_rate_pct
FROM spotify_master
GROUP BY listener_segment
ORDER BY total_streams DESC;

-- 6. Viral spike detection by month
WITH genre_month AS (
    SELECT
        month,
        inferred_genre,
        SUM(monthly_streams) AS genre_monthly_streams,
        ROUND(AVG(viral_index), 2) AS avg_viral_index,
        COUNT(DISTINCT track_id) AS tracks
    FROM monthly_track_fact
    GROUP BY month, inferred_genre
),
threshold AS (
    SELECT QUANTILE_CONT(avg_viral_index, 0.80) AS viral_cutoff
    FROM genre_month
)
SELECT
    genre_month.*
FROM genre_month
CROSS JOIN threshold
WHERE genre_month.avg_viral_index >= threshold.viral_cutoff
ORDER BY month, avg_viral_index DESC;