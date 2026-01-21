from pathlib import Path
from typing import Annotated

import typer

from ..core.data import DataManager
from ..core.executor import launch_models
from ..core.models import Geminis, Groks, Models
from ..utils.config import ConfigManager
from ..utils.log import logger_catch, logging_callback
from ..utils.pick import picked_images, picked_models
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
def models():
    # TODO: rich table
    printer.title(f"{Groks}")
    for model in Groks:
        printer.md(f"{model} with model name: **{model.api_name}**", style="blue")
    for model in Geminis:
        printer.md(f"{model} with model name: **{model.api_name}**", style="green")


@app.command()
@logger_catch
def fire(
    # - - - xAI Grok Models - - - #
    # NOTE: output image only avaliable from: grok-2-image-1212
    xai_models: Annotated[
        list[Groks] | None,
        typer.Option(
            "--xai",
            "-x",
            help="Grok model(s)",
        ),
    ] = None,
    # - - - Google Gemini Models - - - #
    google_models: Annotated[
        list[Geminis] | None,
        typer.Option(
            "--google",
            "-g",
            help="Gemini model(s)",
        ),
    ] = None,
    # - - - Model Picker - - - #
    pick_model: Annotated[
        bool,
        typer.Option(
            "--pick-model",
            "-m",
            help="Pick model(s) Overrides other model selections!",
        ),
    ] = False,
    # - - - Image Paths - - - #
    images: Annotated[
        list[Path] | None,
        typer.Option(
            "--images",
            "-i",
            help="Add image(s) to prompt",
        ),
    ] = None,
    # - - - Image Picker - - - #
    pick_image: Annotated[
        bool,
        typer.Option(
            "--pick-image",
            "-I",
            help="Pick image(s) from cwd",
        ),
    ] = False,
    # - - - Image Picker - - - #
    fire: Annotated[
        bool,
        typer.Option(
            "--ready-to-fire",
            "-f",
            help="Avoid confirmation step before API call",
        ),
    ] = False,
):
    printer.title("Load Models")

    models: list[Models] = [
        *(xai_models or []),
        *(google_models or []),
        *(picked_models() if pick_model else []),
    ]

    printer.title("Load Images")

    images: list[Path] = [
        *(images or []),
        *(picked_images() if pick_model else []),
    ]

    launch_models(models, images)


@logger_catch
def tree():
    # TASK: split from selectet prompt/answer pair
    """extend tree"""
    DataManager().tree()


@app.command()
@logger_catch
def loop():
    """launch pipeline (Coming Soon)"""
    # TASK: pipeline for multiple prompts
    # - reuse previous responses
    # - ultimate reasoning


@app.command("usage")
@logger_catch
# TODO: usage
def usage(path: Path = Path.cwd(), all: bool = False):
    """calculate usage of local folder or single file"""
    printer.fail("not avaliable")


@app.command()
@logger_catch
def config(model: Groks = Groks.G41FR):
    # TODO: config modification, or just show it properly
    """see or modify config (at the moment, see)"""
    config = ConfigManager()
    printer.md(f"{config.dotenv_path=}")


@app_new.command()
# TODO: create "new role" function
def role(conversation_name):
    """create new role, stored {global|local}"""
