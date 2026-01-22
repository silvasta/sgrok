from pathlib import Path
from loguru import logger
from typing import Annotated

import typer

from ..core.executor import launch_models
from ..core.models import Geminis, Groks, Models
from ..utils.log import logger_catch
from ..utils.pick import picked_images, picked_models
from ..utils.print import printer


# def main() -> None:
#     printer.title(f"Welcome to {__name__}!", style="red")
#     app()
#
#
# app = typer.Typer(
#     name="fire",
#     help="Run current setup from local folder",
#     no_args_is_help=True,
# )
#
#
# @app.callback()
# def main_callback(ctx: typer.Context):
#     printer.title(f"Welcome to {__name__}!", style="red")
#
#
# @app.command()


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
    """Load models, compile local prompt and fire a battery"""

    printer.title("Preparing Models...")
    models: list[Models] = [
        *(xai_models or []),
        *(google_models or []),
        *(picked_models() if pick_model else []),
    ]
    printer.md(f"...{len(models)} selected for pipeline")

    if len(models) > 0:
        printer.title("Preparing Images...")
        images: list[Path] = [
            *(images or []),
            *(picked_images() if pick_model else []),
        ]
        printer.md(f"...{len(images)} selected for pipeline")

        logger.debug(f"launching {len(models)}")
        launch_models(models, images)

    else:
        logger.error(f"launching {len(models)} makes no sense...")


# if __name__ == "__main__":
#     main()
