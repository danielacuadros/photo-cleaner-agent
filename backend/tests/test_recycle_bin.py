"""Recycle bin endpoint integration tests."""

import shutil
from pathlib import Path

from fastapi.testclient import TestClient
from PIL import Image


def _create_image(path: Path, size: tuple[int, int], color: tuple[int, int, int]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    image = Image.new("RGB", size, color)
    image.save(path)


def test_recycle_bin_restore_and_empty(client: TestClient, tmp_path: Path) -> None:
    base_dir = tmp_path / "workspace"
    source = tmp_path / "source"
    base_dir.mkdir(parents=True, exist_ok=True)
    source.mkdir(parents=True, exist_ok=True)

    original = source / "holiday.jpg"
    duplicate = source / "holiday_copy.jpg"
    _create_image(original, (1200, 800), (10, 120, 60))
    shutil.copy2(original, duplicate)

    run_response = client.post(
        "/api/v1/scan/run",
        json={
            "base_dir": str(base_dir),
            "source_dirs": [str(source)],
            "mode": "delete",
            "phash_threshold": 0,
        },
    )
    assert run_response.status_code == 200

    list_response = client.get("/api/v1/recycle-bin", params={"base_dir": str(base_dir)})
    assert list_response.status_code == 200
    items = list_response.json()["items"]
    assert len(items) >= 1

    first_item_id = items[0]["item_id"]
    restore_response = client.post(
        "/api/v1/recycle-bin/restore",
        json={
            "base_dir": str(base_dir),
            "item_id": first_item_id,
        },
    )
    assert restore_response.status_code == 200
    restored_payload = restore_response.json()
    assert restored_payload["status"] == "restored"
    assert Path(restored_payload["original_path"]).exists()

    empty_without_confirm = client.post(
        "/api/v1/recycle-bin/empty",
        json={"base_dir": str(base_dir), "confirm": False},
    )
    assert empty_without_confirm.status_code == 400

    empty_with_confirm = client.post(
        "/api/v1/recycle-bin/empty",
        json={"base_dir": str(base_dir), "confirm": True},
    )
    assert empty_with_confirm.status_code == 200
    assert "deleted_count" in empty_with_confirm.json()

