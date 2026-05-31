-- Streaming trend and music intelligence queries
-- Dialect: DuckDB-compatible SQL

CREATE OR REPLACE VIEW spotify_master AS
SELECT *
FROM read_csv_auto('../data/processed/spotify_streaming_master.csv', header = true);

CREATE OR REPLACE VIEW monthly_track_fact AS
SELECT *
FROM read_csv_auto('../data/processed/monthly_track_streaming_fact.csv', header = true);

-- 1. Monthly streaming growth analysis
WITH monthly AS (
    SELECT
        month,
        SUM(monthly_streams) AS total_streams,
        SUM(monthly_views) AS total_views,
        COUNT(DISTINCT track_id) AS active_tracks,
        COUNT(DISTINCT artist) AS active_artists
    FROM monthly_track_fact
    GROUP BY month
)
SELECT
    month,
    total_streams,
    total_views,
    active_tracks,
    active_artists,
    ROUND((total_streams - LAG(total_streams) OVER (ORDER BY month)) * 100.0
        / NULLIF(LAG(total_streams) OVER (ORDER BY month), 0), 2) AS monthly_growth_pct,
    ROUND(AVG(total_streams) OVER (ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 2) AS rolling_3m_streams
FROM monthly
ORDER BY month;

-- 2. Seasonal music trends
SELECT
    season,
    inferred_genre,
    COUNT(DISTINCT track_id) AS tracks,
    SUM(streams) AS total_streams,
    ROUND(AVG(popularity_score), 2) AS avg_popularity_score,
    ROUND(AVG(viral_index), 2) AS avg_viral_index
FROM spotify_master
GROUP BY season, inferred_genre
ORDER BY season, total_streams DESC;

-- 3. Viral track detection
SELECT
    artist,
    track,
    inferred_genre,
    simulated_region,
    streams,
    views,
    likes,
    comments,
    ROUND(engagement_rate * 100, 2) AS engagement_rate_pct,
    ROUND(popularity_score, 2) AS popularity_score,
    ROUND(viral_index, 2) AS viral_index,
    listener_segment
FROM spotify_master
WHERE is_viral_track
ORDER BY viral_index DESC, streams DESC
LIMIT 100;

-- 4. Listener peak-period behavior
SELECT
    listening_period,
    simulated_peak_hour,
    COUNT(DISTINCT track_id) AS tracks,
    SUM(streams) AS total_streams,
    ROUND(SUM(streams) * 100.0 / SUM(SUM(streams)) OVER (), 2) AS stream_share_pct,
    ROUND(AVG(popularity_score), 2) AS avg_popularity_score
FROM spotify_master
GROUP BY listening_period, simulated_peak_hour
ORDER BY total_streams DESC;

-- 5. Emerging artist opportunity detection
SELECT
    artist,
    COUNT(DISTINCT track_id) AS opportunity_tracks,
    SUM(streams) AS current_streams,
    ROUND(AVG(viral_index), 2) AS avg_viral_index,
    ROUND(AVG(popularity_score), 2) AS avg_popularity_score,
    STRING_AGG(DISTINCT inferred_genre, ', ') AS genre_mix
FROM spotify_master
WHERE is_emerging_opportunity
GROUP BY artist
ORDER BY avg_viral_index DESC, opportunity_tracks DESC
LIMIT 50;