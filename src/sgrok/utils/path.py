import tomllib
import os
from functools import lru_cache
from pathlib import Path


def recursive_root(path: Path, indicator: str) -> Path | None:
    """Find root by indicator iterating parent paths upwards"""
    if (path / indicator).exists():
        return path
    elif path == path.parent:
        return None
    else:
        return recursive_root(path.parent, indicator)


def find_project_root(indicator: Path | str = "pyproject.toml") -> Path:
    """Call recursive function, return Success, Error for fail"""

    search_result: Path | None = recursive_root(Path.cwd(), str(indicator))

    if search_result:
        print("Found project root at:", search_result)
        return search_result
    else:
        print(f"Failed with indicator: {indicator}")
        raise FileNotFoundError("Project root not found!")


xdg_data_home = Path(os.getenv("XDG_DATA_HOME", os.path.expanduser("~/.local/share")))
xdg_state_home = Path(os.getenv("XDG_STATE_HOME", os.path.expanduser("~/.local/state")))
xdg_config_home = Path(os.getenv("XDG_CONFIG_HOME", os.path.expanduser("~/.config")))


@lru_cache(maxsize=1)
def load_toml(toml_path: Path) -> dict:
    """Reads and caches a toml file"""
    if not toml_path.exists():
        raise FileNotFoundError(f"Invalid {toml_path=}")
    with open(toml_path, "rb") as f:
        return tomllib.load(f)


def toml_meta(toml_path: Path, key: str, default=None):
    """Fetches metadata from the [project] section in pyproject.toml"""
    return pyproject_toml().get("project", {}).get(key, default)


def toml_section(toml_path: Path, section: str):
    """Fetches a setting from [tool.PROJECT_NAME.{section}]."""
    project_name: str = pyproject_name()
    return pyproject_toml().get("tool", {}).get(project_name, {}).get(section, {})


def toml_setting(toml_path: Path, section: str, key: str, default=None):
    """Fetches a key from [tool.PROJECT_NAME.{section}]."""
    return pyproject_section(section).get(key, default)


@lru_cache(maxsize=1)
def pyproject_toml() -> dict:
    """Reads and caches the pyproject.toml file"""
    return load_toml(pyproject_path())


def pyproject_path() -> Path:
    """Path to own pyproject.toml file"""
    return find_project_root() / "pyproject.toml"


def pyproject_meta(key: str, default=None):
    """Fetches metadata from the [project] section in pyproject.toml"""
    return pyproject_toml().get("project", {}).get(key, default)


def pyproject_name():
    """Fetches metadata from the [project] section in pyproject.toml"""
    return pyproject_meta(key="name")


def pyproject_section(section: str):
    """Fetches a setting from [tool.PROJECT_NAME.{section}]."""
    project_name: str = pyproject_name()
    return pyproject_toml().get("tool", {}).get(project_name, {}).get(section, {})


def pyproject_setting(section: str, key: str, default=None):
    """Fetches a key from [tool.PROJECT_NAME.{section}]."""
    return pyproject_section(section).get(key, default)
