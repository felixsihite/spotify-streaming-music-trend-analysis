-- Genre intelligence queries
-- Dialect: DuckDB-compatible SQL

CREATE OR REPLACE VIEW spotify_master AS
SELECT *
FROM read_csv_auto('../data/processed/spotify_streaming_master.csv', header = true);

CREATE OR REPLACE VIEW genre_monthly_trends AS
SELECT *
FROM read_csv_auto('../data/processed/genre_monthly_trends.csv', header = true);

-- 1. Genre popularity ranking
SELECT
    inferred_genre,
    COUNT(DISTINCT track_id) AS tracks,
    COUNT(DISTINCT artist) AS artists,
    SUM(streams) AS total_streams,
    SUM(views) AS total_views,
    ROUND(SUM(streams) * 100.0 / SUM(SUM(streams)) OVER (), 2) AS stream_share_pct,
    ROUND(AVG(popularity_score), 2) AS avg_popularity_score,
    ROUND(AVG(viral_index), 2) AS avg_viral_index
FROM spotify_master
GROUP BY inferred_genre
ORDER BY total_streams DESC;

-- 2. Genre engagement efficiency
SELECT
    inferred_genre,
    ROUND(SUM(likes + comments) * 100.0 / NULLIF(SUM(views), 0), 2) AS engagement_rate_pct,
    ROUND(SUM(streams) / NULLIF(COUNT(DISTINCT track_id), 0), 0) AS streams_per_track,
    ROUND(AVG(audio_momentum_score), 3) AS avg_audio_momentum_score,
    ROUND(AVG(danceability), 3) AS avg_danceability,
    ROUND(AVG(energy), 3) AS avg_energy,
    ROUND(AVG(valence), 3) AS avg_valence
FROM spotify_master
GROUP BY inferred_genre
ORDER BY engagement_rate_pct DESC;

-- 3. Regional genre preferences
SELECT
    simulated_region,
    inferred_genre,
    SUM(streams) AS total_streams,
    ROUND(SUM(streams) * 100.0 / SUM(SUM(streams)) OVER (PARTITION BY simulated_region), 2) AS region_genre_share_pct,
    RANK() OVER (PARTITION BY simulated_region ORDER BY SUM(streams) DESC) AS regional_genre_rank
FROM spotify_master
GROUP BY simulated_region, inferred_genre
ORDER BY simulated_region, regional_genre_rank;

-- 4. Genre monthly growth trend
SELECT
    month,
    inferred_genre,
    monthly_streams,
    genre_stream_growth_pct,
    active_tracks,
    ROUND(avg_popularity, 2) AS avg_popularity,
    ROUND(avg_viral_index, 2) AS avg_viral_index
FROM genre_monthly_trends
ORDER BY inferred_genre, month;

-- 5. High-growth genre opportunities
WITH recent_period AS (
    SELECT
        inferred_genre,
        SUM(CASE WHEN month >= DATE '2024-07-01' THEN monthly_streams ELSE 0 END) AS recent_streams,
        SUM(CASE WHEN month < DATE '2024-07-01' THEN monthly_streams ELSE 0 END) AS prior_streams
    FROM genre_monthly_trends
    GROUP BY inferred_genre
)
SELECT
    inferred_genre,
    recent_streams,
    prior_streams,
    ROUND((recent_streams - prior_streams) * 100.0 / NULLIF(prior_streams, 0), 2) AS recent_growth_pct
FROM recent_period
ORDER BY recent_growth_pct DESC;