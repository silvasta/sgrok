from sgrok.utils.path import PathGuard
from sgrok.utils.image import load_image_and_encode
from datetime import datetime
from pathlib import Path
from typing import Any

from boltons.strutils import slugify
from loguru import logger
from pydantic import BaseModel, Field
from rich.table import Table

from ..utils.config import ConfigManager
from ..utils.pick import pick_role
from ..utils.print import printer


class DataManager:
    """Handles data of {1 or multiple} {task|model}{s} and file system"""

    chat_topic: str | None = None
    config: ConfigManager  # loaded at init
    forest: "Forest"  # loaded before model preparation

    def __init__(self, config: ConfigManager | None = None):
        self.config: ConfigManager = config or ConfigManager()
        logger.info("DataManager setup completed")

    def __getattr__(self, name: str) -> Any:
        config = self.config
        logger.debug(f"getattr with config and {name=}")

        if config and hasattr(config, name):
            return getattr(config, name)

        raise AttributeError(f"'{self.__class__.__name__}' has no attribute '{name}'")

    def create_new_base(
        self,
        base_name: str | None = None,
        prompt_name: str | None = None,
        camp_name: str | None = None,
    ):
        """Setup local folder for conversations, loops and trees"""
        logger.info("Creating new base")

        # NOTE: avoiding creating base in base?

        base_name: str = base_name or self.base_name
        base_path: Path = PathGuard.dir(Path.cwd() / base_name)

        camp_name: str = camp_name or self.camp_name
        # NOTE: so far not in usage, future use:
        # - usage? No! now included in tree
        # - local config and roles? probably yes
        # -> so still create altough empty
        camp_path: Path = PathGuard.dir(base_path / camp_name)

        prompt: Path = base_path / self.default_prompt_name
        prompt.touch()

        printer.success("Paths and files reads, creating Forest now")
        self.forest = Forest(tree_file_path=base_path / self.tree_file_name)
        self.forest.save_state()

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

    def show_forest(self):
        """Show tree in current directory or above"""
        forest = self.load_forest()
        if forest is not None:
            print(forest)
            # printer.tree(forest)
            # TEST: as soon as some data here
            printer.forest(forest)

    def load_forest(self) -> "Forest" | None:
        """Load tree in current directory or above"""
        if not self.inside_tree:
            logger.error(f"No forest or tree to show at: {Path.cwd()}")
            return None
        else:
            logger.info(f"Loading tree from: {self.tree_file_path}")
            return Forest.load_state(self.tree_file_path)

    def prepare_data_for_model(
        self,
        # HACK: use model here,
        # assign them id and personal data package,
        # forest global, prompt/image  can differ
        images: list[Path] | None = None,
        pick_image: bool = False,
    ):
        """Show tree in current directory or above"""
        if forest := self.load_forest() is None:
            # tree is 100% needed for data loading
            raise FileNotFoundError("Not inside base or missing master tree file")
        else:
            self.forest: Forest = forest
        if images is not None:
            self.load_input_images(images)

    def load_input_images(self, images: list[Path]):
        input_images: list[str] = []
        for path in images:
            if image := load_image_and_encode(path):
                self.input_images.append(image)  # WARN: can fail for multiple model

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

    # # REMOVE: after fixed image
    #
    # def create_image(self):
    #     response = self.client.image.sample(
    #         image_format="base64",
    #         model=Groks.G2_I.api_name(),
    #          prompt=DataManager.read_prompt(),
    #     )


class Tree(BaseModel):
    """Tree with id and file data for 1 nested folder"""

    id: str  # unique response id
    created_at: datetime
    # model:
    prompt_path: Path
    answer_path: Path | None
    # family tree
    ancestor: str = ""  # id, default "" for top folder (multiple roots possible)
    descendant: str = ""  # id, somehow redundat, indicator for top file in subfolder


class Forest(BaseModel):
    """Top folder file with data of all trees and subtrees"""

    tree_file_path: Path  # the master tree file (stands and falls with the base)
    created_at: datetime = Field(default_factory=datetime.now)
    last_updated: datetime | None = None
    # the family tree of roots of trees in forest
    trees: dict[str, Tree] = Field(default_factory=dict)

    def save_state(self):
        """Save everything to json"""
        self.last_updated: datetime = datetime.now()
        self.tree_file_path.write_text(
            self.model_dump_json(indent=4, by_alias=True),
        )
        logger.info(f"Forest saved with {len(self.trees)} Trees")

    @classmethod
    def load_state(cls, tree_file_path: Path) -> "Forest":
        """Reconstruct the Trees and build the Forest"""
        logger.info("Load Forest from json")

        if not tree_file_path.exists():
            logger.error("No tree file at given path!")
            raise AttributeError(f"Invalid {tree_file_path=}")

        forest: "Forest" = cls.model_validate_json(tree_file_path.read_text())
        logger.info(f"Loaded {len(forest.trees)=} Trees to Forest")

        return forest
