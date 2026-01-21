import base64
from pathlib import Path

from loguru import logger


# WARNING: rename all Methods, something with base64


def load_image_and_encode(input_image_path: Path) -> str | None:
    """Load image, transform to base64, return as string"""
    # TEST: Encode
    try:
        if not input_image_path.exists():
            raise FileNotFoundError(f"Missing file:{input_image_path=}")
        return encode_image(input_image_path)
    except Exception as e:
        logger.error("Problems with encoding image!")
        logger.error(e)
        return None


def encode_image(image_path: Path) -> str:
    with open(image_path, "rb") as image_file:
        encoded_string = base64.b64encode(image_file.read()).decode("utf-8")
    logger.info(f"image decoded: {image_path.name}")
    return encoded_string


def decode_image_and_write(base64_string: str, input_image: Path) -> bool:
    """Check base64 string image, send to write or skip"""
    # FIX: ensure clean input image,
    try:
        if not input_image.exists():
            raise FileNotFoundError(f"Missing file:{input_image=}")
        image_data = base64.b64decode(base64_string)
        decode_image(image_data, input_image)
        return True
    except Exception as e:
        logger.error("Problems with decoding image!")
        logger.error(e)
        return False


def decode_image(image, image_path: Path) -> None:
    """Write base64 string to file"""
    # FIX: error while saving from response, worked local ...
    with open(image_path, "wb") as image_file:
        image_file.write(image)
    logger.info(f"image decoded: {image_path.name}")
