from loguru import logger


# NEXT: make it run again
# - fix sGrok
# - make it useable from python shell
# - compile
# - use id for multi conversation
# - usage

# TASK:
# - loop
# - tui
# - image


# TODO: proper logging from proper path
# - use ConfigManager?
# not __init__ if sgrok gets exported
logger.add("debug.log", rotation="5 MB")
logger.debug(f"loaded logger from: {__file__}")
