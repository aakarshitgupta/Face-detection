import base64
import binascii
from io import BytesIO

from PIL import Image


class FrameDecodeError(ValueError):
    pass


def decode_image_data(image_data: str, max_bytes: int) -> Image.Image:
    if "," in image_data:
        header, encoded = image_data.split(",", 1)
        if not header.startswith("data:image/"):
            raise FrameDecodeError("image must be a data:image URL")
    else:
        encoded = image_data

    try:
        raw = base64.b64decode(encoded, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise FrameDecodeError("image is not valid base64") from exc

    if len(raw) > max_bytes:
        raise FrameDecodeError("image exceeds maximum frame size")

    try:
        image = Image.open(BytesIO(raw))
        image.load()
    except OSError as exc:
        raise FrameDecodeError("image bytes are not a supported image") from exc

    return image.convert("RGB")


def encode_jpeg_data_url(image: Image.Image, quality: int = 80) -> str:
    output = BytesIO()
    image.save(output, format="JPEG", quality=quality, optimize=True)
    encoded = base64.b64encode(output.getvalue()).decode("ascii")
    return f"data:image/jpeg;base64,{encoded}"

