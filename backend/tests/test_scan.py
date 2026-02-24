"""Scan endpoint integration tests."""

import shutil
from pathlib import Path

from fastapi.testclient import TestClient
from PIL import Image


def _create_image(path: Path, size: tuple[int, int], color: tuple[int, int, int]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    image = Image.new("RGB", size, color)
    image.save(path)


def test_scan_run_and_queries(client: TestClient, tmp_path: Path) -> None:
    base_dir = tmp_path / "workspace"
    source_a = tmp_path / "source_a"
    source_b = tmp_path / "source_b"
    base_dir.mkdir(parents=True, exist_ok=True)
    source_a.mkdir(parents=True, exist_ok=True)
    source_b.mkdir(parents=True, exist_ok=True)

    clean_image = source_a / "photo_001.jpg"
    duplicate_image = source_b / "photo_002.jpg"
    screenshot_image = source_a / "Screenshot_2026-01-01.png"
    video_a = source_a / "clip.mp4"
    video_b = source_b / "clip.mp4"

    _create_image(clean_image, (1200, 900), (200, 20, 20))
    shutil.copy2(clean_image, duplicate_image)
    _create_image(screenshot_image, (1080, 1920), (20, 20, 200))
    video_a.write_bytes(b"video-data-12345")
    video_b.write_bytes(b"video-data-12345")

    response = client.post(
        "/api/v1/scan/run",
        json={
            "base_dir": str(base_dir),
            "source_dirs": [str(source_a), str(source_b)],
            "mode": "copy",
            "phash_threshold": 0,
        },
    )
    assert response.status_code == 200

    run_summary = response.json()
    run_id = run_summary["run_id"]
    assert run_summary["totals"]["scanned"] == 5
    assert run_summary["totals"]["duplicates"] >= 2
    assert run_summary["totals"]["screenshots"] >= 1

    run_response = client.get(f"/api/v1/scan/{run_id}")
    assert run_response.status_code == 200
    run_payload = run_response.json()
    assert run_payload["run_id"] == run_id
    assert Path(run_payload["reports"]["summary_json"]).exists()

    dup_response = client.get(f"/api/v1/scan/{run_id}/duplicates")
    assert dup_response.status_code == 200
    duplicates = dup_response.json()
    assert len(duplicates) >= 2

    screenshot_response = client.get(f"/api/v1/scan/{run_id}/screenshots")
    assert screenshot_response.status_code == 200
    screenshots = screenshot_response.json()
    assert len(screenshots) >= 1

    assert (base_dir / "SALIDAS" / "LIMPIAS").exists()
    assert (base_dir / "SALIDAS" / "DUPLICADOS").exists()
    assert (base_dir / "SALIDAS" / "SCREENSHOTS").exists()
    assert (base_dir / "REPORTES").exists()
    assert (base_dir / "LOGS").exists()

