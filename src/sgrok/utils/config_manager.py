from pathlib import Path
import os
from typing import Literal

from dotenv import load_dotenv
import toml
from loguru import logger

from .path import (
    find_project_root,
    xdg_config_home,
    xdg_data_home,
    xdg_state_home,
    recursive_root,
)


class ConfigManager:
    @property
    def data_home(self) -> Path:
        if self.home == "local":
            return self.project_root / "data" / "share"
        elif self.home == "global":
            return xdg_data_home
        else:
            raise

    @property
    def dotenv_path(self):
        self.project_root / "data" / "config"

    @property
    def state_home(self) -> Path:
        if self.home == "local":
            return self.project_root / "data" / "state"
        elif self.home == "global":
            return xdg_state_home
        else:
            raise

    @property
    def config_home(self) -> Path:
        if self.home == "local":
            return self.project_root / "data" / "config"
        elif self.home == "global":
            return xdg_config_home
        else:
            raise

    @property
    def base_name(self) -> str:
        return "base"

    @property
    def camp_name(self) -> str:
        return ".camp"

    @property
    def tree_file_name(self) -> str:
        return ".tree.json"

    @property
    def full_response_path(self) -> Path:
        return self.data_home / "full-respone"

    @property
    def role_path(self) -> Path:
        return self.data_home / "roles"

    @property
    def base_path(self) -> Path | None:
        return recursive_root(Path.cwd(), self.camp_name) if self.in_base else None

    @property
    def in_base(self) -> bool:
        return False if recursive_root(Path.cwd(), self.camp_name) is None else True

    @property
    def base_list_path(self) -> Path:
        return self.data_home / "base-list.json"

    project_root: Path = find_project_root()

    def __init__(self, only_paths=False, home: Literal["local", "global"] = "local"):
        self.home: Literal["local", "global"] = home
        self.load_config()
        load_dotenv()
        self.load_cred()  # check for error
        logger.info("ConfigManager setup finished")

    @staticmethod
    def load_cred():
        return os.getenv(key="XAI_API_KEY")

    def load_config(self):
        pass
