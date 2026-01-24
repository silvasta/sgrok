import typer
from loguru import logger

from ..core.data import DataManager
from ..utils.log import logger_catch
from ..utils.print import printer


def main() -> None:
    app()


app = typer.Typer(
    name="forest",
    help="Local folder structure managed by Forest",
    no_args_is_help=True,
)


@app.callback()
def main_callback(ctx: typer.Context):
    printer.title(f"Welcome to {__name__}!", style="sub-title")


@app.command()
@logger_catch
def forest():
    """Local inspection of all trees and master tree file"""
    # TODO: sub-commands for forest:
    # - print tree in console (somewhen, plot graphic)
    # - compare master tree file with local nodes and edges
    # - repair structure: recover, remove, replace.. or warn
    data = DataManager()
    try:  # this should usually raise, no tree - no forest - no execution
        data.show_forest()
    except Exception as e:
        printer.title("There is no forest around...\nnot even a tree")
        logger.error(e)


if __name__ == "__main__":
    main()
