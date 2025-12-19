from loguru import logger

# TASK:
# - multi conversation
#   - tree
#   - id management
# - base creation and handling
#   - base/.camp
#   - base/.sgrok
#   - .sgrok_config.toml,
#   - collect all local utils
#   - role
#   - chattree
# - usage
# - image
# - print
# - log
# - loop
# - tui


# NOTE: proper logging from proper path?
logger.add("debug.log", rotation="5 MB")
# logger.debug(f"loaded logger from: {__file__}")
