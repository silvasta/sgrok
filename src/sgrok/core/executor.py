from pathlib import Path
from tqdm import tqdm
import time
from loguru import logger

from ..utils.print import printer
from .base_model import Model
from .data import DataManager
from .gemini import Gemini
from .grok import Grok
from .models import Geminis, Groks, Models

DRYRUN = True
DRYRUN = False


def match_family(data, model):
    """Create instance of execution model from Enum family model"""
    return {
        Groks: Grok,
        Geminis: Gemini,
    }[type(model)](data, model)  # TODO: more args


def launch_models(
    data: DataManager,
    raw_models: list[Models],
    raw_images: list[Path],
    fire: bool,
):
    logger.info("Start of excecution")
    data.prepare_images(raw_images)
    data.load_system_role()
    # TODO: prepare files

    models: list[Model] = [
        *(match_family(data, G) for G in raw_models),
    ]

    while not fire:
        printer.md("Summary of Release", style="bold white on magenta", H=1)
        printer.md(data.prompt)

        for model in models:
            printer.md(model.model)
        printer.sub_title(f"{data.role_path}", color="red")
        printer.md(f"{data.system_role=}", style="red")

        printer.title("Last check before deployment")

        match command := input("type 'ok' to launch, 'r' to reload: "):
            case "ok":
                fire = True
                printer.title("send API request now!", style="green")
            case "r":
                data.load_prompt()
            case _:
                logger.debug(f"typed: {command}")
                text = "see you when prompt and command chain is ready!"
                printer.print(text, style="yellow")
                return
    logger.debug("ready to fire")

    # HACK: here comes the async function
    for model in tqdm(models):
        if not DRYRUN:
            model.fire()
        else:
            printer.print(model.model.api_name)
            time.sleep(1)

    printer.success("# TODO: print results. what is useful, needed?")

    data.process_files()  # NEXT: most  important
    logger.info("All processes finished")
