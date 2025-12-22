import base64
import json
import os
from datetime import datetime
from pathlib import Path

from boltons.strutils import slugify
from loguru import logger
from pick import pick
from rich.table import Table

from .config_manager import ConfigManager
from .utils import find_project_root, print


class DataManager:
    config: ConfigManager
    start_time: datetime
    timestamp_long: str
    timestamp: str
    datestamp: str
    chat_topic: str | None = None
    # for follow up conversations
    inside_tree: bool
    tree_root: Path
    tree_file_path: Path

    def __init__(self, config: ConfigManager | None = None):
        self.config: ConfigManager = config if config is not None else ConfigManager()
        self.start_time = datetime.now()
        # Note: timestamp format from config?
        self.timestamp_long: str = self.start_time.strftime("%Y-%m-%d_%H-%M-%S")
        self.timestamp: str = self.start_time.strftime("%y%m%d-%H%M%S")
        self.datestamp: str = self.start_time.strftime("%y%m%d")
        self.check_inside_tree()

    def create_new_base(self, base_name):
        """init local folder for conversations and usage"""
        # WARN: if base exists?
        base_path: Path = Path.cwd() / base_name
        base_path.mkdir()
        # move inside directory, needed for ConfigManager
        os.chdir(base_path)
        # create top_folder (.camp), flag for local environment
        Path(self.config.get_camp_name()).mkdir()
        # creates all new folders at re-init
        self.config = ConfigManager()
        # create empty default prompt
        Path(self.config.get_default_prompt_name()).touch()
        # update base list
        self.append_new_base_to_list(base_path)
        print("new base created!", style="green")

    def append_new_base_to_list(self, new_path: Path):
        """add new base path to file with all bases"""
        # TODO: check for double entries! altough should not exist
        with open(self.config.get_base_list_path(), "a") as base_list:
            base_list.write("\n")
            base_list.write(str(new_path))
        logger.info(f"{new_path} added to {self.config.get_base_list_path()}")

    def show_all_bases(self):
        """load base paths from file, check existance, print result"""
        file_path = self.config.get_base_list_path()
        if not file_path.is_file():
            logger.error(f"No file found at: {file_path}")
        else:
            table = Table(title="local bases")
            table.add_column("Status", justify="center")
            table.add_column("Base", style="cyan")
            with open(file_path, "r") as f:
                for line in f.readlines():
                    base_path = Path(line.strip())
                    status: str = "✅" if base_path.is_dir() else ""
                    table.add_row(status, str(base_path))
            print(table)

    def check_inside_tree(self) -> bool:
        """set tree_root if inside tree"""
        tree_file_name = self.config.get_tree_file_name()
        root: Path | None = find_project_root(tree_file_name)
        if root is None:
            return False
        else:
            self.inside_tree = True
            self.tree_root = root
            self.tree_file_path = root / tree_file_name
            return True

    def create_new_tree(self, tree_name: str):
        if not self.config.inside_base:
            print("must be inside base!")
            return
        tree_path = Path(tree_name)
        tree_path.mkdir()
        tree_file = tree_path / self.config.get_tree_file_name()
        with open(tree_file, "w") as f:
            f.write(json.dumps({}))
        (tree_path / self.config.get_default_prompt_name()).touch()

    def extend_tree(self, id, parent_id=None):
        # TODO: check type of id's, string?
        if not self.check_inside_tree():
            print("must be inside tree!")
            return
        with open(self.tree_file_path) as f:
            tree = json.load(f)
        # check double
        if id in tree:
            logger.error("Attempted to store same ID twice in tree!")
            raise ValueError("ID must be unique")
        # check parent
        if parent_id is not None and parent_id not in tree:
            logger.error("parent_id must be in tree")
            raise ValueError("Invalid parent_id")
        # WARN: fill prompt/anser path in tree
        prompt_path = ""
        answer_path = ""
        tree[id] = {
            "parent": parent_id,
            "prompt_path": prompt_path,
            "answer_path": answer_path,
        }
        with open(self.tree_file_path, "w") as f:
            f.write(json.dumps(tree))
        print(tree)

    def pick_role(self, pattern: str = "*") -> str:
        """show all elements at path location and pick one"""

        def format(e: Path) -> str:
            words = e.stem.split("-")
            return " ".join(w.capitalize() for w in words)

        # add global
        elements: list[Path] = [x for x in self.config.global_role_path.glob(pattern)]
        elements = sorted(elements)
        # add local if available
        elements += [Path("---")]
        if self.config.inside_base:
            elements += sorted(self.config.local_role_path.glob(pattern))
        title: str = "Choose a Role: "
        option, index = pick([format(e) for e in elements], title)
        print("Role will be set to:", end=" ")
        print(f" {option} ", style="bold white on green")
        print(elements[index])
        return option

    @staticmethod
    def pick_from_folder(path: Path, pattern: str = "*") -> str:
        """show all elements at path location and pick one"""

        elements: list = [e.stem for e in path.glob(pattern)]
        title: str = "Choose an element to be set:"
        option, _ = pick(elements, title)
        print(f"You chose {option}")
        return option

    def load_system_role(self, role: Path) -> str:
        if role is None:
            role = self.pick_pick_role()
        logger.info("role:", role, style="blue")
        with open(role) as f:
            text = f.read()
        return text

    def set_topic_name(self, prompt: str):
        """use prompt title as topic name"""
        firstline: str = prompt.split("\n")[0]
        self.chat_topic = slugify(firstline, delim="-")

    def get_topic_name(self, default_topic_name: str) -> str:
        """avoid error if topic not set"""
        if self.chat_topic is None:
            topic: str = default_topic_name
        else:
            topic: str = self.chat_topic
        return topic

    def get_full_response_file_path(self) -> Path:
        """save path global"""
        topic: str = self.get_topic_name("full-response")
        name = f"{self.timestamp}_{topic}.json"
        return self.config.full_response_path / name

    def get_global_usage_file_path(self, model) -> Path:
        """save path global"""
        name: str = self.get_usage_file_name_from_model(model)
        return self.config.global_usage_path / name

    def get_local_usage_file_path(self, model) -> Path:
        """save path local"""
        name: str = self.get_usage_file_name_from_model(model)
        return self.config.local_usage_path / name

    def get_usage_file_name_from_model(self, model) -> str:
        """encode model name in usage file name"""
        topic: str = self.get_topic_name("usage")
        return f"{self.timestamp}_{model.name}_{topic}.json"

    @staticmethod
    def get_model_name_from_usage_file_path(path: Path) -> str:
        """decode model name from usage file name"""
        return str(path).split("_")[2]

    def get_content_file_path(self, absolute=True) -> Path:
        topic = self.get_topic_name("content")
        """save path local"""
        # WARN: modify for tree folder!
        name = f"{topic}_answer_{self.timestamp}.md"
        path: Path = self.config.base_path / name if absolute else Path(name)
        return path

    def get_rotated_promp_path(self) -> Path:
        """save path local"""
        topic = self.get_topic_name("prompt")
        name = f"{topic}_prompt_{self.timestamp}.md"
        return self.config.base_path / name

    def get_base_promp_path(self) -> Path:
        """load and touch local"""
        return self.config.base_path / self.config.get_default_prompt_name()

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

    @staticmethod
    def encode_image(image_path: Path) -> str:
        """read image, transform to base64, return as string"""
        with open(image_path, "rb") as image_file:
            encoded_string = base64.b64encode(image_file.read()).decode("utf-8")
        # print("image encoded from:")
        # print(image_path, style="cyan")
        return encoded_string

    @staticmethod
    def decode_image(base64_string: str, output_path=None) -> None:
        """transform base64 string to an image and write"""
        if output_path is None:
            output_path = "got_this.png"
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
