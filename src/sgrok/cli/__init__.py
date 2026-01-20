from pathlib import Path
from typing import Annotated

import typer

from ..core.data import DataManager
from ..core.grok import sGrok
from ..core.grok_family import Groks
from ..utils.config import ConfigManager
from ..utils.log import logger_catch, logging_callback
from ..utils.print import printer


def main() -> None:
    printer.title("Welcome to sgrok!")
    app()


app = typer.Typer(
    name="sgrok",
    help="CLI for direct communication with LLMs",
    no_args_is_help=True,
)
app.callback()(logging_callback)


# sub command apps
app_new = typer.Typer()
# sub command linking
app.add_typer(
    app_new,
    name="new",
    help="create new base, role or chat",
    no_args_is_help=True,
)


@app.command()
@logger_catch
def hi(name: str = "base"):
    """just ping cli"""
    printer.md("**CLI works** _hopefully_")


@app.command()
@logger_catch
def config(model: Groks = Groks.G41FR):
    # TODO: config modification, or just show it
    """see or modify config (at the moment, see)"""
    config = ConfigManager()
    printer.md(f"{config.dotenv_path=}")


@app.command()
@logger_catch
def init(
    name: Annotated[
        str,
        typer.Option("--name", "-n"),
    ] = "base",
):
    """new sgrok base with camp and tree"""
    data = DataManager()
    data.create_new_base(name)


@app.command()
@logger_catch
def bases():
    # NOTE: logging works, just some formating left
    """show path and status of all bases"""
    DataManager().show_all_bases()


@app.command()
@logger_catch
def forest():
    """show all trees from master tree file"""
    data = DataManager()
    try:  # this should usually raise, no tree - no forest - no execution
        data.show_forest()
    except Exception:
        printer.title("There is no forest around...\nnot even a tree")


@app.command()
@logger_catch
def fire(
    # NEXT: install grok (+gemini)
    model: Groks = Groks.G4FR,
    images: Annotated[
        list[Path] | None,
        typer.Option(
            "--images",
            "-i",
            help="add image(s) to prompt",
        ),
    ] = None,
    pick_image: Annotated[
        bool,
        typer.Option(
            "--pick",
            "-p",
            help="pick image(s) from cwd",
        ),
    ] = False,
):
    printer.yellow("CLI Arguments")  # ty:ignore
    typer.echo(f"{model=}")
    typer.echo(f"{images=}")

    data = DataManager()
    data.prepare_data_for_model(images, pick_image)
    # grok = sGrok(model=model)
    # grok.fire()


# NOTE: output image only avaliable from: grok-2-image-1212


@app_new.command()
@logger_catch
def tree():
    # TASK: split from selectet prompt/answer pair
    """extend tree"""
    DataManager().tree()


@app.command()
def loop():
    """launch pipeline (Coming Soon)"""
    # TASK: pipeline for multiple prompts
    # - reuse previous responses
    # - ultimate reasoning


# @app.command("usage")
# @logger_catch
# # TODO: improve argument naming in CLI
# def usage_from_path(path: Path = Path.cwd(), all: bool = False):
#     """calculate usage of local folder or single file"""
#     if all:
#         return calculate_global_usage()
#     if path.is_dir():
#         calculate_local_usage(path)
#     elif path.is_file():
#         load_and_calculate_single_usage(path)
#     else:
#         print(f"something wrong with: {path}")


@app_new.command()
# TODO: create "new role" function
def role(conversation_name):
    """create new role, stored {global|local}"""
