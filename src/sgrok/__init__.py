from loguru import logger

from .cli import app


# NEXT: make it run again
# - fix sGrok
# - use id for multi conversation
# - cli functions
# - usage
# - image

# TASK: compile
# TASK: loop
# TASK: tui
# HACK: make it useable from python shell


# TODO: proper logging from proper path
# - use ConfigManager?
# not __init__ if sgrok gets exported
logger.add("debug.log", rotation="5 MB")
logger.debug(f"loaded logger from: {__file__}")


def main() -> None:
    print("Hello from s'grok!")
    app()
