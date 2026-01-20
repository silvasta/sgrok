import base64

from pathlib import Path
from .print import printer


def encode_image(image_path: Path) -> str:
    """read image, transform to base64, return as string"""
    with open(image_path, "rb") as image_file:
        encoded_string = base64.b64encode(image_file.read()).decode("utf-8")
    # print("image encoded from:")
    # print(image_path, style="cyan")
    return encoded_string


def decode_image(base64_string: str, output_path=None) -> None:
    """transform base64 string to an image and write"""
    if output_path is None:
        output_path = "got_this.png"
    print("write image to:")
    printer.cyan(output_path)
    # FIX: error while saving...
    # Remove data URI prefix if present
    # if base64_string.startswith("data:image"):
    #     base64_string = base64_string.split(",")[1]
    image_data = base64.b64decode(base64_string)
    # Write bytes to image file
    with open(output_path, "wb") as image_file:
        image_file.write(image_data)
    printer.green("image decoded")

    # FIX: image creation
    # - image/text combinatins
    # def create_image(self):
    #     self.response = self.client.image.sample(  # ty:ignore
    #         image_format="base64",
    #         model=Groks.G2_I.api_name(),
    #         prompt=DataManager.read_prompt(),
    #     )
    #   DataManager.decode_image(response.image)

    # REMOVE: after fixed image
    # def create_image(self):
    #     response = self.client.image.sample(
    #         image_format="base64",
    #         model=Groks.G2_I.api_name(),
    #         prompt=DataManager.read_prompt(),
    #     )
    #     output_path: Path = self.conversation / f"{self.timestamp}_response.png"
    #     DataManager.decode_image(response.image, output_path)
