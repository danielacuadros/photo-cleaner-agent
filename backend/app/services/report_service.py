"""Service for writing scan reports to disk."""

import csv
import json
from pathlib import Path
from typing import Any

from app.infrastructure.filesystem.path_manager import PathManager


class ReportService:
    """Generate and persist run reports (JSON and CSV)."""

    def __init__(self, path_manager: PathManager) -> None:
        self._path_manager = path_manager

    def write_reports(self, base_dir: Path, run_payload: dict[str, Any]) -> dict[str, str]:
        """Write JSON summary and CSV files for a scan run."""
        paths = self._path_manager.prepare_base_structure(base_dir)
        run_id = run_payload["run_id"]

        summary_json_path = paths.reports_dir / f"scan_{run_id}.json"
        all_csv_path = paths.reports_dir / f"scan_{run_id}_items.csv"
        duplicates_csv_path = paths.reports_dir / f"scan_{run_id}_duplicates.csv"
        screenshots_csv_path = paths.reports_dir / f"scan_{run_id}_screenshots.csv"

        report_paths = {
            "summary_json": str(summary_json_path),
            "items_csv": str(all_csv_path),
            "duplicates_csv": str(duplicates_csv_path),
            "screenshots_csv": str(screenshots_csv_path),
        }

        payload_with_reports = {**run_payload, "reports": report_paths}

        summary_json_path.write_text(
            json.dumps(payload_with_reports, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

        self._write_csv(all_csv_path, payload_with_reports["items"])
        self._write_csv(
            duplicates_csv_path,
            [row for row in payload_with_reports["items"] if row["category"] == "DUPLICADOS"],
        )
        self._write_csv(
            screenshots_csv_path,
            [row for row in payload_with_reports["items"] if row["category"] == "SCREENSHOTS"],
        )

        return report_paths

    @staticmethod
    def _write_csv(csv_path: Path, rows: list[dict[str, Any]]) -> None:
        fieldnames = [
            "source_path",
            "category",
            "media_type",
            "action",
            "output_path",
            "recycle_bin_item_id",
            "recycle_bin_path",
            "duplicate_of",
            "reason",
            "error",
        ]
        with csv_path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            writer.writeheader()
            for row in rows:
                writer.writerow({key: row.get(key) for key in fieldnames})
