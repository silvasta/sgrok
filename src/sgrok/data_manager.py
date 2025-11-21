import base64
from datetime import datetime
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
    timestamp_long: str = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    timestamp: str = datetime.now().strftime("%y%m%d_%H%M%S")
    datestamp: str = datetime.now().strftime("%y%m%d")
    # conversation
    base_path = Path.cwd()
    promt_name: str = "prompt.md"
    local_usage_path: Path = Path("usage")  # NOTE: hide? .usage
    chat_topic: str | None = None

    def __init__(self, config=None):
        self.config: ConfigManager = config if config is not None else ConfigManager()

    @classmethod
    def create_new_base(cls, base_name):
        """init local folder for conversations and usage"""
        folder = cls.base_path / base_name
        folder.mkdir()
        prompt = folder / cls.promt_name
        prompt.touch()
        (folder / cls.local_usage_path).mkdir()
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

    def load_system_role(self, role: Path | str) -> str:
        # TODO: role selection
        # - pick from {global|local folder}, cli arg?
        # - leave empty
        # - how to add as argument? total paths??
        # - file type handling
        if role is None:
            role = self.pick_from_folder(self.config.role_path)
            role = f"{role}.txt"
        logger.info("role:", role, style="blue")
        role_file_name: Path = self.config.role_path / role
        with open(role_file_name) as f:
            text = f.read()
        return text

    def set_topic_name(self, prompt: str):
        """use prompt title as topic name"""
        firstline: str = prompt.split("\n")[0].strip(" #")
        firstline = firstline.replace(" ", "-")
        self.chat_topic = firstline

    def get_topic_name(self, default_topic_name: str) -> str:
        """avoid error if topic not set"""
        if self.chat_topic is None:
            topic: str = default_topic_name
        else:
            topic: str = self.chat_topic
        return topic

    def get_full_response_file_path(self) -> Path:
        """save path global"""
        topic = self.get_topic_name("full-response")
        # WARN: json for full response, not impleneted!
        name = f"{self.timestamp}_{topic}.json"
        return self.config.full_response_path / name

    def get_global_usage_file_path(self, model) -> Path:
        """save path global"""
        topic = self.get_topic_name("usage")
        # WARN: json for usage, not impleneted!
        name = f"{self.timestamp}_{model}_{topic}.json"
        return self.config.usage_path / name

    def get_local_usage_file_path(self, model) -> Path:
        """save path local"""
        topic = self.get_topic_name("usage")
        # WARN: json for usage, not impleneted!
        name = f"{self.timestamp}_{model}_{topic}.json"
        return self.local_usage_path / name

    def get_content_file_path(self) -> Path:
        topic = self.get_topic_name("content")
        """save path local"""
        name = f"{topic}_answer_{self.timestamp}.md"
        return self.base_path / name

    def get_rotated_promp_path(self) -> Path:
        """save path local"""
        topic = self.get_topic_name("prompt")
        name = f"{topic}_prompt_{self.timestamp}.md"
        return self.base_path / name

    def get_base_promp_path(self) -> Path:
        """load and touch local"""
        return self.base_path / self.promt_name

    def load_prompt(self) -> str:
        prompt_path = self.get_base_promp_path()
        with open(prompt_path) as f:
            prompt = f.read()
        self.set_topic_name(prompt)
        print("prompt:", style="blue")
        print(prompt)
        print("prompt path:", style="blue", end=" ")
        print(prompt_path)
        return prompt

    def rotate_prompt(self):
        prompt = self.get_base_promp_path()
        move_path = self.get_rotated_promp_path()
        prompt.rename(move_path)
        prompt.touch()

    def process_response(self, response, model):
        # NOTE: maybe collector function here (reduced) in sGrok
        print("results written to:", style="cyan")
        # content
        content_file_path = self.get_content_file_path()
        with open(content_file_path, "w") as f:
            f.write(response.content)
        print(content_file_path)
        # usage
        for usage_file_path in [
            self.get_local_usage_file_path(model),
            self.get_global_usage_file_path(model),
        ]:
            with open(usage_file_path, "w") as f:
                f.write(str(response.usage))
            print(usage_file_path)

        full_respones_path = self.get_full_response_file_path()
        with open(full_respones_path, "w") as f:
            # WARN: needs some conversion
            f.write(str(response))
        print(full_respones_path)

    @staticmethod
    def encode_image(image_path: Path) -> str:
        """read image, transform to base64, return as string"""
        with open(image_path, "rb") as image_file:
            encoded_string = base64.b64encode(image_file.read()).decode("utf-8")
        print("image encoded from:")
        print(image_path, style="cyan")
        return encoded_string

    @staticmethod
    def decode_image(base64_string: str, output_path=None) -> None:
        """transform base64 string to an image and write"""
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
