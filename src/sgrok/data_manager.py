import base64
from pathlib import Path
from loguru import logger
from datetime import datetime
from enum import Enum
from pathlib import Path

from dotenv import load_dotenv
from rich.console import Console
import toml

from pick import pick
from .utils import print


load_dotenv()


class sRole(str, Enum):
    # REMOVE: useless class/enum sRole
    # HACK: role handeling
    # - base roles in:
    # - ~/.local/share/sgrok/{usage|system-role}
    # + local roles in local folder
    IMG = "image-creator.txt"
    M2E = "math-phd-engineer.txt"
    SSE = "structured-senior-engineer.txt"
    C2E = "cs-pro-engineer.txt"
    A = "cs-pro-.txt"
    MRP = "matlab-robotic-pro.txt"
    PC = "pythonic-coder.txt"

    # trick because of typer, cli arguments terrible
    def __init__(self, val):
        self.val = val

    # redefine the value return
    def file_name(self):
        return self.val

    # trick because of typer, cli arguments terrible
    @property
    def value(self):
        return self.name


class ConfigManager:
    # Q: where to load ConfigManager?
    # - initialize ConfigManager or not?
    # - singleton? how?
    # - create default config at install, how?
    # create paths by initialization?

    default_config_path: Path = Path(__file__).parent / "default-files/config.toml"
    # config values
    dot_env_path: Path
    main_config_path: Path
    local_config_path: Path
    # data storage
    default_role_path: Path
    default_usage_path: Path
    default_full_response_path: Path

    @classmethod
    def load_config(cls, config_path=None) -> dict:
        # TODO: separate default config loading and other loading
        if config_path is None:
            config_path = cls.default_config_path
        print("read config from: ", end=" ")
        print(config_path, style="green")
        with open(config_path, "r") as f:
            config = toml.load(f)
        logger.info(f"config loaded from: {config_path}")
        return config

    @staticmethod
    def write_config(config, config_path=None) -> None:
        if config_path is None:
            config_path = ConfigManager.config_path
        with open(config_path, "w") as f:
            toml.dump(config, f)
        print("config written to:")
        print(config_path, style="green")


class DataManager:
    # WARN: initialize DataManager or not?
    # TODO: merge all possible config from ConfigManager
    # use DataManager as API and to combine data concat paths
    # config: dict = ConfigManager.load_config()
    timestamp: str = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    # folders to load and store data:
    roles_path: Path = Path("system-role")
    # conversation
    conversation_root: Path = Path("conversations")
    # conversation_name: str = config["conversation"]["name"]  # ty:ignore
    # conversation: Path = conversation_root / conversation_name
    # # prompt
    # promt_name: str = "prompt.md"
    # promp_file_name: Path = conversation / promt_name
    # rotated_prompt: Path = conversation / f"{timestamp}_prompt.md"
    # # response
    # content_file_path: Path = conversation / f"{timestamp}_response.md"
    # # WARN: save response to proper path
    # full_respones_path: Path = conversation / f"{timestamp}_full_response.json"
    # # image
    # image_output_path: Path = conversation / f"{timestamp}_image.jpg"
    # # usage
    # usage_path: Path = Path("usage")

    # HACK: use function to find project root, absolute paths
    # - search from execution path, find local config

    def get_content_file_path(role: str):
        content_name: str = f"{DataManager.timestamp}_response_{role}.md"
        return DataManager.conversation / content_name

    def get_usage_name(model: str):
        return f"{DataManager.conversation_name}_{model}_{DataManager.timestamp}.txt"

    def get_usage_file_path(model: str):
        return DataManager.usage_path / DataManager.get_usage_name(model)

    @staticmethod
    def create_conversation(conversation_name):
        """
        create conversation folder with timestamp and empty prompt
        set the new conversation as default
        """
        # HACK: create folder for
        # - prompt-chain only?
        # - any prompt?
        # - mixed? when needed
        timestamp: str = datetime.now().strftime("%y%m%d")
        new_conversation: str = f"{timestamp}-{conversation_name}"
        # TODO: create_folder seperate
        folder: Path = DataManager.conversation_root / new_conversation
        if folder.exists():
            print("project folder already exists!", style="red")
            print(f"existing folder at: {folder}")
            return
        # Path(folder).mkdir(parents=True, exist_ok=True)
        Path(folder).mkdir(parents=True)
        prompt = folder / DataManager.promt_name
        prompt.touch()
        print("new project created!", style="green")
        print(f"created folder at: {folder}")
        print(f"created prompt at: {prompt}")
        DataManager.set_conversation(new_conversation)

    @staticmethod
    def set_conversation(conversation_name: str):
        # REMOVE: set conversation, check comment in cli.py
        DataManager.conversation_name = conversation_name
        DataManager.conversation = DataManager.conversation_root / conversation_name
        DataManager.config["conversation"]["name"] = conversation_name
        ConfigManager.write_config(DataManager.config)

    @staticmethod
    def pick_conversation() -> str:
        """
        Show all conversation to pick the new that will be set
        """
        # MOVE: adapt picker for new purpose
        # TODO: sort somehow, maybe remove timestamp for display?
        conversations = [c.stem for c in DataManager.conversation_root.glob("*")]
        title = "Choose a conversation that will be set:"
        # TODO: check pick, what can it do else?
        option, index = pick(conversations, title)
        print(f"You chose {option}")
        return option

    @staticmethod
    def read_system_role(role: sRole) -> str:
        # TODO: adapt to new setup
        role_file_name: Path = DataManager.roles_path / role.file_name()
        with open(role_file_name) as f:
            text = f.read()
        return text

    @staticmethod
    def read_prompt() -> str:
        # TODO: adapt to new setup
        promp_file_name: Path = DataManager.promp_file_name
        print("prompt path:", style="blue")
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
        # NOTE: check if needed, otherwise remove
        # # Remove data URI prefix if present
        # if base64_string.startswith("data:image"):
        #     base64_string = base64_string.split(",")[1]
        # Decode base64 string to bytes

        # REMOVE: just for debug
        print(base64_string)

        if output_path is None:
            output_path = DataManager.image_output_path
        print("write image to:")
        print(output_path, style="cyan")

        image_data = base64.b64decode(base64_string)
        # Write bytes to image file
        # FIX: error while saving...
        with open(output_path, "wb") as image_file:
            image_file.write(image_data)
        print("image decoded", style="green")
