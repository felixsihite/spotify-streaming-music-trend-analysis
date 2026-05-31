# Tableau Public Build Steps

This guide documents the final Tableau workflow used for the Spotify Streaming & Music Trend Analysis project.

## 1. Save File Name and Location

Save the Tableau workbook as:

```text
D:\Project\Data Analyst\spotify_streaming_&_music_trend_analysis\tableau\spotify_dashboard.twb
```

Use this exact GitHub-facing file name:

```text
spotify_dashboard.twb
```

Optional packaged export:

```text
D:\Project\Data Analyst\spotify_streaming_&_music_trend_analysis\tableau\spotify_dashboard.twbx
```

Only add the `.twbx` file if it is exported directly from Tableau.

The `.twb` workbook is configured to use the relative data folder:

```text
../data/processed
```

## 2. Main Data Source

Open Tableau Public and choose `Text file`.

Import:

```text
data/processed/tableau_spotify_streaming_dataset.csv
```

If fields appear in one column, set the field separator to semicolon (`;`).

## 3. Related Tables Used

Use `tableau_spotify_streaming_dataset` as the main table and relate only the required summary/fact files:

| Main Table | Related Table | Relationship |
|---|---|---|
| tableau_spotify_streaming_dataset | artist_performance_summary.csv | artist = artist |
| tableau_spotify_streaming_dataset | genre_performance_summary.csv | inferred_genre = inferred_genre |
| tableau_spotify_streaming_dataset | regional_streaming_summary.csv | simulated_region = simulated_region |
| tableau_spotify_streaming_dataset | listener_segment_summary.csv | listener_segment = listener_segment |
| tableau_spotify_streaming_dataset | monthly_track_streaming_fact.csv | track_id = track_id |

Do not relate `spotify_streaming_master.csv` to the master table because it duplicates the same analytical grain.

## 4. Dashboards Built

### Executive Overview

Includes:

- Total Streams KPI
- Total Artists KPI
- Total Genres KPI
- Average Popularity KPI
- Monthly Trend
- Genre Share
- Top Artists
- Region filter
- Genre filter

### Listener & Market Intelligence

Includes:

- Regional Behavior
- Listener Segment
- Viral Tracks

## 5. Visual Design

Use:

```text
Dashboard size: 1600 x 1000
Canvas background: #080B14 or #0F172A
Card background: white or very light neutral
Primary chart color: blue
Accent colors: emerald, purple, amber, red
```

This project uses a dark executive canvas with clean white analytical cards for readability.

## 6. Recommended Final Tableau Settings

- Hide unnecessary worksheet titles in KPI cards.
- Rename filter titles to `Region` and `Genre`.
- Set filters to `Multiple Values (Dropdown)`.
- Rename long axis titles to `Total Streams`.
- Hide row field labels where they reduce readability.
- Export screenshots after final layout QA.

## 7. Tableau Public Publishing

1. Save the workbook locally as `tableau/spotify_dashboard.twb`.
2. Optional: export `tableau/spotify_dashboard.twbx` as a packaged workbook.
3. Publish to Tableau Public.
4. Copy the public Tableau URL.
5. Add the link to the project README.