"""
Pydantic models that define the shape of every API response.

Using explicit models (instead of raw dicts) gives us:
  - Automatic validation and serialisation
  - Self-documenting OpenAPI / Swagger schemas
  - Type safety across the codebase
"""

from pydantic import BaseModel, Field


# Single image 


class ImageResponse(BaseModel):
    """Returned after a successful upload or when fetching a single image."""

    id: str = Field(..., description="Unique identifier (Cloudinary public_id)")
    original_filename: str = Field(..., description="Name of the file the user uploaded")
    url: str = Field(..., description="Public URL of the processed image")
    created_at: str = Field(..., description="ISO 8601 timestamp of creation")


# Image List


class ImageListResponse(BaseModel):
    """Wraps a list of images for the GET /api/images endpoint."""

    count: int
    images: list[ImageResponse]


# Deletion


class DeleteResponse(BaseModel):
    """Returned after a successful deletion."""

    detail: str = "Image deleted successfully."
    id: str


# Errors 

class ErrorResponse(BaseModel):
    """Standard error envelope used across all error responses."""

    detail: str
