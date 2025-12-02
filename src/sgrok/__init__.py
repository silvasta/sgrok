from loguru import logger


# NEXT: make it run again
# - use id for multi conversation
# - base.camp, .sgrok_config.toml, collect all local utils
# - role chat base creation and handling

# TASK:
# - log and print
# - loop
# - tui
# - image


# NOTE: proper logging from proper path
# - use ConfigManager?
# - not __init__ (here) if sgrok gets exported
logger.add("debug.log", rotation="5 MB")
logger.debug(f"loaded logger from: {__file__}")
