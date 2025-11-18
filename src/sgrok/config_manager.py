import os
from pathlib import Path

import toml
from dotenv import load_dotenv
from loguru import logger

from .utils import print


class ConfigManager:
    # config file path
    default_config_relative: str = "default-files/config.toml"
    default_config_path: Path = Path(__file__).parent / default_config_relative
    config_path: Path
    ### config values
    config: dict
    # settings from environment variables (credentials,...)
    dot_env_path: Path
    # data storage
    role_path: Path
    usage_path: Path
    full_response_path: Path

    def __init__(self):
        # load config files and setup config
        config_path = self.default_config_path
        config = self.load_config(config_path)
        self.config_path = config_path
        self.config = config
        # process config values
        dot_env_path = Path(config["default-path"]["dot_env_path"])
        # TODO: get_config_paths()
        #  main config, copy default file if not exist
        # - check local .env file (first) and use this
        # - create folder in utils? with print etc
        # - create function per path here (all following as well)
        # FIX: path from "~/path" string, find home?
        dot_env_path.parent.mkdir(parents=True, exist_ok=True)
        print(dot_env_path.parent.absolute())
        if not dot_env_path.is_file():
            logger.error(f"no .env file found at location: {dot_env_path}")
            raise ValueError(f"no .env file found at location: {dot_env_path}")
        self.dot_env_path = dot_env_path
        # TODO: get_config_paths()
        #  main config, copy default file if not exist
        # - check local .env file (first) and use this
        # - create folder in utils? with print etc
        # - create function per path here (all following as well)
        # data storage
        self.role_path = config["default-path"]["role_path"]
        self.full_response_path = config["default-path"]["full_response_path"]
        self.usage_path = config["default-path"]["usage_path"]

    def get_credentials(self) -> "str" | None:
        load_dotenv(self.dot_env_path)
        # NOTE: Handle None fail here?
        return os.getenv(key="XAI_API_KEY")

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
        print("config written to:")
        print(config_path, style="green")
