from pathlib import Path
import time
from loguru import logger

import asyncio
from ..utils.print import printer
from .base_model import Model
from .data import DataManager
from .gemini import Gemini
from .grok import Grok
from .models import Geminis, Groks, Models


def launch_models(
    data: DataManager,
    raw_models: list[Models],
    raw_images: list[Path],
    fire: bool,
    use_async=False,
    DRYRUN=False,
):
    logger.info("Start of excecution")
    data.prepare_images(raw_images)
    data.load_system_role()
    # TODO: prepare files

    models: list[Model] = [
        *(match_family(data, G) for G in raw_models),
    ]

    if not (fire or confirm_fire(data, models)):
        text = "see you when prompt and command chain is ready!"
        printer.print(text, style="yellow")
        return
    logger.info("Ready to fire")

    if use_async:
        from tqdm.asyncio import tqdm

        logger.info("Start of async pipeline")

        async def thunder(models: list[Model]):
            # Create a list of tasks (they start preparing immediately)
            if DRYRUN:
                for model in tqdm(models):
                    printer.print(model.model.api_name)
                    await asyncio.sleep(1)
            else:
                tasks = [model.fire for model in models]
                # Run them all concurrently and show a progress bar
                await asyncio.gather(*tqdm(tasks))

        asyncio.run(thunder(models))

    else:
        from tqdm import tqdm

        logger.info("Start of sequential pipeline")

        for model in tqdm(models):
            if DRYRUN:
                printer.print(model.model.api_name)
                time.sleep(1)
            else:
                try:
                    model.fire()
                except Exception as e:
                    logger.error(f"Problem with model: {model.model.unique}\n{e}")

    printer.title("Models finished to run, storing data, au revoir!")

    if not DRYRUN:
        data.process_files()
    logger.info("All processes finished")


def match_family(data, model, *args, **kwargs):
    """Create instance of execution model from Enum family model"""
    return {
        Groks: Grok,
        Geminis: Gemini,
    }[type(model)](data, model, *args, **kwargs)


def confirm_fire(data: DataManager, models: list[Model]) -> bool:
    fire = False
    while not fire:
        printer.md("Summary of Release", style="bold red on white", H=1)
        printer.md(data.prompt)

        for model in models:
            printer.print(model.model)
        printer.print(data.role_path)
        printer.md(f"Role: {data.system_role}", style="yellow")

        printer.title("Last check before deployment", style="bold white on red")

        match command := input("type 'ok' to launch, 'r' to reload: "):
            case "ok":
                fire = True
                printer.title("send API request now!", style="green")
            case "r":
                data.load_prompt()
            # TODO: case to adapt role,image,model
            case _:
                logger.debug(f"typed: {command}")
                break
    return fire
