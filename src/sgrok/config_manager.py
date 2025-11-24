from pathlib import Path

import toml
from dotenv import load_dotenv
from loguru import logger

from .utils import print


class ConfigManager:
    # config file path
    default_config_relative: str = "default-files/config.toml"
    default_config_path: Path = Path(__file__).parent / default_config_relative
    ### config raw values
    config: dict
    # paths
    config_path: Path
    dot_env_path: Path
    role_path: Path
    full_response_path: Path
    usage_path: Path

    def __init__(self, only_paths=False):
        logger.debug("ConfigManager initialized")
        # load config files and setup config
        config, top_config_path = self.search_config()
        self.config = config
        self.config_path = top_config_path
        if not only_paths:
            # process config values
            self.dot_env_path = self.search_dot_env_and_load()
        #  data storage
        self.role_path = self.check_folder("role_path_from_home")
        self.full_response_path = self.check_folder("full_response_path_from_home")
        self.usage_path = self.check_folder("usage_path_from_home")

    def check_folder(self, path_name: str):
        folder: Path = Path.home() / self.config["default-path"][path_name]
        if not folder.exists():
            folder.mkdir(parents=True, exist_ok=True)
            logger.info(f"created folder at: {folder}")
        return folder

    def search_config(self) -> tuple[dict, Path]:
        """check all possible config locations and load them
        default gets overwritten from global gets overwritten from local"""

        # default config (must always exist!)
        config: dict = {}
        self.add_config(config, self.default_config_path)

        # GLOBAL, overwride current values
        config_path = Path.home() / config["default-path"]["main_config_from_home"]
        if config_path.exists():
            self.add_config(config, config_path)
        else:
            logger.debug("no global config found")
            config_path.parent.mkdir(parents=True, exist_ok=True)
            self.write_config(config, config_path)

        # LOCAL, overwride current values
        local_config_path = Path(config["default-path"]["local_config_path"])
        if local_config_path.exists():
            config_path = local_config_path
            self.add_config(config, config_path)
        else:
            logger.debug("no local config found")
        return config, config_path

    def add_config(self, current_config: dict, next_config_path):
        new_config: dict = self.load_config(next_config_path)
        for key, val in new_config.items():
            current_config[key] = val
        # return current_config

    def search_dot_env_and_load(self) -> Path:
        # check local credentals first
        local_env_path = Path(".env")
        global_env_path = Path.home() / self.config["default-path"]["dot_env_from_home"]
        if local_env_path.exists():
            logger.debug("load local .env")
            dot_env_path = local_env_path
        elif global_env_path.exists():
            logger.debug("load global .env")
            dot_env_path = global_env_path
        else:
            raise FileNotFoundError("no .env file found, save in pwd or global")
        logger.info(f"credentials loaded from {dot_env_path}")
        load_dotenv(dot_env_path)
        return dot_env_path

    @staticmethod
    def load_config(config_path) -> dict:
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
        print("config written to:", end=" ")
        print(config_path, style="green")
