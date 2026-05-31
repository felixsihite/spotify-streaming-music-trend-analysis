# Processed Data Validation Report

Overall status: **PASS**

## File-Level Audit

| File | Rows | Columns | Null Cells | Blank Cells | Infinite Numeric Cells | Status |
|---|---:|---:|---:|---:|---:|---|
| artist_genre_portfolio.csv | 7,743 | 5 | 0 | 0 | 0 | pass |
| artist_monthly_performance.csv | 2,880 | 8 | 0 | 0 | 0 | pass |
| artist_performance_summary.csv | 2,074 | 15 | 0 | 0 | 0 | pass |
| audio_engagement_correlation_matrix.csv | 15 | 16 | 0 | 0 | 0 | pass |
| executive_kpis.csv | 1 | 10 | 0 | 0 | 0 | pass |
| genre_monthly_trends.csv | 192 | 8 | 0 | 0 | 0 | pass |
| genre_performance_summary.csv | 8 | 15 | 0 | 0 | 0 | pass |
| genre_region_matrix.csv | 8 | 7 | 0 | 0 | 0 | pass |
| listener_segment_summary.csv | 6 | 9 | 0 | 0 | 0 | pass |
| metric_distribution_summary.csv | 11 | 12 | 0 | 0 | 0 | pass |
| monthly_kpi_summary.csv | 24 | 9 | 0 | 0 | 0 | pass |
| monthly_track_streaming_fact.csv | 494,232 | 12 | 0 | 0 | 0 | pass |
| regional_streaming_summary.csv | 6 | 9 | 0 | 0 | 0 | pass |
| spotify_streaming_master.csv | 20,593 | 55 | 0 | 0 | 0 | pass |
| tableau_spotify_streaming_dataset.csv | 20,593 | 55 | 0 | 0 | 0 | pass |
| top_tracks_by_popularity.csv | 250 | 12 | 0 | 0 | 0 | pass |
| viral_tracks_watchlist.csv | 100 | 12 | 0 | 0 | 0 | pass |

## Business Consistency Audit

| Check | Left Value | Right Value | Tolerance % | Status |
|---|---:|---:|---:|---|
| Master rows match Tableau extract rows | 20593 | 20593 | 0.0 | pass |
| Master columns match Tableau extract columns | 55 | 55 | 0.0 | pass |
| Master total streams match executive KPI | 2731652549029.0 | 2731652549029.0 | 1e-06 | pass |
| Master artist count matches executive KPI | 2074 | 2074 | 0.0 | pass |
| Master genre count matches executive KPI | 8 | 8 | 0.0 | pass |
| Track IDs are unique in master | True | True | 0.0 | pass |
| Artist summary streams reconcile to master | 2731652549029.0 | 2731652549029.0 | 1e-06 | pass |
| Genre summary streams reconcile to master | 2731652549029.0 | 2731652549029.0 | 1e-06 | pass |
| Regional summary streams reconcile to master | 2731652549029.0 | 2731652549029.0 | 1e-06 | pass |
| Listener summary streams reconcile to master | 2731652549029.0 | 2731652549029.0 | 1e-06 | pass |
| Monthly fact streams reconcile to master | 2731652549029.0 | 2731652549028.998 | 1e-06 | pass |
| Monthly KPI streams reconcile to monthly fact | 2731652549029.0 | 2731652549028.998 | 1e-06 | pass |
| Monthly fact covers every master track | 20593 | 20593 | 0.0 | pass |

## Issues

- No issues found. All processed CSV files are Tableau-ready.