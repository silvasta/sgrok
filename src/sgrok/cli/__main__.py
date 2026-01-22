import typer
from loguru import logger

from ..core.data import DataManager
from ..utils.config import ConfigManager
from ..utils.log import logger_catch, setup_logging
from ..utils.print import printer
from .bases import app as bases_app
from .fire import fire
from .forest import app as forest_app
from .loop import loop
from .show import app as show_app
from .tree import app as tree_app


def main() -> None:
    # TODO: check where to place
    printer.title("Welcome to sgrok!")
    app()


app = typer.Typer(
    name="sgrok",
    help="CLI for direct communication with LLMs",
    no_args_is_help=True,
)

app.add_typer(show_app)
# app.add_typer(loop_app)
# app.add_typer(fire_app)
app.add_typer(bases_app)
app.add_typer(tree_app)
app.add_typer(forest_app)

app.command()(loop)
app.command()(fire)


@app.callback()
def main_callback(
    ctx: typer.Context,
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Show debug logs"),
    quiet: bool = typer.Option(False, "--quiet", "-q", help="Disable terminal output"),
):
    """Global setup for logging and data loading"""

    # Logging for Typer CLI, works across different entry points
    level: str | None = "DEBUG" if verbose else None
    setup_logging(log_level_override=level, quiet=quiet)

    # Single object for file system data and config
    ctx.obj: dict[str, DataManager] = {"data": DataManager()}

    # for debug  purposes in case somthing went wrong in the pipeline
    if ctx.invoked_subcommand is not None:
        logger.debug("Welcome to main_callback")


@app.command()
@logger_catch
def hi(
    ctx: typer.Context,
    name: str = "base",
):
    """Ping CLI and check if data and config is loaded"""
    printer.md("**CLI works** _hopefully_ with Markdown 1,2, `test`")
    printer.md("""
    ```python
    data = DataManager()
    ```
    """)
    data: DataManager = ctx.obj["data"]
    config: ConfigManager = data.config
    print(config.project_root)


if __name__ == "__main__":
    main()
