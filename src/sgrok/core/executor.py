from pathlib import Path
from loguru import logger

from .base_model import Model
from .models import Geminis, Groks, Models

from .data import DataManager
from .grok import Grok
from .gemini import Gemini
# from ..utils. pick import


def match_family(self):
    """Create instance of execution model from Enum family model"""
    return {
        Groks: Grok,
        Geminis: Gemini,
    }[type(self)](self)  # TODO: more args


def launch_models(
    raw_models: list[Models],
    raw_images: list[Path],
):
    data = DataManager()
    g = raw_models[0]
    print(type(g))
    logger.info("Start of excecution")
    models: list[Model] = [
        *(match_family(G) for G in raw_models),
    ]
    gemini = models[0]
    gemini.load_client()
    gemini.fire()
