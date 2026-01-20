import os
from datetime import date
from pathlib import Path
from types import SimpleNamespace
from typing import Literal

from dotenv import load_dotenv
from loguru import logger

from ..utils.path import pyproject_log_section
from .path import (
    find_project_root,
    recursive_root,
    xdg_config_home,
    xdg_data_home,
    xdg_state_home,
)


class ConfigManager:
    """Provides information to connect project- and filesystem data"""

    project_root: Path = find_project_root()
    new_base_tag: str = "NEW BASE"

    def __init__(self, home: Literal["local", "global"] = "local"):
        self.home: Literal["local", "global"] = home
        load_dotenv(self.dotenv_path)
        logger.info("ConfigManager setup completed")

    @property
    def data_dir(self) -> Path:
        return self.ensure_dir(self.project_root / "data")

    @property
    def config_home(self) -> Path:
        if self.home == "local":
            home: Path = self.data_dir / "share"
        elif self.home == "global":
            home: Path = xdg_config_home
        return self.ensure_dir(home)

    @property
    def dotenv_path(self) -> Path:
        return self.data_dir / ".env"

    @property
    def data_home(self) -> Path:
        if self.home == "local":
            home: Path = self.data_dir / "share"
        elif self.home == "global":
            home: Path = xdg_data_home
        return self.ensure_dir(home)

    @property
    def state_home(self) -> Path:
        if self.home == "local":
            home: Path = self.data_dir / "share"
        elif self.home == "global":
            home: Path = xdg_state_home
        return self.ensure_dir(home)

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
    def role_dir(self) -> Path:
        return self.data_home / "roles"

    @property
    def log_dir(self):
        return self.project_root / "logs"

    @property
    def log_file_path(self):
        log_config: SimpleNamespace = pyproject_log_section()
        return self.log_dir / log_config.file_name

    @property
    def base_list_path(self) -> Path:
        return self.data_home / "base-list.json"

    @staticmethod
    def from_env(key="XAI_API_KEY"):
        return os.getenv(key=key)

    @classmethod
    def ensure_dir(cls, dir_path: Path) -> Path:
        dir_path.mkdir(parents=True, exist_ok=True)
        # logger.debug(f"dir confirmed: {dir_path}")
        return dir_path

    @property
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
