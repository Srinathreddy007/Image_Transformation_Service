"""
Service: Background Removal  (remove.bg API)

Sends raw image bytes to the remove.bg REST API and returns the result.
Free tier: 50 API calls / month — no credit card required.

API docs: https://www.remove.bg/api
"""

import httpx

from app.config import settings

REMOVE_BG_URL = "https://api.remove.bg/v1.0/removebg"


async def remove_background(image_bytes: bytes) -> bytes:
    """
    Call the remove.bg API to strip the background from an image.

    Args:
        image_bytes: Raw bytes of the uploaded image.

    Returns:
        PNG bytes of the image with the background removed.

    Raises:
        RuntimeError: If the API call fails for any reason.
    """
    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(
            REMOVE_BG_URL,
            files={"image_file": ("image.png", image_bytes, "image/png")},
            data={"size": "auto"},
            headers={"X-Api-Key": settings.REMOVE_BG_API_KEY},
        )

    if response.status_code != 200:
        try:
            error_detail = response.json().get("errors", [{}])[0].get(
                "title", response.text
            )
        except Exception:
            error_detail = response.text

        # Provide a user-friendly message for common failures.
        if response.status_code == 400 and "foreground" in error_detail.lower():
            raise RuntimeError(
                "Could not detect a clear subject in this image. "
                "Try uploading a photo with a person, animal, product, or "
                "other distinct foreground object."
            )

        raise RuntimeError(
            f"remove.bg API error (HTTP {response.status_code}): {error_detail}"
        )

    return response.content
