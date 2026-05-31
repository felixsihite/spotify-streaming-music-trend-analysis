# Spotify Streaming & Music Trend Analysis

Enterprise-level music analytics and streaming intelligence portfolio project built with Python, SQL, Tableau Public, and Streamlit.

Live Streamlit demo: [spotify-streaming-music-trend-analysis-zncyrkerbkb4nzvsaxxwv2.streamlit.app](https://spotify-streaming-music-trend-analysis-zncyrkerbkb4nzvsaxxwv2.streamlit.app/)

Dataset source: [Spotify Dataset on Kaggle](https://www.kaggle.com/datasets/sanjanchaudhari/spotify-dataset)

## Business Problem

Music streaming platforms need deeper visibility into listener preferences, artist popularity, genre performance, regional behavior, streaming growth, engagement quality, and viral music opportunities. Without this visibility, product, marketing, and editorial teams have limited evidence for recommendation strategy, playlist programming, artist promotion, and regional content planning.

## Business Solution

This project analyzes Spotify streaming behavior using Python and SQL, prepares professional Tableau-ready analytical datasets, builds executive Tableau dashboards, and provides a Streamlit analytics application for interactive portfolio presentation.

## Executive KPI Snapshot

| KPI | Result |
|---|---:|
| Total Streams | 2.73T |
| Total Video Views | 1.90T |
| Total Artists | 2,074 |
| Total Tracks | 20,593 |
| Inferred Genre Segments | 8 |
| Simulated Regions | 6 |
| Average Popularity Score | 71.45 |
| Viral Track Watchlist | 2,065 |
| Catalog Hits | 9,679 |

## Portfolio Transparency

The Kaggle dataset includes track, artist, album, audio features, video engagement, platform dominance, and streaming metrics. It does not include native listener IDs, official genre labels, geography, or timestamp-level listening history. To simulate a real-world streaming analytics business case, this project creates deterministic analytical proxy fields:

- `inferred_genre`
- `simulated_region`
- `listener_segment`
- `simulated_month`
- `simulated_peak_hour`

These fields are clearly labeled in the processed datasets and reports.

## Project Objectives

- Clean and structure Spotify streaming data for analytics.
- Engineer popularity, engagement, viral, catalog, and opportunity metrics.
- Identify top artists, tracks, genres, regions, and listener segments.
- Analyze streaming growth, monthly trends, music category performance, and viral signals.
- Demonstrate SQL business intelligence workflows for executive reporting.
- Build Tableau dashboards for executive-level storytelling.
- Build a Streamlit analytics app using Python as the portfolio presentation layer.

## Repository Structure

```text
spotify_streaming_&_music_trend_analysis/
|-- data/
|   |-- raw/
|   `-- processed/
|-- notebooks/
|   `-- spotify_streaming_analysis.ipynb
|-- scripts/
|   |-- data_cleaning.py
|   |-- eda_analysis.py
|   |-- streaming_analysis.py
|   |-- genre_analysis.py
|   |-- artist_analysis.py
|   |-- visualization.py
|   `-- run_all.py
|-- sql/
|   |-- streaming_queries.sql
|   |-- genre_analysis_queries.sql
|   |-- artist_ranking_queries.sql
|   `-- trend_analysis_queries.sql
|-- tableau/
|   |-- spotify_dashboard.twb
|   |-- spotify_dashboard.twbx (optional packaged export)
|   |-- README.md
|   |-- TABLEAU_PUBLIC_BUILD_STEPS.md
|   `-- dashboard_screenshots/
|-- streamlit_app/
|   |-- app.py
|   |-- pages/
|   |   |-- README.md
|   |   `-- page_registry.md
|   |-- assets/
|   |   |-- README.md
|   |   `-- brand_palette.json
|   `-- requirements.txt
|-- .streamlit/
|   `-- config.toml
|-- outputs/
|   |-- charts/
|   |-- reports/
|   `-- insights/
|-- README.md
|-- requirements.txt
`-- .gitignore
```

## Data Preprocessing Workflow

The Python cleaning pipeline in `scripts/data_cleaning.py` performs:

- Column standardization and text normalization.
- Boolean and numeric field conversion.
- Duplicate handling.
- Missing value treatment.
- Track ID generation.
- Stream, view, like, and comment standardization.
- Popularity score engineering.
- Viral index engineering.
- Engagement rate calculation.
- Audio momentum scoring.
- Inferred genre segmentation from audio features.
- Simulated regional, listener, and time-based analytical dimensions.
- Tableau-ready CSV export.

Primary processed outputs:

- `data/processed/spotify_streaming_master.csv`
- `data/processed/tableau_spotify_streaming_dataset.csv`
- `data/processed/executive_kpis.csv`
- `data/processed/monthly_track_streaming_fact.csv`
- `data/processed/monthly_kpi_summary.csv`

## Exploratory Data Analysis

The EDA workflow analyzes:

- Streaming trends over time.
- Artist popularity and concentration.
- Genre performance and stream share.
- Regional streaming behavior.
- Listener engagement patterns.
- Song popularity distribution.
- Viral track watchlists.
- Audio-feature correlation.
- Seasonal and monthly listening behavior.

Chart assets are exported to `outputs/charts/`.

## SQL Business Intelligence

The SQL query suite demonstrates BI-ready thinking across:

- Executive KPI extraction.
- Top streamed artist analysis.
- Genre popularity ranking.
- Streaming trend aggregation.
- Monthly growth analysis.
- Regional performance analysis.
- Top tracks by popularity.
- Artist engagement metrics.
- Listener segment analysis.
- Viral track detection.
- Emerging artist opportunity discovery.

SQL files are DuckDB-compatible and can be adapted for PostgreSQL, BigQuery, Snowflake, or SQL Server.

## Tableau Dashboard

The Tableau deliverable is built in Tableau Public. The current editable local workbook is:

```text
tableau/spotify_dashboard.twb
```

For a self-contained shareable version, optionally export a packaged workbook from Tableau as:

```text
tableau/spotify_dashboard.twbx
```

The `.twb` workbook is valid for this repository because the related CSV data sources are stored in `data/processed/`. Its data connection uses the relative folder `../data/processed` from the Tableau workbook location.

Full Tableau build guide:

```text
tableau/TABLEAU_PUBLIC_BUILD_STEPS.md
```

Dashboard pages:

- Executive Overview
- Listener & Market Intelligence

Recommended screenshots:

```text
tableau/dashboard_screenshots/executive_overview.png
tableau/dashboard_screenshots/listener_market_intelligence.png
```

After publishing to Tableau Public, paste the public dashboard link here:

```text
Tableau Public Dashboard: <add link here>
```

## Streamlit Analytics Application

The portfolio application is built with Streamlit as the application and presentation layer.

Application folder:

```text
streamlit_app/
```

Run locally:

```bash
pip install -r streamlit_app/requirements.txt
streamlit run streamlit_app/app.py
```

Streamlit pages:

- Executive Overview
- Music Trends
- Artist Intelligence
- Genre Intelligence
- Listener Analytics

Key app features:

- Sidebar navigation.
- Region, genre, and listener-segment filters.
- Executive KPI cards.
- Interactive Plotly charts.
- Viral track watchlist.
- Filtered dataset download.
- Dark Spotify-inspired theme.

## Key Insights

- Post Malone leads artist-level stream concentration and functions as a catalog traffic anchor.
- Pop / Contemporary is the strongest inferred genre segment by stream volume.
- North America is the strongest simulated regional market.
- Mainstream Power Listeners represent the largest listener segment by stream share.
- Viral tracks should be monitored separately from catalog hits because they create short-window streaming spikes.
- Artist concentration and genre dominance can guide playlist programming, partnership evaluation, and recommendation strategy.

## Strategic Recommendations

1. Promote high-performing inferred genres in playlist surfaces to maximize engagement.
2. Prioritize partnership and editorial campaigns around artists with both high streams and high viral index.
3. Localize recommendation modules using regional preference patterns.
4. Separate catalog-hit retention strategy from viral discovery strategy.
5. Use listener segmentation to personalize marketing messages and playlist recommendations.
6. Track emerging opportunities where viral index is high but popularity score remains below the top tier.
7. Build monthly executive reviews around stream growth, artist momentum, and genre share movement.

## Tools & Technologies

- Python
- Pandas
- NumPy
- SQL
- DuckDB-compatible analytics SQL
- Tableau Public
- Streamlit
- Plotly
- Matplotlib
- Seaborn
- Git and GitHub

## How to Run the Data Pipeline

```bash
pip install -r requirements.txt
python scripts/run_all.py
```

The pipeline regenerates processed datasets, insights, reports, chart assets, and validation outputs.

## Interview Summary

**Business Problem:** Music streaming platforms needed deeper insights into listener preferences, trending artists, genre popularity, regional behavior, and streaming patterns to optimize engagement strategies, recommendation systems, and music promotion decisions.

**Business Solution:** Performed advanced streaming trend analysis, artist popularity evaluation, genre intelligence analysis, and listener behavior analytics using Python and SQL. Developed executive-level Tableau dashboards and a Streamlit analytics application to identify music trends and support data-driven music platform strategy.

## Conclusion

This project simulates a real-world enterprise music analytics workflow combining Python data processing, SQL business intelligence, Tableau dashboarding, Streamlit application development, and professional data storytelling. It is designed to be portfolio-ready for Data Analyst, Product Analyst, Business Intelligence Analyst, Marketing Analyst, and analytics-focused data science roles.
