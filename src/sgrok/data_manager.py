import base64
from datetime import datetime
from enum import Enum
from pathlib import Path

from loguru import logger
from pick import pick

from .config_manager import ConfigManager
from .utils import print


# TODO: role handeling
# - base roles in:
# - ~/.local/share/sgrok/{usage|system-role}
# + local roles in local folder


class DataManager:
    config: ConfigManager

    # NOTE: datetime, default name handling
    # - timestamp style from config?
    # - GLOBAL time?? for LOOP
    timestamp: str = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    datestamp: str = datetime.now().strftime("%y%m%d")
    # conversation
    base_path = Path.cwd()
    promt_name: str = "prompt.md"

    def __init__(self, config=None):
        self.config: ConfigManager = config if config is not None else ConfigManager()

    @classmethod
    def create_new_base(cls, base_name):
        """init local folder for conversations and usage"""
        folder = cls.base_path / base_name
        folder.mkdir()
        prompt = folder / cls.promt_name
        prompt.touch()
        # TODO: things for local folder
        # - logging
        # - usage
        # - and more...
        print("new base created!", style="green")

    @classmethod
    def create_new_chat(cls, name: str):
        """setup folder for dialog"""
        # NOTE: like rotate  prompt?
        prompt = Path(cls.promt_name)
        prompt.touch()

    @staticmethod
    def pick_from_folder(path: Path, pattern: str = "*") -> str:
        """
        Show all elements in to pick the new that will be set
        """
        elements: list = [e.stem for e in path.glob(pattern)]
        # NOTE: modify picker title
        title: str = "Choose a conversation that will be set:"
        option, _ = pick(elements, title)
        print(f"You chose {option}")
        return option

    def read_system_role(self, role: Path | str) -> str:
        role_file_name: Path = self.config.role_path / role
        with open(role_file_name) as f:
            text = f.read()
        return text

    def read_prompt(self) -> str:
        promp_file_name: Path = self.base_path / self.promt_name
        print("prompt path:", style="blue", end=" ")
        print(promp_file_name)
        with open(promp_file_name) as f:
            text = f.read()
        return text

    @staticmethod
    def encode_image(image_path: Path) -> str:
        """
        read image, transform to base64, return as string
        """
        with open(image_path, "rb") as image_file:
            encoded_string = base64.b64encode(image_file.read()).decode("utf-8")
        print("image encoded from:")
        print(image_path, style="cyan")
        return encoded_string

    @staticmethod
    def decode_image(base64_string: str, output_path=None) -> None:
        """
        transform base64 string to an image and write
        """
        if output_path is None:
            output_path = DataManager.image_output_path
        print("write image to:")
        print(output_path, style="cyan")
        # FIX: error while saving...
        # Remove data URI prefix if present
        # if base64_string.startswith("data:image"):
        #     base64_string = base64_string.split(",")[1]
        image_data = base64.b64decode(base64_string)
        # Write bytes to image file
        with open(output_path, "wb") as image_file:
            image_file.write(image_data)
        print("image decoded", style="green")
