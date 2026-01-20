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
    printer.title("Welcome to sgrok!", "black")
    app()


app = typer.Typer(
    name="sgrok",
    help="CLI for direct communication with LLMs",
    no_args_is_help=True,
)
app.callback()(logging_callback)


# sub command apps
app_new = typer.Typer()
app_show = typer.Typer()
app_test = typer.Typer()
# sub command linking
app.add_typer(
    app_new,
    name="new",
    help="create new base, role or chat",
    no_args_is_help=True,
)
app.add_typer(
    app_show,
    name="show",
    help="display useful information",
    no_args_is_help=True,
)
app.add_typer(
    app_test,
    name="test",
    help="debug newest functions",
    no_args_is_help=True,
)


@app.command()
@logger_catch
def hi(name: str = "base"):
    """just ping cli"""
    printer.md_text("**CLI works** _hopefully_")


@app.command()
@logger_catch
def init(name: str = "base"):
    """new sgrok base with camp and tree"""
    data = DataManager()
    data.create_new_base(name)


@app_show.command("bases")
def all_bases():
    """show path and status of all bases"""
    # TODO: logging works, just some formating left
    DataManager().show_all_bases()


@app.command()
@logger_catch
def forest():
    """Show  tree collection from master tree file"""
    data = DataManager()
    data.show_forest()


@app.command()
@logger_catch
def fire(
    # NEXT: install grok (+gemini)
    model: Groks = Groks.G4FR,
    images: Annotated[
        list[Path] | None,
        typer.Option("--images", "-i"),
    ] = None,
):
    """Send and receive TEXT? prompt and response"""
    # TODO: check different model setups, image in/out
    grok = sGrok(model=model)
    grok.fire()


@app.command()
@logger_catch
# TODO: use this to get an image back, input_image_paths used in this and fire
def image(input_image_paths: list[Path] | None = None, model: Groks = Groks.G4FR):
    # NEXT: install grok (+gemini)
    """Send and 'receive' images"""
    print("send image with prompt")
    print(input_image_paths)
    grok = sGrok(model=model)
    grok.send_image(input_image_paths)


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


@app.command()
@logger_catch
def config(model: Groks = Groks.G41FR):
    # TODO: config modification
    """just the current ongoing test"""
    config = ConfigManager()


@app_new.command()
# TODO: create "new role" function
def role(conversation_name):
    """create new role, stored {global|local}"""
