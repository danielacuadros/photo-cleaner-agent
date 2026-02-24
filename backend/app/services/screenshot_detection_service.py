"""Service to detect screenshot files using heuristics."""

from app.domain.constants import COMMON_SCREENSHOT_RESOLUTIONS, SCREENSHOT_KEYWORDS
from app.domain.entities.media_file import MediaFile


class ScreenshotDetectionService:
    """Detect if a media file is likely a screenshot."""

    _common_ratios = [16 / 9, 9 / 16, 19.5 / 9, 9 / 19.5, 4 / 3, 3 / 4]

    def detect(self, media_file: MediaFile) -> tuple[bool, str | None]:
        """Return whether media file is screenshot and detection reason."""
        lowered_name = media_file.name.lower()
        name_match = any(keyword in lowered_name for keyword in SCREENSHOT_KEYWORDS)

        if name_match:
            return True, "filename_keyword"

        if media_file.media_type != "image" or not media_file.width or not media_file.height:
            return False, None

        if (media_file.width, media_file.height) in COMMON_SCREENSHOT_RESOLUTIONS:
            return True, "common_resolution"

        if self._looks_like_screenshot_resolution(media_file.width, media_file.height, media_file.extension):
            return True, "resolution_heuristic"

        return False, None

    def _looks_like_screenshot_resolution(self, width: int, height: int, extension: str) -> bool:
        """Heuristic for screenshot-like dimensions."""
        if min(width, height) < 720:
            return False

        ratio = width / height
        ratio_match = any(abs(ratio - known_ratio) <= 0.06 for known_ratio in self._common_ratios)
        png_bias = extension == ".png"
        return ratio_match and png_bias

