import os
import tomllib
from functools import lru_cache
from pathlib import Path
from types import SimpleNamespace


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
    with open(toml_path, "rb") as file:
        return tomllib.load(file)


def dict_to_sns(data: dict):
    """Transform nested dict to SimpleNamespace with dot acces
    e.g., value = key.B.result[0]"""
    if isinstance(data, dict):
        # Recursively convert all values in the dictionary
        return SimpleNamespace(**{k: dict_to_sns(v) for k, v in data.items()})
    elif isinstance(data, list):
        # Recursively convert items in lists (in case they contain dicts)
        return [dict_to_sns(i) for i in data]
    else:
        return data


def pyproject_path() -> Path:
    """Path to own pyproject.toml file"""
    return find_project_root() / "pyproject.toml"


def pyproject_log_section() -> SimpleNamespace:
    pyproject: SimpleNamespace = pyproject_sns()
    tool_project_section: SimpleNamespace = getattr(pyproject.tool, pyproject_name())
    return tool_project_section.logging


@lru_cache(maxsize=1)
def pyproject_toml() -> dict:
    """Reads and caches the pyproject.toml file"""
    return load_toml(pyproject_path())


def pyproject_sns() -> SimpleNamespace:
    """Load toml file and transform into SimpleNamespace wiht dot acces"""
    toml: dict = pyproject_toml()
    return dict_to_sns(toml)


def pyproject_name() -> str:
    """Fetches metadata from the [project] section in pyproject.toml"""
    pyproject: SimpleNamespace = pyproject_sns()
    return pyproject.project.name  # WARN: error not catched
