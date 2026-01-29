from loguru import logger

from sgrok.core.base_model import Model
from sgrok.core.data import DataManager
from sgrok.core.executor import launch_models
from sgrok.core.grok import Grok
from sgrok.core.models import Groks
from sgrok.utils.print import printer

TOPIC = "dynamics"


def thunder():
    data: DataManager = DataManager()
    data.load_forest()

    printer.title("Prompt", style="bold white on blue")
    data.load_prompt()
    printer.md(data.prompt)

    role = """You are an expert in Robot Dynamics and know the relevant topics,
    for summaries and exams but also for real word application,
    and you have the ability to structure this knowledge in compact form"""

    data.system_role: str = role
    logger.info(f"{role=}")

    models: list[Model] = []

    printer.title("Files", style="bold white on blue")
    for file in data.forest.files:
        if file.topic == TOPIC:
            logger.info(f"using {file.name=}")
            data.files.append(file)
        if file.topic == "notes-hs-2025":
            logger.info(f"using {file.name=}")
            data.files.append(file)

    prompt_topic = None  # None -> calculate from prompt.md

    models.append(Grok(data, Groks.G4, topic=prompt_topic))

    DRYRUN = True
    DRYRUN = False

    launch_models(data, models, use_async=False, DRYRUN=DRYRUN)


if __name__ == "__main__":
    thunder()
