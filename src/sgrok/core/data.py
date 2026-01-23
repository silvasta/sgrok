from ast import For
from pathlib import Path
from typing import Any

from boltons.strutils import slugify
from loguru import logger
from rich.table import Table

from sgrok.utils.image import load_image_and_encode
from sgrok.utils.path import PathGuard

from ..utils.config import ConfigManager
from ..utils.pick import pick_role
from ..utils.print import printer
from .forest import Forest, Tree


class DataManager:
    """Handles data of {1 or multiple} {task|model}{s} and file system"""

    chat_topic: str | None = None
    config: ConfigManager  # loaded at init
    forest: Forest  # loaded before model preparation
    prompt: str
    input_images: list[Any] = []  # str for base64 but what else?

    def __init__(self, config: ConfigManager | None = None):
        self.config: ConfigManager = config or ConfigManager()
        logger.info("DataManager setup completed")

    def create_new_base(
        self,
        base_name: str | None = None,
        prompt_name: str | None = None,
        camp_name: str | None = None,
    ):
        """Setup local folder for conversations, loops and trees"""
        logger.info("Creating new base")

        # NOTE: avoiding creating base in base?

        base_name: str = base_name or self.config.base_name
        base_path: Path = PathGuard.dir(Path.cwd() / base_name)

        camp_name: str = camp_name or self.config.camp_name
        # NOTE: so far not in usage, future use:
        # - usage? No! now included in tree
        # - local config and roles? probably yes
        # -> so still create altough empty
        camp_path: Path = PathGuard.dir(base_path / camp_name)

        prompt: Path = base_path / self.config.default_prompt_name
        prompt.touch()

        printer.success("Paths and files reads, creating Forest now")
        forest = Forest(tree_file_path=base_path / self.config.forest_file_name)
        forest.save_state()

        printer.success(f"New base created! {base_path=}")
        self.append_new_base_to_list(camp_path)

    def append_new_base_to_list(self, camp_path: Path):
        """Log base- and camp name, so far to regular log file"""
        logger.info(f"{self.config.new_base_tag}: {camp_path}")

    # NOTE: base list, process log file or save different

    def show_all_bases(self):
        """load base paths from file, check existance, print result"""
        file_path: Path = self.config.log_file_path

        if not file_path.is_file():
            logger.error(f"No file found at: {file_path}")
            printer.fail("Base List file is missing...")
        else:
            table = Table(title="Distributed Bases")
            table.add_column("Status", justify="center")
            table.add_column("Base", style="cyan")
            with open(file_path, "r") as f:
                tag: str = self.config.new_base_tag
                while line := f.readline():
                    if tag in line:
                        raw_path: str = line.split(f"{tag}:")[-1].strip()
                        base_path = Path(raw_path)
                        status: str = "✅" if base_path.is_dir() else ""
                        table.add_row(status, str(base_path))
            printer.print(table)

    def show_forest(self):
        """Show tree in current directory or above"""
        # TEST: as soon as some data here
        self.load_forest()
        print(self.forest)
        printer.forest(self.forest)

    def load_forest(self):
        """Load forest to class atribute If inside tree environment"""
        if self.config.forest_file is None:
            logger.error(f"No forest or tree to show at: {Path.cwd()}")
            raise FileNotFoundError("Not in forest environment, no tree around!")
        else:
            logger.info(f"Loading tree from: {self.config.forest_file}")
            # HACK: use contextmanager somehow
            self.forest: Forest = Forest.load_state(self.config.forest_file)

    def load_prompt(self):
        """Load from cwd for CLI"""
        input_prompt_path: Path = Path.cwd() / self.config.default_prompt_name
        self.prompt: str = input_prompt_path.read_text()
        firstline: str = self.prompt.split("\n")[0]
        self.topic: str = slugify(firstline, delim="-")

    def load_forest_and_prompt(self):
        """Load together for CLI"""
        self.load_forest()  # NOTE: let it crash softer...
        self.load_prompt()

    def prepare_images(self, images: list[Path]):
        """Assume forest and prompt loaded, extend data with image,..."""
        for image in images:
            self.load_input_image(image)
        if len(images) > 0:
            logger.info(f"Use {len(self.input_images)} out of {len(images)} images")

    def load_input_image(self, image_path: Path):
        if image := load_image_and_encode(image_path):
            self.input_images.append(image)
        else:
            logger.debug(f"failed to load for: {image_path}")

    def load_system_role(self, role_path: Path | None = None) -> str:
        # TODO: system role appending (maybe only for grok)
        role_path: Path = role_path or pick_role(path=self.config.role_dir)
        with open(file=role_path) as f:
            text: str = f.read()
        return text

    def rotate_prompt(self):
        pass
