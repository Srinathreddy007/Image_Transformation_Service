"""
Routes: /api/images

Endpoint summary:
  POST   /api/images          Upload → remove bg → flip → host → return URL
  GET    /api/images          List all processed images
  DELETE /api/images/{id}     Delete an image from cloud storage
"""

import logging
import time
import uuid
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile

logger = logging.getLogger("image_transform")

from app.config import settings
from app.models.schemas import (
    DeleteResponse,
    ErrorResponse,
    ImageListResponse,
    ImageResponse,
)
from app.services import background_removal, cloud_storage, image_processing

router = APIRouter(prefix="/api/images", tags=["Images"])


# Helper Fuunction to validate  the uploaded image


def _validate_upload(file: UploadFile, contents: bytes) -> None:
    """Raise an HTTPException if the file doesn't meet our requirements."""

    if not file.filename:
        raise HTTPException(status_code=400, detail="Filename is missing.")

    ext = Path(file.filename).suffix.lower()
    if ext not in settings.ALLOWED_EXTENSIONS:
        allowed = ", ".join(sorted(settings.ALLOWED_EXTENSIONS))
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{ext}'. Allowed types: {allowed}",
        )

    max_bytes = settings.MAX_FILE_SIZE_MB * 1024 * 1024
    if len(contents) > max_bytes:
        raise HTTPException(
            status_code=400,
            detail=f"File exceeds the {settings.MAX_FILE_SIZE_MB} MB size limit.",
        )


# POST /api/images — upload  and process 


@router.post(
    "",
    response_model=ImageResponse,
    status_code=201,
    responses={400: {"model": ErrorResponse}, 500: {"model": ErrorResponse}},
    summary="Upload an image for processing",
    description=(
        "Accepts an image file, removes its background via remove.bg API, "
        "flips it horizontally, and uploads the result to ImgBB."
    ),
)
async def upload_image(file: UploadFile = File(...)):
    pipeline_start = time.perf_counter()

    contents = await file.read()
    _validate_upload(file, contents)

    # bg removal → flip → cloud upload 

    # Step 1 — Background removal where remove.bg is being used as a third-party API
    t0 = time.perf_counter()
    try:
        bg_removed = await background_removal.remove_background(contents)
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    t1 = time.perf_counter()
    logger.info("Step 1 — Background removal: %.2fs", t1 - t0)

    # Step 2 — Horizontal flip (local, Pillow)
    t2 = time.perf_counter()
    try:
        flipped = image_processing.flip_horizontal(bg_removed)
    except ValueError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    t3 = time.perf_counter()
    logger.info("Step 2 — Horizontal flip:     %.2fs", t3 - t2)

    # Step 3 — Upload to ImgBB
    image_id = uuid.uuid4().hex[:12]
    t4 = time.perf_counter()
    try:
        cloud_result = await cloud_storage.upload_image(flipped, public_id=image_id)
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    t5 = time.perf_counter()
    logger.info("Step 3 — ImgBB upload:        %.2fs", t5 - t4)

    total = time.perf_counter() - pipeline_start
    logger.info("Total pipeline:               %.2fs", total)

    return ImageResponse(
        id=cloud_result["public_id"],
        original_filename=file.filename or "unknown",
        url=cloud_result["url"],
        created_at=cloud_result["created_at"],
    )


#  GET /api/images — List all


@router.get(
    "",
    response_model=ImageListResponse,
    summary="List all processed images",
)
async def list_images():
    try:
        images = cloud_storage.list_images()
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    items = [
        ImageResponse(
            id=img["public_id"],
            original_filename="—",  # ImgBB doesn't store the original name
            url=img["url"],
            created_at=img["created_at"],
        )
        for img in images
    ]

    return ImageListResponse(count=len(items), images=items)


# DELETE /api/images/{image_id} — Remove the specific image from cloud


@router.delete(
    "/{image_id:path}",
    response_model=DeleteResponse,
    responses={404: {"model": ErrorResponse}, 502: {"model": ErrorResponse}},
    summary="Delete a processed image",
)
async def delete_image(image_id: str):
    try:
        deleted = await cloud_storage.delete_image(image_id)
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    if not deleted:
        raise HTTPException(status_code=404, detail="Image not found on cloud storage.")

    return DeleteResponse(id=image_id)
