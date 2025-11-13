from loguru import logger

from .cli import app


# NEXT: make it run again
# - setup ConfigManager
# - path handling
# - fix role
# - fix model
# - fix sGrok
# - use id for multi conversation
# - cli functions
# - usage
# - image

# TASK: compile
# TASK: loop
# TASK: tui


# TODO: proper logging from proper path
# - use ConfigManager?
# not __init__ if sgrok gets exported
logger.add("debug.log", rotation="5 MB")
logger.debug(f"loaded logger from: {__file__}")


def main() -> None:
    print("Hello from s'grok!")
    app()
