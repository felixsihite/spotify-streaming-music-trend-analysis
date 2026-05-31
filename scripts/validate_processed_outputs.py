"""Validate processed CSV outputs for Tableau readiness.

The validation checks are intentionally strict for portfolio delivery:
- every processed CSV must parse correctly
- no null cells
- no blank string cells
- no infinite numeric values
- core KPI totals must reconcile across summary files
- the Tableau extract must match the master analytical dataset
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
REPORTS_DIR = PROJECT_ROOT / "outputs" / "reports"

PROCESSED_FILES = [
    "artist_genre_portfolio.csv",
    "artist_monthly_performance.csv",
    "artist_performance_summary.csv",
    "audio_engagement_correlation_matrix.csv",
    "executive_kpis.csv",
    "genre_monthly_trends.csv",
    "genre_performance_summary.csv",
    "genre_region_matrix.csv",
    "listener_segment_summary.csv",
    "metric_distribution_summary.csv",
    "monthly_kpi_summary.csv",
    "monthly_track_streaming_fact.csv",
    "regional_streaming_summary.csv",
    "spotify_streaming_master.csv",
    "tableau_spotify_streaming_dataset.csv",
    "top_tracks_by_popularity.csv",
    "viral_tracks_watchlist.csv",
]


def _load_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path)


def _blank_count(path: Path) -> int:
    df = pd.read_csv(path, keep_default_na=False, dtype=str)
    return int(df.apply(lambda col: col.str.strip().eq("")).sum().sum())


def _numeric_inf_count(df: pd.DataFrame) -> int:
    numeric = df.select_dtypes(include=[np.number])
    if numeric.empty:
        return 0
    return int(np.isinf(numeric.to_numpy()).sum())


def audit_files() -> tuple[pd.DataFrame, list[str]]:
    rows: list[dict[str, object]] = []
    issues: list[str] = []

    for filename in PROCESSED_FILES:
        path = PROCESSED_DIR / filename
        if not path.exists():
            issues.append(f"Missing file: {filename}")
            rows.append(
                {
                    "file": filename,
                    "rows": 0,
                    "columns": 0,
                    "null_cells": 0,
                    "blank_cells": 0,
                    "infinite_numeric_cells": 0,
                    "status": "missing",
                }
            )
            continue

        try:
            df = _load_csv(path)
        except Exception as exc:  # pragma: no cover - used as CLI validation
            issues.append(f"CSV parse failed for {filename}: {exc}")
            rows.append(
                {
                    "file": filename,
                    "rows": 0,
                    "columns": 0,
                    "null_cells": 0,
                    "blank_cells": 0,
                    "infinite_numeric_cells": 0,
                    "status": "parse_failed",
                }
            )
            continue

        null_cells = int(df.isna().sum().sum())
        blank_cells = _blank_count(path)
        infinite_numeric_cells = _numeric_inf_count(df)
        status = "pass" if null_cells == 0 and blank_cells == 0 and infinite_numeric_cells == 0 else "fail"

        if null_cells:
            issues.append(f"{filename}: {null_cells} null cells")
        if blank_cells:
            issues.append(f"{filename}: {blank_cells} blank string cells")
        if infinite_numeric_cells:
            issues.append(f"{filename}: {infinite_numeric_cells} infinite numeric cells")
        if len(df.columns) <= 1 and filename not in {"executive_kpis.csv"}:
            issues.append(f"{filename}: parsed as {len(df.columns)} column(s), check delimiter")
            status = "fail"

        rows.append(
            {
                "file": filename,
                "rows": len(df),
                "columns": len(df.columns),
                "null_cells": null_cells,
                "blank_cells": blank_cells,
                "infinite_numeric_cells": infinite_numeric_cells,
                "status": status,
            }
        )

    return pd.DataFrame(rows), issues


def _pct_diff(left: float, right: float) -> float:
    denominator = max(abs(left), abs(right), 1.0)
    return abs(left - right) / denominator


def audit_business_consistency() -> tuple[pd.DataFrame, list[str]]:
    checks: list[dict[str, object]] = []
    issues: list[str] = []

    master = pd.read_csv(PROCESSED_DIR / "spotify_streaming_master.csv")
    tableau = pd.read_csv(PROCESSED_DIR / "tableau_spotify_streaming_dataset.csv")
    executive = pd.read_csv(PROCESSED_DIR / "executive_kpis.csv").iloc[0]
    monthly_fact = pd.read_csv(PROCESSED_DIR / "monthly_track_streaming_fact.csv")
    monthly_kpis = pd.read_csv(PROCESSED_DIR / "monthly_kpi_summary.csv")
    artist_summary = pd.read_csv(PROCESSED_DIR / "artist_performance_summary.csv")
    genre_summary = pd.read_csv(PROCESSED_DIR / "genre_performance_summary.csv")
    regional_summary = pd.read_csv(PROCESSED_DIR / "regional_streaming_summary.csv")
    listener_summary = pd.read_csv(PROCESSED_DIR / "listener_segment_summary.csv")

    def add_check(name: str, left: float | int | bool, right: float | int | bool, tolerance_pct: float = 0.0) -> None:
        passed = left == right if isinstance(left, bool) else _pct_diff(float(left), float(right)) <= tolerance_pct
        checks.append(
            {
                "check": name,
                "left_value": left,
                "right_value": right,
                "tolerance_pct": tolerance_pct,
                "status": "pass" if passed else "fail",
            }
        )
        if not passed:
            issues.append(f"{name}: {left} vs {right}")

    master_streams = float(master["streams"].sum())
    add_check("Master rows match Tableau extract rows", len(master), len(tableau))
    add_check("Master columns match Tableau extract columns", len(master.columns), len(tableau.columns))
    add_check("Master total streams match executive KPI", master_streams, float(executive["total_streams"]), 0.000001)
    add_check("Master artist count matches executive KPI", master["artist"].nunique(), int(executive["total_artists"]))
    add_check("Master genre count matches executive KPI", master["inferred_genre"].nunique(), int(executive["total_genres"]))
    add_check("Track IDs are unique in master", bool(master["track_id"].is_unique), True)
    add_check("Artist summary streams reconcile to master", master_streams, float(artist_summary["total_streams"].sum()), 0.000001)
    add_check("Genre summary streams reconcile to master", master_streams, float(genre_summary["total_streams"].sum()), 0.000001)
    add_check("Regional summary streams reconcile to master", master_streams, float(regional_summary["total_streams"].sum()), 0.000001)
    add_check("Listener summary streams reconcile to master", master_streams, float(listener_summary["total_streams"].sum()), 0.000001)
    add_check("Monthly fact streams reconcile to master", master_streams, float(monthly_fact["monthly_streams"].sum()), 0.000001)
    add_check(
        "Monthly KPI streams reconcile to monthly fact",
        float(monthly_kpis["monthly_streams"].sum()),
        float(monthly_fact["monthly_streams"].sum()),
        0.000001,
    )
    add_check("Monthly fact covers every master track", master["track_id"].nunique(), monthly_fact["track_id"].nunique())

    return pd.DataFrame(checks), issues


def write_report(file_audit: pd.DataFrame, consistency_audit: pd.DataFrame, issues: list[str]) -> Path:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    csv_path = REPORTS_DIR / "processed_data_validation_summary.csv"
    file_audit.to_csv(csv_path, index=False)

    status = "PASS" if not issues else "FAIL"
    lines = [
        "# Processed Data Validation Report",
        "",
        f"Overall status: **{status}**",
        "",
        "## File-Level Audit",
        "",
        "| File | Rows | Columns | Null Cells | Blank Cells | Infinite Numeric Cells | Status |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]
    for row in file_audit.itertuples(index=False):
        lines.append(
            f"| {row.file} | {row.rows:,} | {row.columns:,} | {row.null_cells:,} | "
            f"{row.blank_cells:,} | {row.infinite_numeric_cells:,} | {row.status} |"
        )

    lines.extend(
        [
            "",
            "## Business Consistency Audit",
            "",
            "| Check | Left Value | Right Value | Tolerance % | Status |",
            "|---|---:|---:|---:|---|",
        ]
    )
    for row in consistency_audit.itertuples(index=False):
        lines.append(
            f"| {row.check} | {row.left_value} | {row.right_value} | {row.tolerance_pct} | {row.status} |"
        )

    lines.extend(["", "## Issues", ""])
    if issues:
        lines.extend([f"- {issue}" for issue in issues])
    else:
        lines.append("- No issues found. All processed CSV files are Tableau-ready.")

    report_path = REPORTS_DIR / "processed_data_validation_report.md"
    report_path.write_text("\n".join(lines), encoding="utf-8")
    return report_path


def validate_processed_outputs() -> None:
    file_audit, file_issues = audit_files()
    consistency_audit, consistency_issues = audit_business_consistency()
    issues = file_issues + consistency_issues
    report_path = write_report(file_audit, consistency_audit, issues)
    print(f"Validation report created: {report_path}")
    if issues:
        for issue in issues:
            print(f"ISSUE: {issue}")
        raise SystemExit(1)
    print("All processed CSV outputs passed validation.")


def main() -> None:
    validate_processed_outputs()


if __name__ == "__main__":
    main()