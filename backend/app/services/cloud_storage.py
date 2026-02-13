"""
Service: Cloud Storage  (ImgBB)

Handles uploading, listing, and deleting images via ImgBB.
Each uploaded image gets a permanent public URL.

ImgBB has no "list" or "delete-by-id" API, so we keep a lightweight
local JSON registry that maps image IDs to their metadata and delete URLs.

Free tier: no strict rate limit.  https://api.imgbb.com
"""

from __future__ import annotations

import base64
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import httpx

from app.config import settings

IMGBB_UPLOAD_URL = "https://api.imgbb.com/1/upload"

# Local registry — persists image metadata between server restarts.
# On App Engine the filesystem is read only except /tmp, so we use /tmp there.
if settings.is_production:
    REGISTRY_PATH = Path("/tmp/uploads/registry.json")
else:
    REGISTRY_PATH = Path(__file__).resolve().parent.parent.parent / "uploads" / "registry.json"
REGISTRY_PATH.parent.mkdir(parents=True, exist_ok=True)


# Registry helpers 


def _load_registry() -> dict[str, dict[str, Any]]:
    """Read the JSON registry from disk. Returns an empty dict if missing."""
    if not REGISTRY_PATH.exists():
        return {}
    try:
        return json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def _save_registry(registry: dict[str, dict[str, Any]]) -> None:
    """Write the registry dict to disk as formatted JSON."""
    REGISTRY_PATH.write_text(
        json.dumps(registry, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


# Public API

async def upload_image(image_bytes: bytes, public_id: str) -> dict[str, Any]:
    """
    Upload processed image bytes to ImgBB.

    Args:
        image_bytes: Raw PNG bytes to upload.
        public_id:   Unique identifier for this image.

    Returns:
        Dict with: public_id, url, delete_url, created_at.

    Raises:
        RuntimeError: If the upload fails.
    """
    b64_image = base64.b64encode(image_bytes).decode("utf-8")

    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(
            IMGBB_UPLOAD_URL,
            data={
                "key": settings.IMGBB_API_KEY,
                "image": b64_image,
                "name": public_id,
            },
        )

    if response.status_code != 200:
        try:
            detail = response.json().get("error", {}).get("message", response.text)
        except Exception:
            detail = response.text
        raise RuntimeError(f"ImgBB upload failed (HTTP {response.status_code}): {detail}")

    data = response.json().get("data", {})

    record = {
        "public_id": public_id,
        "url": data.get("display_url", data.get("url", "")),
        "delete_url": data.get("delete_url", ""),
        "created_at": datetime.now(tz=timezone.utc).isoformat(),
    }

    # Persist to local registry so we can list / delete later.
    registry = _load_registry()
    registry[public_id] = record
    _save_registry(registry)

    return record


def list_images() -> list[dict[str, Any]]:
    """
    List all images from the local registry.

    Returns:
        A list of dicts, each with: public_id, url, created_at.
    """
    registry = _load_registry()
    return [
        {
            "public_id": rec["public_id"],
            "url": rec["url"],
            "created_at": rec["created_at"],
        }
        for rec in registry.values()
    ]


async def delete_image(public_id: str) -> bool:
    """
    Delete an image by hitting the delete URL that ImgBB returned on upload.

    Returns:
        True if the image was found in the registry and the delete request was sent.

    Raises:
        RuntimeError: If the HTTP request itself errors out.
    """
    registry = _load_registry()
    record = registry.get(public_id)

    if not record:
        return False

    delete_url = record.get("delete_url", "")

    if delete_url:
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                await client.get(delete_url)
        except Exception as exc:
            raise RuntimeError(f"ImgBB delete request failed: {exc}") from exc

    # Remove from local registry regardless.
    del registry[public_id]
    _save_registry(registry)

    return True
