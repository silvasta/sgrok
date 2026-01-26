from pathlib import Path
from typing import Literal

from boltons.strutils import slugify
from loguru import logger
from rich.table import Table

from ..utils.config import ConfigManager
from ..utils.image import load_b64_and_encode, load_bytes_image
from ..utils.path import PathGuard
from ..utils.pick import pick_role
from ..utils.print import printer
from .forest import Forest, Tree
from .models import Models


class DataManager:
    """Handles data of {1 or multiple} {task|model}{s} and file system"""

    chat_topic: str | None = None
    config: ConfigManager  # loaded at init
    forest: Forest  # loaded before model preparation
    prompt: str  # readed once for all models
    topic: str  # calculated from prompt

    answer_paths: list[Path] = []  # storage for final display

    input_image_paths: list[Path] = []  # path to regular image files
    base64_images: list[str] = []  # base64 strings of images used for Grok
    bytes_images: list[bytes] = []  # base64 strings of images used for Grok

    input_file_paths: list[Path] = []
    xai_files: list[str] = []  # file ids of already uploaded files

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

        # NOTE: avoid creating base in base?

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

    def show_forest(self, mode: Literal["as_tree", "json"]):
        """Save load forest, print as tree or json file"""
        try:
            self.load_forest()
        except Exception as e:
            printer.title("There is no forest around...\nnot even a tree")
            logger.error(e)
        match mode:
            case "as_tree":
                printer.forest(self.forest)
            case "json":
                printer.print(self.forest)

    def load_forest(self):
        """Load forest to class atribute If inside tree environment"""
        if self.config.forest_file is None:
            logger.error(f"No forest or tree to show at: {Path.cwd()}")
            raise FileNotFoundError("Not in forest environment, no tree around!")
        else:
            logger.info(f"Loading tree from: {self.config.forest_file}")
            # HACK: use somehow contextmanager
            self.forest: Forest = Forest.load_state(self.config.forest_file)
            self.local_root_tree: Tree | None = self.forest.find_local_root_tree()

    def tree(self, sprout_path: Path):
        """Create new sprout, transform local tree into root of new subfolder"""

        sprout: Tree | None = self.forest.find_tree_by_path(sprout_path)

        if sprout is None:
            logger.error(f"No tree_stem match for {sprout_path=}")
            printer.fail("No tree found as sprout... ")
            return
        printer.success("Found local tree")

        sprout_root = Path(sprout.tree_stem)
        PathGuard.dir(sprout_root)

        prompt: Path = sprout_root / self.config.default_prompt_name
        prompt.touch()

        PathGuard.rotate(
            sprout_path,
            sprout_root / sprout_path.name,
            reset=False,
        )  # NOTE: no changes at Tree object itself, only file system location changed

    def load_prompt(self, input_prompt_path=None):
        """Load from cwd for CLI"""
        self.input_prompt_path: Path = (
            input_prompt_path or Path.cwd() / self.config.default_prompt_name
        )
        self.prompt: str = self.input_prompt_path.read_text()
        firstline: str = self.prompt.split("\n")[0]
        self.topic: str = slugify(firstline, delim="-")

    def prepare_images(self, images: list[Path]):
        """Assume forest and prompt loaded, extend data with image,..."""
        for image in images:
            if not image.is_file():
                logger.warning(f"Invalid image path: {image}")
                continue
            self.load_input_image(image)
        # if len(images) > 0:
        #     logger.info(f"Use {len(self.input_images)} out of {len(images)} images")

    def load_input_image(self, image_path: Path) -> None:
        """So far, encoding image to base64 string"""

        # b64 string images loading for grok
        if image := load_b64_and_encode(image_path):
            self.base64_images.append(image)
        else:
            logger.warning(f"Base 64 image loading failed: {image_path}")

        # bytes image loading for gemini
        if image := load_bytes_image(image_path):
            self.bytes_images.append(image)
        else:
            logger.warning(f"Bytes image loading failed: {image_path}")

        self.input_image_paths.append(image_path)

    def load_system_role(
        self, role_path: Path | None = None, role_text: str | None = None
    ) -> None:
        """Role text overrides paths if provided"""
        if role_text is None:
            self.role_path: Path = role_path or pick_role(path=self.config.role_dir)
            self.system_role: str = self.role_path.read_text()
        else:
            self.system_role: str = role_text

    def get_previous_id(self, model: Models) -> str | None:
        """Return previous ID only for same class of Models"""
        if self.local_root_tree is None:
            return None

        previous_model: str = self.local_root_tree.model

        if previous_model == model.unique:
            logger.debug(f"Match!{previous_model=} == {model=}")
            return self.local_root_tree.id
        else:
            logger.debug(f"No match!{previous_model=} != {model=}")
            return None

    def process_response(
        self,
        id: str,
        model: Models,
        usage: dict[str, int],
        content: str,
        full_response: str,
        topic: str | None = None,
    ):
        topic: str = topic or self.topic

        stem: str = self.config.tree_stem(
            topic=topic,
            characteristic=model.unique,
        )

        full_response_path: Path = self.write_full_response(full_response, stem)
        logger.debug(f"Full response written to: {full_response_path=}")

        answer_path: Path = self.write_content(content, stem=stem)
        logger.debug(f"Content written to: {answer_path=}")
        self.answer_paths.append(answer_path)

        printer.md("Content written to:", H=3, style="write")
        printer.print(answer_path.name)

        save_content = None
        save_content_path = None

        if self.local_root_tree is None:  # root folder
            previous_id: str = ""
        else:
            previous_id: str = self.local_root_tree.id

        logger.debug(self.forest.trees)
        self.forest.trees[id] = Tree(
            id=id,
            model=model.unique,
            tree_stem=stem,
            content=save_content,
            content_path=save_content_path,
            usage=usage,
            full_response_path=full_response_path,
            ancestor=previous_id,
        )
        logger.info(f"Added new tree {id=}")
        self.forest.save_state()
        logger.debug(self.forest.trees)

    def write_full_response(self, response: str, stem: str) -> Path:
        full_response_path: Path = self.config.full_response_path(stem=stem)
        full_response_path.write_text(response)
        return full_response_path

    def write_content(self, content: str, stem: str) -> Path:
        answer_path: Path = PathGuard.unique(self.config.answer_file_path(stem=stem))
        answer_path.write_text(content)
        return answer_path

    def rotate_prompt(self):
        new_prompt_path: Path = self.config.prompt_file_path(topic=self.topic)
        PathGuard.rotate(
            source=self.input_prompt_path, target=new_prompt_path, reset=True
        )

    def process_files(self):
        logger.info("Writing forest")
        self.forest.save_state()
        self.rotate_prompt()
        logger.debug("New prompt created")
        printer.title("Answer Paths", style="warning")
        for path in self.answer_paths:
            printer.print(Path(path.name), style="warning")
