from ..utils.print import printer
from pathlib import Path
from loguru import logger

from .base_model import Model
from .models import Geminis, Groks, Models

from .data import DataManager
from .grok import Grok
from .gemini import Gemini


def match_family(self):
    """Create instance of execution model from Enum family model"""
    return {
        Groks: Grok,
        Geminis: Gemini,
    }[type(self)](self)  # TODO: more args


def launch_models(
    data: DataManager,
    raw_models: list[Models],
    raw_images: list[Path],
):
    logger.info("Start of excecution")
    data.prepare_images(raw_images)

    models: list[Model] = [
        *(match_family(G) for G in raw_models),
    ]
    # gemini = models[0]
    # gemini.load_client()
    # gemini.fire()
    printer.print(models)
