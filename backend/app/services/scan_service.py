"""Use case service that orchestrates media scan runs."""

import logging
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from app.core.logging import close_logger_handlers, create_run_logger
from app.domain.entities.media_file import MediaFile
from app.domain.enums.scan_mode import ScanMode
from app.infrastructure.filesystem.path_manager import PathManager, ScanPaths
from app.infrastructure.repositories.run_repository import FileRunRepository
from app.schemas.scan import ScanRunRequest
from app.services.duplicate_detection_service import DuplicateDetectionService
from app.services.file_operation_service import FileOperationService
from app.services.media_discovery_service import MediaDiscoveryService
from app.services.recycle_bin_service import RecycleBinService
from app.services.report_service import ReportService
from app.services.screenshot_detection_service import ScreenshotDetectionService


class ScanService:
    """Handle full scan execution and run retrieval APIs."""

    def __init__(
        self,
        run_repository: FileRunRepository,
        path_manager: PathManager,
        media_discovery: MediaDiscoveryService,
        screenshot_detection: ScreenshotDetectionService,
        file_operation: FileOperationService,
        recycle_bin_service: RecycleBinService,
        report_service: ReportService,
        default_phash_threshold: int = 0,
    ) -> None:
        self._run_repository = run_repository
        self._path_manager = path_manager
        self._media_discovery = media_discovery
        self._screenshot_detection = screenshot_detection
        self._file_operation = file_operation
        self._recycle_bin_service = recycle_bin_service
        self._report_service = report_service
        self._default_phash_threshold = default_phash_threshold
        self._logger = logging.getLogger(self.__class__.__name__)

    def run_scan(self, request: ScanRunRequest, log_level: str = "INFO") -> dict:
        """Execute scan end-to-end and persist run payload."""
        run_id = uuid4().hex
        started_at = datetime.now(timezone.utc)

        base_dir = Path(request.base_dir).expanduser().resolve()
        source_dirs = [Path(item).expanduser().resolve() for item in request.source_dirs]
        scan_paths = self._path_manager.prepare_base_structure(base_dir)
        run_logger = create_run_logger(
            run_id=run_id,
            log_file=scan_paths.logs_dir / f"run_{run_id}.log",
            level=log_level,
        )

        try:
            self._validate_directories(base_dir, source_dirs)
            run_logger.info("Starting scan run %s", run_id)
            run_logger.info("Scan mode: %s", request.mode.value)
            run_logger.info("Base directory: %s", base_dir)
            run_logger.info("Source directories: %s", source_dirs)

            phash_threshold = (
                request.phash_threshold
                if request.phash_threshold is not None
                else self._default_phash_threshold
            )

            media_files = self._media_discovery.discover(source_dirs=source_dirs, logger=run_logger)
            duplicate_detection = DuplicateDetectionService()
            processed_items: list[dict] = []

            for media_file in media_files:
                processed = self._process_one_file(
                    media_file=media_file,
                    base_dir=base_dir,
                    paths=scan_paths,
                    mode=request.mode,
                    phash_threshold=phash_threshold,
                    duplicate_detection=duplicate_detection,
                    run_id=run_id,
                    run_logger=run_logger,
                )
                processed_items.append(processed)

            finished_at = datetime.now(timezone.utc)
            payload = self._build_payload(
                run_id=run_id,
                base_dir=base_dir,
                mode=request.mode,
                source_dirs=source_dirs,
                phash_threshold=phash_threshold,
                started_at=started_at,
                finished_at=finished_at,
                items=processed_items,
            )

            reports = self._report_service.write_reports(base_dir=base_dir, run_payload=payload)
            payload["reports"] = reports

            self._run_repository.save(run_id=run_id, payload=payload)
            run_logger.info("Scan run %s completed.", run_id)

            return payload
        finally:
            close_logger_handlers(run_logger)

    def get_run(self, run_id: str) -> dict | None:
        """Return persisted run payload."""
        return self._run_repository.get(run_id)

    def get_duplicates(self, run_id: str) -> list[dict]:
        """Return duplicate items from a run."""
        run = self._run_repository.get(run_id)
        if run is None:
            return []
        return [item for item in run["items"] if item["category"] == "DUPLICADOS"]

    def get_screenshots(self, run_id: str) -> list[dict]:
        """Return screenshot items from a run."""
        run = self._run_repository.get(run_id)
        if run is None:
            return []
        return [item for item in run["items"] if item["category"] == "SCREENSHOTS"]

    def _process_one_file(
        self,
        media_file: MediaFile,
        base_dir: Path,
        paths: ScanPaths,
        mode: ScanMode,
        phash_threshold: int,
        duplicate_detection: DuplicateDetectionService,
        run_id: str,
        run_logger: logging.Logger,
    ) -> dict:
        """Process a single file: classify + perform filesystem action."""
        is_screenshot, screenshot_reason = self._screenshot_detection.detect(media_file)
        is_duplicate, duplicate_of, duplicate_reason, _ = duplicate_detection.detect(
            media_file=media_file,
            phash_threshold=phash_threshold,
        )

        category = "LIMPIAS"
        reason = None
        if is_screenshot:
            category = "SCREENSHOTS"
            reason = screenshot_reason
        elif is_duplicate:
            category = "DUPLICADOS"
            reason = duplicate_reason

        category_dir = self._category_directory(paths, category)
        item = {
            "source_path": str(media_file.path),
            "category": category,
            "media_type": media_file.media_type,
            "action": "skipped",
            "output_path": None,
            "recycle_bin_item_id": None,
            "recycle_bin_path": None,
            "duplicate_of": duplicate_of,
            "reason": reason,
            "error": None,
        }

        try:
            if mode == ScanMode.MOVE:
                destination = self._file_operation.move_to_directory(media_file.path, category_dir)
                item["action"] = "moved"
                item["output_path"] = str(destination)
            elif mode == ScanMode.COPY:
                destination = self._file_operation.copy_to_directory(media_file.path, category_dir)
                item["action"] = "copied"
                item["output_path"] = str(destination)
            else:
                destination = self._file_operation.copy_to_directory(media_file.path, category_dir)
                item["action"] = "copied"
                item["output_path"] = str(destination)

                if category in {"DUPLICADOS", "SCREENSHOTS"}:
                    recycle_item = self._recycle_bin_service.send_to_bin(
                        source_path=media_file.path,
                        base_dir=base_dir,
                        run_id=run_id,
                    )
                    item["action"] = "recycled"
                    item["recycle_bin_item_id"] = recycle_item.item_id
                    item["recycle_bin_path"] = recycle_item.bin_path
        except Exception as exc:  # noqa: BLE001
            run_logger.exception("Error processing %s: %s", media_file.path, exc)
            item["action"] = "error"
            item["error"] = str(exc)

        return item

    @staticmethod
    def _category_directory(paths: ScanPaths, category: str) -> Path:
        if category == "DUPLICADOS":
            return paths.duplicados_dir
        if category == "SCREENSHOTS":
            return paths.screenshots_dir
        return paths.limpias_dir

    @staticmethod
    def _validate_directories(base_dir: Path, source_dirs: list[Path]) -> None:
        if not base_dir.exists():
            base_dir.mkdir(parents=True, exist_ok=True)

        invalid = [str(directory) for directory in source_dirs if not directory.exists() or not directory.is_dir()]
        if invalid:
            raise ValueError(f"Invalid source directories: {', '.join(invalid)}")

    def _build_payload(
        self,
        run_id: str,
        base_dir: Path,
        mode: ScanMode,
        source_dirs: list[Path],
        phash_threshold: int,
        started_at: datetime,
        finished_at: datetime,
        items: list[dict],
    ) -> dict:
        totals = {
            "scanned": len(items),
            "clean": sum(1 for item in items if item["category"] == "LIMPIAS"),
            "duplicates": sum(1 for item in items if item["category"] == "DUPLICADOS"),
            "screenshots": sum(1 for item in items if item["category"] == "SCREENSHOTS"),
            "errors": sum(1 for item in items if item["action"] == "error"),
            "recycled": sum(1 for item in items if item["action"] == "recycled"),
        }
        return {
            "run_id": run_id,
            "base_dir": str(base_dir),
            "mode": mode.value,
            "source_dirs": [str(path) for path in source_dirs],
            "phash_threshold": phash_threshold,
            "started_at": started_at.isoformat(),
            "finished_at": finished_at.isoformat(),
            "totals": totals,
            "reports": {},
            "items": items,
        }
