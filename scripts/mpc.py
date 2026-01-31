from loguru import logger
from sgrok.utils.log import setup_logging
from sgrok.core.base_model import Model
from sgrok.core.data import DataManager
from sgrok.core.executor import launch_models
from sgrok.core.grok import Grok
from sgrok.core.gemini import Gemini
from sgrok.core.models import Groks, Geminis
from sgrok.utils.print import printer


topics = [
    # "introduction",
    "robust-mpc",
    "stochastic-mpc",
    "nonlinear-mpc",
    "parameter-estimation-learning-based-mpc",
    "safety-filters",
    "iterative-learning-based-and-approximate-mpc",
    # "bonus-exercises",
]


def thunder():
    setup_logging()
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

    for topic in topics:
        data.files = []
        printer.title("Files", style="bold white on blue")
        for file in data.forest.files:
            if file.topic == topic:
                logger.info(f"using {file.name=}")
                data.files.append(file)

        prompt_topic = topic  # None -> calculate from prompt.md

        models.append(Grok(data, Groks.G4FR, topic=prompt_topic))
        models.append(Grok(data, Groks.G4, topic=prompt_topic))

    printer.thunder(f"Launching {len(models)=}")

    DRYRUN = True
    DRYRUN = False

    launch_models(data, models, use_async=False, DRYRUN=DRYRUN)


if __name__ == "__main__":
    thunder()
