-- Artist ranking and partnership intelligence queries
-- Dialect: DuckDB-compatible SQL

CREATE OR REPLACE VIEW spotify_master AS
SELECT *
FROM read_csv_auto('../data/processed/spotify_streaming_master.csv', header = true);

CREATE OR REPLACE VIEW artist_monthly_performance AS
SELECT *
FROM read_csv_auto('../data/processed/artist_monthly_performance.csv', header = true);

-- 1. Top streamed artists analysis
SELECT
    artist,
    COUNT(DISTINCT track_id) AS tracks,
    COUNT(DISTINCT inferred_genre) AS genre_count,
    SUM(streams) AS total_streams,
    SUM(views) AS total_views,
    ROUND(SUM(streams) * 100.0 / SUM(SUM(streams)) OVER (), 3) AS artist_stream_share_pct,
    ROUND(AVG(popularity_score), 2) AS avg_popularity_score,
    ROUND(AVG(viral_index), 2) AS avg_viral_index
FROM spotify_master
GROUP BY artist
ORDER BY total_streams DESC
LIMIT 100;

-- 2. Artist engagement metrics
SELECT
    artist,
    SUM(likes) AS total_likes,
    SUM(comments) AS total_comments,
    SUM(views) AS total_views,
    ROUND(SUM(likes + comments) * 100.0 / NULLIF(SUM(views), 0), 2) AS engagement_rate_pct,
    ROUND(AVG(stream_view_ratio), 2) AS avg_stream_view_ratio,
    COUNT(CASE WHEN is_viral_track THEN 1 END) AS viral_tracks
FROM spotify_master
GROUP BY artist
HAVING SUM(views) > 0
ORDER BY engagement_rate_pct DESC, viral_tracks DESC
LIMIT 100;

-- 3. Artist momentum by latest six-month trend
WITH momentum AS (
    SELECT
        artist,
        SUM(CASE WHEN month >= DATE '2024-07-01' THEN monthly_streams ELSE 0 END) AS recent_streams,
        SUM(CASE WHEN month < DATE '2024-07-01' THEN monthly_streams ELSE 0 END) AS prior_streams,
        AVG(avg_viral_index) AS avg_viral_index
    FROM artist_monthly_performance
    GROUP BY artist
)
SELECT
    artist,
    recent_streams,
    prior_streams,
    ROUND((recent_streams - prior_streams) * 100.0 / NULLIF(prior_streams, 0), 2) AS recent_growth_pct,
    ROUND(avg_viral_index, 2) AS avg_viral_index
FROM momentum
ORDER BY recent_growth_pct DESC, avg_viral_index DESC
LIMIT 50;

-- 4. Artist portfolio breadth by genre
SELECT
    artist,
    inferred_genre,
    COUNT(DISTINCT track_id) AS tracks,
    SUM(streams) AS genre_streams,
    ROUND(SUM(streams) * 100.0 / SUM(SUM(streams)) OVER (PARTITION BY artist), 2) AS artist_genre_mix_pct
FROM spotify_master
GROUP BY artist, inferred_genre
QUALIFY RANK() OVER (PARTITION BY artist ORDER BY SUM(streams) DESC) <= 3
ORDER BY artist, artist_genre_mix_pct DESC;