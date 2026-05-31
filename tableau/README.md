# Tableau Dashboard Deliverable

## Workbook Location

The current editable Tableau Public workbook is:

```text
D:\Project\Data Analyst\spotify_streaming_&_music_trend_analysis\tableau\spotify_dashboard.twb
```

Use this GitHub-facing file name:

```text
spotify_dashboard.twb
```

This `.twb` file is valid because the supporting CSV files are stored in `data/processed/` inside the same repository. The workbook uses a relative data path (`../data/processed`) so it is easier to open after cloning the repository.

Optional packaged export:

```text
D:\Project\Data Analyst\spotify_streaming_&_music_trend_analysis\tableau\spotify_dashboard.twbx
```

Use `.twbx` only if you want a self-contained packaged workbook. Do not create a fake `.twbx`; export it directly from Tableau.

## Dashboard Pages Built

- Executive Overview
- Listener & Market Intelligence

## Screenshot Location

Export dashboard screenshots to:

```text
tableau/dashboard_screenshots/
```

Recommended screenshot names:

```text
executive_overview.png
listener_market_intelligence.png
```

## Tableau Public Link

After publishing, paste the Tableau Public dashboard link in:

- `README.md`
- `streamlit_app/app.py` if you want to display the external Tableau link in the app

## Data Sources

Primary file:

```text
data/processed/tableau_spotify_streaming_dataset.csv
```

If Tableau asks to locate the data file after moving the project, point it to the same file above.

Supporting files used for worksheet-level analytics:

```text
data/processed/monthly_track_streaming_fact.csv
data/processed/artist_performance_summary.csv
data/processed/genre_performance_summary.csv
data/processed/regional_streaming_summary.csv
data/processed/listener_segment_summary.csv
```

## Recommended Save and Publish Steps

1. In Tableau Public, click `File`.
2. Use `Save As` or `Save to Tableau Public`.
3. Save the local editable workbook as:

```text
tableau/spotify_dashboard.twb
```

4. Optional: export a packaged workbook as `tableau/spotify_dashboard.twbx`.
5. Publish to Tableau Public.
6. Copy the public dashboard URL.
7. Update the README dashboard section with the URL.