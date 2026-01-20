import os
from datetime import date
from pathlib import Path
from types import SimpleNamespace
from typing import Literal

from dotenv import load_dotenv
from loguru import logger

from .path import (
    PathGuard,
    find_project_root,
    pyproject_log_section,
    recursive_root,
)

# NOTE: move to? constants.py?
xdg_data_home = Path(os.getenv("XDG_DATA_HOME", os.path.expanduser("~/.local/share")))
xdg_state_home = Path(os.getenv("XDG_STATE_HOME", os.path.expanduser("~/.local/state")))
xdg_config_home = Path(os.getenv("XDG_CONFIG_HOME", os.path.expanduser("~/.config")))


class ConfigManager:
    """Provides information to connect project- and filesystem data"""

    project_root: Path = find_project_root()
    new_base_tag: str = "NEW BASE"

    def __init__(self, home: Literal["local", "global"] = "local"):
        self.home: Literal["local", "global"] = home
        load_dotenv(self.dotenv_path)
        logger.info("ConfigManager setup completed")

    @property
    @PathGuard.dir
    def data_dir(self) -> Path:
        return self.project_root / "data"

    @property
    @PathGuard.dir
    def config_home(self) -> Path:
        if self.home == "local":
            home: Path = self.data_dir / "share"
        elif self.home == "global":
            home: Path = xdg_config_home
        return home

    @property
    @PathGuard.file(
        default_content="# Fill at least 1, delete others\nXAI_API_KEY=\nGEMINI_API_KEY="
    )
    def dotenv_path(self) -> Path:
        return xdg_config_home / "sgrok/.env"

    @property
    @PathGuard.dir
    def data_home(self) -> Path:
        if self.home == "local":
            home: Path = self.data_dir / "share"
        elif self.home == "global":
            home: Path = xdg_data_home
        return home

    @property
    @PathGuard.dir
    def state_home(self) -> Path:
        if self.home == "local":
            home: Path = self.data_dir / "share"
        elif self.home == "global":
            home: Path = xdg_state_home
        return home

    @property
    def base_name(self) -> str:
        return "base"

    @property
    def in_base(self) -> bool:
        result: Path | None = recursive_root(Path.cwd(), self.camp_name)
        if result is None:
            return False
        else:
            self.base_path: Path = result
            return True

    @property
    def camp_name(self) -> str:
        return ".camp"

    @property
    def tree_file_name(self) -> str:
        return ".tree.json"

    @property
    def default_prompt_name(self) -> str:
        return "prompt.md"

    @property
    def days_count(self):
        return str((date.today() - date(2000, 1, 1)).days)

    # no property as to many values are dynamic
    def tree_stem(
        self, type: Literal["", "prompt", "answer"] = "", model: str = "", topic=""
    ) -> str:
        return "_".join(
            [
                name_part  # WARN: assert topic name is slugified
                for name_part in [self.days_count, type, model, topic]
                if name_part != ""
            ]
        )

    @property
    def prompt_file_path(self, suffix=".md") -> Path:
        return self.full_response_dir / self.tree_stem("prompt") / suffix

    @property
    def answer_file_path(self, suffix=".md") -> Path:
        return self.full_response_dir / self.tree_stem("answer") / suffix

    @property
    @PathGuard.dir
    def full_response_dir(self) -> Path:
        return self.data_home / "full_respone"

    @property
    def full_response_file_path(self, suffix=".txt") -> Path:
        # WARN: stem could be shit
        return self.full_response_dir / self.tree_stem() / suffix

    @property
    def usage_file_path(self) -> Path:
        """save path local"""  # WARN: stem could be shit
        return self.data_home / self.tree_stem() / ".json"

    @property
    @PathGuard.dir
    def role_dir(self) -> Path:
        return self.data_home / "roles"

    @property
    @PathGuard.dir
    def log_dir(self):
        return self.project_root / "logs"

    @property
    @PathGuard.file(raise_error=False, default_content="")
    def log_file_path(self):
        log_config: SimpleNamespace = pyproject_log_section()
        return self.log_dir / log_config.file_name

    @staticmethod
    def from_env(key: str):
        return os.getenv(key=key)

    @property
    # TODO: renaiming and refactoring
    def inside_tree(self) -> bool:
        """set tree_root if inside tree"""
        root: Path | None = find_project_root(self.tree_file_name)
        if root is None:
            return False
        else:
            self.tree_root: Path = root
            self.tree_file_path: Path = root / self.tree_file_name
            return True

    def load_config(self):
        pass
