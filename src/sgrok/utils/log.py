import sys
from functools import wraps
from pathlib import Path

import typer
from loguru import logger

from .path import find_project_root, pyproject_setting

_is_configured = False


def setup_logging(
    project_root: Path | None = None,
    log_level_override: str | None = None,
    log_to_file: bool = True,
    quiet: bool = False,  # New: Disables terminal output
):
    """Configures Loguru based on pyproject.toml settings"""

    global _is_configured
    if _is_configured:
        return logger

    project_root: Path = project_root or find_project_root("pyproject.toml")

    # Priority: Override Arg > TOML > Default "INFO"
    level: str = (
        log_level_override
        if log_level_override is not None
        else pyproject_setting("logging", "level", "INFO")
    )
    logger.remove()
    print(level)
    if not quiet:
        logger.add(
            sys.stderr,
            level=level,
            format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
            colorize=True,
        )

    if log_to_file:
        log_dir: Path = project_root / "logs"
        log_dir.mkdir(parents=True, exist_ok=True)
        log_path: Path = log_dir / pyproject_setting("logging", "sgrok", "debug.log")

        logger.add(
            log_path,
            level="DEBUG",  # Always keep debug detail in files
            rotation=pyproject_setting("rotation", "5 MB"),
            retention=pyproject_setting("retention", "1 week"),
            compression="zip",
            backtrace=True,  # Note: this can reveal sensitive data!
            diagnose=True,  # Shows variable values in logs!
            enqueue=True,  # Thread-safe
        )

    if not quiet and not log_to_file:
        print("Warning: Logging is completely disabled.")

    _is_configured = True
    return logger


def logger_catch(func):
    """Decorater BELOW 'app.command()' to catch errors and log them via Loguru.
    Ensures Typer metadata is preserved and errors are handled globally."""

    @wraps(func)
    def wrapper(*args, **kwargs):
        # reraise=False ensures the app doesn't crash with a standard Python traceback
        # but Loguru still writes the full error to your sinks.
        with logger.catch(reraise=False):
            return func(*args, **kwargs)

    return wrapper


def logging_callback(
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Show debug logs"),
    quiet: bool = typer.Option(False, "--quiet", "-q", help="Disable terminal output"),
):
    """Setup logging for Typer CLI, works across different entry points
    Usage: app.callback()(logging_callback)"""
    level = "DEBUG" if verbose else None
    setup_logging(log_level_override=level, quiet=quiet)
