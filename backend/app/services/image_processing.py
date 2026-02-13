"""
Service: Image Processing  (Pillow)

Pure image manipulation — no network calls, no side effects.
Currently performs a single transform (horizontal flip),
but the module is structured so additional transforms can be added easily.
"""

from io import BytesIO

from PIL import Image

def flip_horizontal(image_bytes: bytes) -> bytes:
    """
    Flip an image along the vertical axis (mirror it horizontally).

    Args:
        image_bytes: Raw PNG/image bytes.

    Returns:
        PNG bytes of the flipped image.

    Raises:
        ValueError: If the bytes cannot be decoded as an image.
    """
    try:
        img = Image.open(BytesIO(image_bytes))
    except Exception as exc:
        raise ValueError(f"Cannot decode image: {exc}") from exc

    flipped = img.transpose(Image.FLIP_LEFT_RIGHT)

    buffer = BytesIO()
    flipped.save(buffer, format="PNG")
    return buffer.getvalue()
