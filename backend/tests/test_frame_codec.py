from io import BytesIO

import pytest
from PIL import Image

from app.frame_codec import FrameDecodeError, decode_image_data, encode_jpeg_data_url


def test_decode_and_encode_image_data_url_round_trip() -> None:
    image = Image.new("RGB", (8, 8), "white")
    data_url = encode_jpeg_data_url(image)

    decoded = decode_image_data(data_url, max_bytes=100_000)

    assert decoded.size == (8, 8)
    assert decoded.mode == "RGB"


def test_decode_rejects_non_image_data_url() -> None:
    with pytest.raises(FrameDecodeError):
        decode_image_data("data:text/plain;base64,SGVsbG8=", max_bytes=100_000)


def test_decode_rejects_oversized_payload() -> None:
    image = Image.new("RGB", (64, 64), "white")
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    import base64

    payload = "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode("ascii")

    with pytest.raises(FrameDecodeError):
        decode_image_data(payload, max_bytes=10)

