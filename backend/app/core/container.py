"""Simple dependency container for application services."""

from dataclasses import dataclass

from app.core.config import Settings
from app.infrastructure.filesystem.path_manager import PathManager
from app.infrastructure.repositories.run_repository import FileRunRepository
from app.services.file_operation_service import FileOperationService
from app.services.media_discovery_service import MediaDiscoveryService
from app.services.recycle_bin_service import RecycleBinService
from app.services.report_service import ReportService
from app.services.scan_service import ScanService
from app.services.screenshot_detection_service import ScreenshotDetectionService


@dataclass(slots=True)
class AppContainer:
    """Container with initialized application dependencies."""

    path_manager: PathManager
    run_repository: FileRunRepository
    scan_service: ScanService
    recycle_bin_service: RecycleBinService


def build_container(settings: Settings) -> AppContainer:
    """Build and wire all singleton services."""
    path_manager = PathManager()
    run_repository = FileRunRepository(storage_dir=settings.run_store_dir)
    media_discovery = MediaDiscoveryService()
    screenshot_detection = ScreenshotDetectionService()
    file_operation = FileOperationService()
    recycle_bin_service = RecycleBinService(path_manager=path_manager)
    report_service = ReportService(path_manager=path_manager)

    scan_service = ScanService(
        run_repository=run_repository,
        path_manager=path_manager,
        media_discovery=media_discovery,
        screenshot_detection=screenshot_detection,
        file_operation=file_operation,
        recycle_bin_service=recycle_bin_service,
        report_service=report_service,
        default_phash_threshold=settings.phash_threshold_default,
    )

    return AppContainer(
        path_manager=path_manager,
        run_repository=run_repository,
        scan_service=scan_service,
        recycle_bin_service=recycle_bin_service,
    )

