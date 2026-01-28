import re
from collections import defaultdict
from dataclasses import dataclass

from loguru import logger

from sgrok.core.data import DataManager
from sgrok.core.executor import launch_async, launch_sequential
from sgrok.core.models import Groks
from sgrok.utils.print import printer

from sgrok.core.grok import Grok


def main(files):
    thunder(files)
    # get_ids_by_topic(files)


def thunder(files):
    """Send request for summary correction"""
    data: DataManager = DataManager()
    data.load_forest()
    data.load_prompt()

    role = """You are an expert in Game Theory,
you know which topics are relevant for summaries and exams
and you have the ability to pack a lot of information into a compact text"""

    data.load_system_role(role_text=role)
    logger.info(f"{role=}")

    models = []

    printer.title("Files", style="bold white on blue")
    for file in files:
        if file.category in ("Exam", "Tex"):
            data.xai_files.append(file.x_id)

    printer.print(f"{data.xai_files=}")
    models.append(Grok(data, Groks.G4, reasoning_effort="high"))

    logger.info(f"{len(models)} in pipeline!")

    printer.thunder(f"{len(models)} Models ready for Thunder!")

    DRYRUN = True
    DRYRUN = False

    launch_sequential(models, DRYRUN)


def pipeline_1(files):
    """Send 1 request per pair of Lecture/Exercise/{Solution}/Tex trough pipeline"""
    data: DataManager = DataManager()
    data.load_forest()
    data.load_prompt()

    role = """You are an expert in Game Theory,
you know which topic is relevant for a summary
and you have the ability to pack a lot of information into a compact text"""

    data.load_system_role(role_text=role)
    logger.info(f"{role=}")

    models = []

    for topic in get_ids_by_topic(files):
        data.xai_files: list[str] = [file.x_id for file in topic]
        topic_name = "-".join(
            topic[-1]
            .file_name.strip(".pdf")
            .strip("with-proofs")
            .strip("filled-blank")
            .split("-")[1:]
        )
        models.append(Grok(data, Groks.G4, reasoning_effort="high", topic=topic_name))
        logger.info(f"Added {topic_name=}")

    logger.info(f"{len(models)} in pipeline!")
    printer.thunder(f"{len(models)} Models ready for Thunder!")

    DRYRUN = False

    launch_async(models, DRYRUN)


@dataclass
class LocalFile:
    x_id: str
    file_name: str
    category: str

    @property
    def topic(self):
        self.file_name
        if num := get_num(self.file_name):
            return f"C{num}"
        else:
            return "A"


def get_num(file_name: str) -> int | None:
    """As defined above."""
    match = re.match(r"^([ELT])(\d+)", file_name)
    if match:
        return int(match.group(2))
    else:
        logger.warning(f"Unable to extract number from file name: {file_name}")


def group_by_topic(files: list[LocalFile]) -> dict:
    """Groups and displays LocalFile objects by their topic"""

    groups: defaultdict = defaultdict(list)
    for file in files:
        groups[file.topic].append(file)

    for group in sorted(groups.keys()):
        print(f"\nCategory: {group}")
        for file in groups[group]:
            print(f"  - ID: {file.x_id}, Name: {file.file_name}")

    return groups


def get_ids_by_topic(files):
    groups: dict[str, list[LocalFile]] = group_by_topic(files)
    topics: list[list[LocalFile]] = []
    for topic in [f"C{i}" for i in range(1, 11)]:
        files: list[LocalFile] = []
        for file in groups[topic]:
            files.append(file)
        topics.append(files)
    return topics


files: list[LocalFile] = [
    LocalFile(
        "file_44633345-b356-4384-b560-9bb5a1271c4c",
        "E1-exercises-static-games-with-solutions.pdf",
        "Exercise",
    ),
    LocalFile(
        "file_af7f2d11-567d-42d9-8c6a-64a665368492",
        "E2-exercises-zero-sum-game-with-solutions.pdf",
        "Exercise",
    ),
    LocalFile(
        "file_a3c13e15-8978-49bc-a518-c56f189e809c",
        "E3-exercises-auctions-with-solutions.pdf",
        "Exercise",
    ),
    LocalFile(
        "file_ac23bf51-efb6-4b27-a6a9-495d6ebe5ee8",
        "E4-exercises-potential-games.pdf",
        "Exercise",
    ),
    LocalFile(
        "file_095cb099-f8f0-4cc4-9383-2745e5b69a63",
        "E4-solution-potential-games.pdf",
        "Exercise",
    ),
    LocalFile(
        "file_10d1e08a-683e-457e-94a4-e54ecae11ee5",
        "E5-exercises-convex-games.pdf",
        "Exercise",
    ),
    LocalFile(
        "file_f48d21aa-69ce-4ff8-89d1-49dfeb4590f0",
        "E5-solutions-convex-games.pdf",
        "Exercise",
    ),
    LocalFile(
        "file_42ac77f5-e917-4b4f-84d9-88572ae16e43",
        "E6-exercises-stackelberg-games.pdf",
        "Exercise",
    ),
    LocalFile(
        "file_2fde4c4c-74c1-4d43-b50b-d5ee306f7c5b",
        "E6-solutions-stackelberg-games.pdf",
        "Exercise",
    ),
    LocalFile(
        "file_0d8262a9-2017-4722-a1d3-a8f324e44be8",
        "E7-exercises-repeated-games-with-solutions.pdf",
        "Exercise",
    ),
    LocalFile(
        "file_e7fcb806-840f-4390-bfe6-ce67a5620a70",
        "E8-exercises-multistage-games-with-solutions.pdf",
        "Exercise",
    ),
    LocalFile(
        "file_aa3a926f-3bd5-4818-b2da-6544d864847b",
        "E9-exercises-dynamic-games-with-solutions.pdf",
        "Exercise",
    ),
    LocalFile(
        "file_e2f4504b-1795-489b-83ca-5b0cd7e4d7f1",
        "L1-static-games-filled-blanks.pdf",
        "Lecture",
    ),
    LocalFile(
        "file_c6bd08b8-3753-4dd2-ba4e-7132a24ffd8d",
        "L2-zero-sum-games-with-proofs.pdf",
        "Lecture",
    ),
    LocalFile(
        "file_5c1e0d36-92c3-49cd-ba03-c607703d8ebe",
        "L3-auctions-with-proofs.pdf",
        "Lecture",
    ),
    LocalFile(
        "file_0e58f910-ec3c-4c5b-bab6-8df705f8cc09",
        "L4-potential-games-with-proofs.pdf",
        "Lecture",
    ),
    LocalFile(
        "file_6eb2933e-d3d2-4bc4-a7f3-a3f5c331539f",
        "L5-convex-games-with-proofs.pdf",
        "Lecture",
    ),
    LocalFile(
        "file_bf09cdbd-b5a4-4360-a8b3-697a264a941b",
        "L6-stackelberg-games-with-proofs.pdf",
        "Lecture",
    ),
    LocalFile(
        "file_6f85f149-73cf-4377-8025-6dd09659e8ca",
        "L7-repeated-games-with-proofs.pdf",
        "Lecture",
    ),
    LocalFile(
        "file_12d4089f-15bb-4792-8ecc-32684e98f2ad",
        "L8-multistage-games-with-proofs.pdf",
        "Lecture",
    ),
    LocalFile(
        "file_fcb7a814-77eb-4a8d-a8c4-8f25a38f33e8",
        "L9-dynamic-games.pdf",
        "Lecture",
    ),
    LocalFile(
        "file_dc219bc7-8b19-49ca-bea4-e01fc6bfc393",
        "L10-stochastic-games.pdf",
        "Lecture",
    ),
    LocalFile(
        "file_9aa36290-9eb3-4141-8337-276f2d718fca",
        "past-exams_february-2024.pdf",
        "Exam",
    ),
    LocalFile(
        "file_82979ae9-2757-42a2-8d13-65f33b11e77a",
        "past-exams_february-2025.pdf",
        "Exam",
    ),
    LocalFile(
        "file_fdb0e741-a16d-4521-be54-a34461a26a06", "T10-stochastic-games.tex", "tex"
    ),
    LocalFile(
        "file_82ca91fe-f169-4bb3-b15d-c3338d0a89a8", "T1-static-games.tex", "tex"
    ),
    LocalFile(
        "file_44ea16c3-d888-488f-8d49-3df83feb8777", "T2-zero-sum-games.tex", "tex"
    ),
    LocalFile("file_996f1b80-2ca5-445c-8c17-15f744ac72ef", "T3-auctions.tex", "tex"),
    LocalFile(
        "file_2e4eb43c-51fa-4685-83e1-45b5c6593eac", "T4-potential-games.tex", "tex"
    ),
    LocalFile(
        "file_5da80446-fa9d-4503-a291-008b46541a8a", "T5-convex-games.tex", "tex"
    ),
    LocalFile(
        "file_bf5b17e9-b253-4208-972c-34222e57a282", "T6-stackelberg-games.tex", "tex"
    ),
    LocalFile(
        "file_77e208ba-6c76-4739-8e32-9511f0a13204", "T7-repeated-games.tex", "tex"
    ),
    LocalFile(
        "file_3e4cbea9-d4e7-4225-ba0b-e899693de06c", "T8-multistage-games.tex", "tex"
    ),
    LocalFile(
        "file_b7480f75-75f3-497c-b576-bd456db8b4cb",
        "T9-linear-quadratic-games.tex",
        "tex",
    ),
    LocalFile(
        "file_9173a7bf-23b4-4038-90af-353deea6a666",
        "convex-games.tex",
        "Tex",
    ),
    LocalFile(
        "file_837170ba-f71e-4489-af64-aebd2cb63125",
        "zero-sum-games.tex",
        "Tex",
    ),
    LocalFile(
        "file_60fbf08b-57ce-45b6-8c13-01ef4ed30cb6",
        "repeated-games.tex",
        "Tex",
    ),
    LocalFile(
        "file_edae96c8-0c86-44b1-b296-3c1228e759e0",
        "multistage-games.tex",
        "Tex",
    ),
    LocalFile(
        "file_4b9604c6-ca52-4516-acf3-cafdeb296a51",
        "potential-games.tex",
        "Tex",
    ),
    LocalFile(
        "file_18c62e65-e782-4977-b14c-307e4f101a7d",
        "static-games.tex",
        "Tex",
    ),
    LocalFile(
        "file_19398d83-1cb0-4763-b77d-c8074e7af4e1",
        "stackelberg-games.tex",
        "Tex",
    ),
    LocalFile(
        "file_e6619755-80d6-44a8-8a9d-7e2f0ecda8ee",
        "auctions.tex",
        "Tex",
    ),
    LocalFile(
        "file_d38924d8-447a-4325-9140-2473cd06ef26",
        "stochastic-games.tex",
        "Tex",
    ),
    LocalFile(
        "file_a0865671-2f39-4e9a-a04a-560cf535a704",
        "linear-quadratic-games.tex",
        "Tex",
    ),
]
if __name__ == "__main__":
    main(files)
