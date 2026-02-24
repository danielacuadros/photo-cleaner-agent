"""Filesystem path management utilities."""

from dataclasses import dataclass
from pathlib import Path

from app.utils.file_utils import is_subpath


@dataclass(slots=True)
class ScanPaths:
    """Common output directories used by a scan run."""

    base_dir: Path
    salidas_root: Path
    limpias_dir: Path
    duplicados_dir: Path
    screenshots_dir: Path
    recycle_root: Path
    recycle_files_dir: Path
    recycle_index_file: Path
    reports_dir: Path
    logs_dir: Path


class PathManager:
    """Creates and validates app filesystem paths."""

    def prepare_base_structure(self, base_dir: Path) -> ScanPaths:
        """Create required output directories for a scan."""
        resolved_base = base_dir.resolve()

        salidas_root = resolved_base / "SALIDAS"
        limpias_dir = salidas_root / "LIMPIAS"
        duplicados_dir = salidas_root / "DUPLICADOS"
        screenshots_dir = salidas_root / "SCREENSHOTS"

        recycle_root = resolved_base / "PAPELERA"
        recycle_files_dir = recycle_root / "FILES"
        recycle_index_file = recycle_root / "INDEX.jsonl"

        reports_dir = resolved_base / "REPORTES"
        logs_dir = resolved_base / "LOGS"

        for directory in (
            limpias_dir,
            duplicados_dir,
            screenshots_dir,
            recycle_files_dir,
            reports_dir,
            logs_dir,
        ):
            directory.mkdir(parents=True, exist_ok=True)

        recycle_index_file.touch(exist_ok=True)

        return ScanPaths(
            base_dir=resolved_base,
            salidas_root=salidas_root,
            limpias_dir=limpias_dir,
            duplicados_dir=duplicados_dir,
            screenshots_dir=screenshots_dir,
            recycle_root=recycle_root,
            recycle_files_dir=recycle_files_dir,
            recycle_index_file=recycle_index_file,
            reports_dir=reports_dir,
            logs_dir=logs_dir,
        )

    def ensure_within_base(self, base_dir: Path, candidate: Path) -> None:
        """Validate that candidate path is inside base_dir."""
        if not is_subpath(candidate.resolve(), base_dir.resolve()):
            raise ValueError("Path must be inside base_dir.")

