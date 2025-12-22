from pathlib import Path
from typing import Literal
from .utils import find_project_root
import os

import toml
from dotenv import load_dotenv
from loguru import logger

from .utils import print


class ConfigManager:
    # config file path
    default_config_relative: str = "default-files/config.toml"
    default_config_path: Path = Path(__file__).parent / default_config_relative
    # raw config values
    config: dict = {}
    # home paths
    data_home: Path
    state_home: Path
    config_home: Path
    # data paths
    global_role_path: Path
    global_usage_path: Path
    full_response_path: Path
    # config paths
    # if cwd inside base, locals available
    inside_base: bool
    base_path: Path
    # data paths
    local_role_path: Path
    local_usage_path: Path
    # config paths
    local_config_path: Path

    def __init__(self, only_paths=False):
        # MOVE: move to seperate functions
        logger.debug("ConfigManager initialized")
        # load different home directories from environment
        _d: str = os.path.expanduser("~/.local/share")
        xdg_data_home = Path(os.getenv("XDG_DATA_HOME", _d))
        _d: str = os.path.expanduser("~/.local/state")
        xdg_state_home = Path(os.getenv("XDG_STATE_HOME", _d))
        _d: str = os.path.expanduser("~/.config")
        xdg_config_home = Path(os.getenv("XDG_CONFIG_HOME", _d))
        # set internal home directories
        # REMOVE: as self. variable, just function?
        self.data_home = xdg_data_home / "sgrok"
        self.state_home = xdg_state_home / "sgrok"
        self.config_home = xdg_config_home / "sgrok"
        # DEFAULT CONFIG
        self.add_config(self.default_config_path)
        # check global and local, add or write
        self.check_config(self.get_global_config_path())
        # TODO: dont create config when not inside base?
        inside_base = self.set_base_root_if_inside()
        if inside_base:
            self.check_config(self.get_local_config_path())
        # REMOVE: only_paths, still needed? why not load/check for dotenv?
        if not only_paths:
            possible_env_paths: list[Path] = [Path(".env")]
            if inside_base:
                local_env_path = self.get_camp_path() / self.get_env_name()
                possible_env_paths += [local_env_path]
            global_env_path = self.config_home / self.get_env_name()
            possible_env_paths += [global_env_path]
            if not (self.search_and_load_dot_env(x) for x in possible_env_paths):
                logger.warning("no credentials loaded")
        #  global data storage
        self.global_role_path = self.check_folder(self.data_home, "global_role")
        self.global_usage_path = self.check_folder(self.state_home, "usage")
        self.full_response_path = self.check_folder(self.state_home, "full_response")
        # local setup in base
        if inside_base:
            self.local_role_path = self.check_folder(self.get_camp_path(), "local_role")
            self.local_usage_path = self.check_folder(self.get_camp_path(), "usage")

    def check_config(self, config_path: Path):
        """add config from path, if not exists creates default/current config"""
        if config_path.exists():
            self.add_config(config_path)
        else:
            logger.debug(f"no config found: {config_path}")
            config_path.parent.mkdir(parents=True, exist_ok=True)
            # write default/current config to missing file
            self.write_config(self.config, config_path)

    def add_config(self, config_to_add: Path):
        """extends and overwrides current config"""
        new_config: dict = self.load_config(config_to_add)
        for key, val in new_config.items():
            self.config[key] = val

    def check_folder(self, path: Path, name: str) -> Path:
        """loads path from config dict and creates folder if not exists"""
        folder: Path = path / self.config["default-folder"][name]
        if not folder.exists():
            folder.mkdir(parents=True, exist_ok=True)
            logger.info(f"created folder at: {folder}")
        return folder

    def get_global_config_path(self) -> Path:
        config_name: str = self.config["default-names"]["global_config"]
        return self.config_home / config_name

    def get_local_config_path(self) -> Path:
        if not self.inside_base:
            raise ValueError("needs to be inside base for local config")
        config_name: str = self.config["default-names"]["local_config"]
        return self.get_camp_path() / config_name

    def get_base_name(self) -> str:
        # NOTE: unused? default cli? change for different base name!
        return self.config["base"]["base_name"]

    def get_camp_name(self) -> str:
        return self.config["base"]["top_folder"]

    def set_base_root_if_inside(self) -> bool:
        base_root: Path | None = find_project_root(self.get_camp_name())
        if base_root is None:
            self.inside_base = False
        else:
            self.inside_base = True
            self.base_path: Path = base_root
        return self.inside_base

    def get_camp_path(self) -> Path:
        return self.base_path / self.get_camp_name()

    def get_env_name(self) -> str:
        return self.config["default-names"]["dot_env"]

    def get_default_prompt_name(self) -> str:
        # print(self.config["default-names"])
        return self.config["default-names"]["prompt_name"]

    def get_base_list_path(self) -> Path:
        base_list_name = self.config["default-names"]["base_list"]
        return self.data_home / base_list_name

    def get_tree_file_name(self) -> str:
        return self.config["default-names"]["tree_file_name"]

    def search_and_load_dot_env(self, env_path: Path) -> bool:
        # check local credentals first
        if env_path.exists():
            load_dotenv(env_path)
            logger.debug(f"loaded credentials from {env_path}")
            return True
        else:
            logger.debug(f"no credentials at: {env_path}")
            return False

    @staticmethod
    def load_config(config_path) -> dict:
        print("read config from: ", end=" ")
        print(config_path, style="green")
        with open(config_path, "r") as f:
            config = toml.load(f)
        logger.info(f"config loaded from: {config_path}")
        return config

    def write_current_config(self, location=Literal["local", "global"]):
        if location == "local":
            path = self.get_local_config_path()
        elif location == "global":
            path = self.get_global_config_path()
        else:
            logger.error(f"wrong argument {location}")
            raise ValueError("need 'local' or 'global'")
        self.write_config(self.config, path)

    @staticmethod
    def write_config(config, config_path: Path) -> None:
        with open(config_path, "w") as f:
            toml.dump(config, f)
        print("config written to:", end=" ")
        logger.info(f"config written to {config_path}")
        print(config_path, style="green")
