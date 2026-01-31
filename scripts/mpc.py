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
    "stochastic-mpc",
    "nonlinear-mpc",
    "parameter-estimation-learning-based-mpc",
    "safety-filters",
    "iterative-learning-based-and-approximate-mpc",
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

    role = """You are an expert in Model Predictive Control and know the relevant topics,
    for summaries and exams but also for real word application,
    and you have the ability to structure this knowledge in compact form"""

    data.system_role: str = role
    logger.info(f"{role=}")

    models: list[Model] = []

    counter = 0
    for topic in topics:
        nice_topic = " ".join(t.capitalize() for t in topic.split("-")).replace(
            "Mpc", "MPC"
        )
        prompt = f"""
# Advanced Model Predictive Control - {nice_topic}
The idea is to summarize the Lecture from ETH Zurich chapter by chapter, one of them is grouped in the attached files.

The goal for now is to identify the important key points of the chapter.
Later on I will merge them in a generalized overall structure, extracting features that can easily be compared with other MPC chapters are therefore highly beneficial.
Example for this is an MPC formulation that can be refactored into cost function, constraints, sets etc.

Anyway, in this first step it is also important to extract all features that are only important for this chapter.

## TASK

- Describe each file with only a few words
- Read and compare all files of the chapter {nice_topic}

### Report

- Write a structured and detailed summary that explains all important topics
- Explain the learning objectives of the chapter and how they are related to the summary

### Great Picture

- Finally name key features and how they can be compared with other MPC Topics

## Requirements

- Each topic is covered mostly once, although there are repetitions in the lecture
- The response must proper render math symbol in Markdown
"""
        data.load_prompt(prompt=prompt)
        printer.md(data.prompt)

        data.files = []
        printer.title("Files", style="bold white on blue")
        for file in data.forest.files:
            if file.topic == topic:
                logger.info(f"using {file.topic=} {file.name=}")
                data.files.append(file)

        for G in [
            Grok(data, Groks.G4FR),
            Grok(data, Groks.G4),
            # Gemini(data, Geminis.G3F),
        ]:
            printer.thunder(f"Launching {G.model}")

            DRYRUN = True
            # DRYRUN = False

            printer.print(f"{counter=}")
            counter += 1
            if not DRYRUN:
                try:
                    G.fire()
                except Exception as e:
                    logger.error(f"Problem with {G.model.unique} {topic}\n{e}")

        printer.thunder(f"Total: {counter=}")
        logger.info(f"Total: {counter=}")


if __name__ == "__main__":
    thunder()
