from typing import Any
import json
from pathlib import Path

from pydantic import BaseModel, Field, PrivateAttr, computed_field
from boltons.strutils import slugify
from loguru import logger
from rich.table import Table

from ..utils.config import ConfigManager
from ..utils.print import printer
from ..utils.pick import pick_role


class DataManager:
    """Handles data of {1 or multiple} {task|model}{s} and file system"""

    chat_topic: str | None = None
    config: ConfigManager

    def __init__(self, config: ConfigManager | None = None):
        self.ConfigManager = config or ConfigManager()

    def __getattr__(self, name: str) -> Any:
        if hasattr(self, name):
            logger.error("DOUBLED CONFIG DEFINITION")  # REMOVE: after check
        if hasattr(self.config, name):
            return getattr(self.config, name)
        raise AttributeError(f"{self.__class__.__name__} has no attribute {name}")

    def create_new_base(
        self,
        base_name: str | None = None,
        prompt_name: str | None = None,
        camp_name: str | None = None,
    ):
        """Setup local folder for conversations, loops and trees"""

        base_name: str = base_name or self.base_name
        base_path: Path = self.ensure_dir(Path.cwd() / base_name)

        camp_name: str = camp_name or self.camp_name
        camp_path: Path = self.ensure_dir(base_path / camp_name)

        prompt: Path = base_path / self.default_prompt_name
        prompt.touch()

        printer.success(f"New base created! {base_path=}")
        self.append_new_base_to_list(camp_path)

    def append_new_base_to_list(self, camp_path: Path):
        """Log base- and camp name, so far to regular log file"""
        # TODO: extract from log file or build data structure for bases
        logger.info(f"{self.new_base_tag}: {camp_path}")

    def show_all_bases(self):
        """load base paths from file, check existance, print result"""
        file_path: Path = self.log_file_path

        if not file_path.is_file():
            logger.error(f"No file found at: {file_path}")
            printer.fail("Base List file is missing...")
        else:
            table = Table(title="Distributed Bases")
            table.add_column("Status", justify="center")
            table.add_column("Base", style="cyan")
            with open(file_path, "r") as f:
                tag: str = self.new_base_tag
                # TEST: extract from log file
                while line := f.readline():
                    if tag in line:
                        split = line.split(tag)
                        print(split)
                    # base_path = Path(line.strip())
                    # status: str = "✅" if base_path.is_dir() else ""
                    # table.add_row(status, str(base_path))
            print(table)

    def create_new_tree(self, tree_name: str):
        # IMPORTANT: tree
        if not self.in_base:
            printer.fail("Attempt to create tree outside base")
            return
        tree_path = Path(tree_name)
        tree_path.mkdir()
        tree_file = tree_path / self.get_tree_file_name()
        with open(tree_file, "w") as f:
            f.write(json.dumps({}))
        (tree_path / self.get_default_prompt_name()).touch()

    def extend_tree(self, id, parent_id=None):
        # IMPORTANT: tree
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

    def load_system_role(self, role_path: Path | None = None) -> str:
        role_path: Path = role_path or pick_role(path=self.role_dir)
        with open(file=role_path) as f:
            text: str = f.read()
        return text

    def topic_name_from_prompt(self, prompt: str):
        """For new prompt, first line is topic,
        this name gets folder name for subsplit-prompts"""
        # NOTE: check that this goes further to config<-|->tree
        firstline: str = prompt.split("\n")[0]
        self.topic: str = slugify(firstline, delim="-")

    def load_prompt(self):
        pass

    def rotate_prompt(self):
        pass


class Tree(BaseModel):
    """Tree with id and file data for 1 nested folder"""

    id: str  # unique response id
    prompt_path: Path
    answer_path: Path | None
    root: str
    leave: str

    @computed_field
    @property
    def topic(self) -> str:
        "name of top folder in tree"
        # TODO: some checks if that coincides with data in DataManager
        return self.prompt_path.parent.name


class Forrest(BaseModel):
    """Top folder file with data of all trees and subtrees"""

    trees: dict[str, Tree]  # ·[id,Tree]
    tree_file_path: Path

    @computed_field
    @property
    def topic(self) -> str:
        "name of top folder in tree"
        # TODO: some checks if that coincides with data in DataManager
        return self.tree_file_path.parent.name
