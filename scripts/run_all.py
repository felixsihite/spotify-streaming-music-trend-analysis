"""Run the complete Spotify analytics pipeline."""

from __future__ import annotations

from data_cleaning import main as clean_data
from streaming_analysis import main as streaming_analysis
from genre_analysis import main as genre_analysis
from artist_analysis import main as artist_analysis
from eda_analysis import main as eda_analysis
from visualization import main as visualization
from dashboard_screenshots import main as dashboard_screenshots
from validate_processed_outputs import main as validate_processed_outputs


def main() -> None:
    clean_data()
    streaming_analysis()
    genre_analysis()
    artist_analysis()
    eda_analysis()
    visualization()
    dashboard_screenshots()
    validate_processed_outputs()
    print("Complete Spotify Streaming & Music Trend Analysis pipeline finished.")


if __name__ == "__main__":
    main()