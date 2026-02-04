from loguru import logger
from pathlib import Path
from sgrok.utils.log import setup_logging
from sgrok.core.model import Model
from sgrok.core.data import DataManager
from sgrok.core.executor import launch_models
from sgrok.core.grok import Grok
from sgrok.core.gemini import Gemini
from sgrok.core.models import Groks, Geminis
from sgrok.utils.print import printer

from sgrok.core.forest import File

topics = [
    # "bonus-exercises",
    # "introduction",
    # "robust-mpc",
    # "stochastic-mpc",
    # "nonlinear-mpc",
    # "parameter-estimation-learning-based-mpc",
    # "safety-filters",
    "iterative-learning-based-and-approximate-mpc",
]


def thunder():
    # Log setup
    quiet = False
    log_level = "DEBUG"
    setup_logging(log_level_override=log_level, quiet=quiet)

    # Data setup
    data: DataManager = DataManager()
    data.load_forest()

    # Prompt
    printer.title("Prompt", style="bold white on blue")
    data.load_prompt()
    printer.md(data.prompt)

    # Role
    role = """You are an expert in Model Predictive Control and know the relevant topics,
    for summaries and exams but also for real word application,
    and you have the ability to structure this knowledge in compact form"""
    data.system_role: str = role
    logger.info(f"{role=}")

    models: list[Model] = []

    # Files
    printer.title("Files", style="bold white on blue")
    data.files: list[File] = data.forest.file_selection(
        topics=topics,
    )
    for file in data.files:
        printer.print(file.description)

    # Images
    printer.title("Images", style="bold white on blue")
    images: list[Path] = []
    data.prepare_images(images)

    # Models
    printer.title("Models", style="bold white on blue")
    models: list[Model] = [
        # Grok(data, Groks.G4FR),
        Grok(data, Groks.G4),
        Gemini(data, Geminis.G3F),
    ]

    # Fire
    DRYRUN = True
    DRYRUN = False
    printer.thunder(f"Launching {data.topic}")
    launch_models(data, models, DRYRUN)


if __name__ == "__main__":
    thunder()
