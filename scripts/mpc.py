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


topics = [
    "stochastic-mpc",
    "nonlinear-mpc",
    # "parameter-estimation-learning-based-mpc",
    # "safety-filters",
    # "iterative-learning-based-and-approximate-mpc",
    "introduction",
    "robust-mpc",
    # "bonus-exercises",
]


# NEXT: extract useful


def thunder():
    quiet = False
    log_level = "DEBUG"
    setup_logging(log_level_override=log_level, quiet=quiet)

    data: DataManager = DataManager()
    data.load_forest()

    printer.title("Prompt", style="bold white on blue")
    data.load_prompt()
    printer.md(data.prompt)

    role = """You are an expert in Model Predictive Control and know the relevant topics,
    for summaries and exams but also for real word application,
    and you have the ability to structure this knowledge in compact form"""

    data.system_role: str = role
    logger.info(f"{role=}")

    models: list[Model] = []

    printer.title("Files", style="bold white on blue")
    data.files = [file for file in data.forest.files if file.topic in topics]
    for file in data.files:
        printer.print(file.description)

    printer.title("Images", style="bold white on blue")
    images: list[Path] = [Path("data/mpc/.camp/images/schema.jpeg")]
    data.prepare_images(images)

    for G in [
        Grok(data, Groks.G4FR),
        Grok(data, Groks.G4),
        Gemini(data, Geminis.G3F),
    ]:
        printer.thunder(f"Launching {G.model}")

        DRYRUN = True
        DRYRUN = False

        if not DRYRUN:
            try:
                G.fire()
            except Exception as e:
                logger.error(f"Problem with {G.model.unique}\n{e}")


if __name__ == "__main__":
    thunder()
