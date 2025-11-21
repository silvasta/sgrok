from .data_manager import DataManager
from collections import defaultdict

from .utils import print


def load_all_usage() -> dict:
    """
    loads all usage.txt and reads all values
    count and prints them and returns sorted dict
    """
    # NOTE: use polar to process and store? maybe parquet
    result = defaultdict(int)
    # load and count each category
    for i, file in enumerate(DataManager.usage_path.glob("*")):
        with open(file) as f:
            text = f.readlines()
        for line in text:
            parts = line.split(":")
            key = parts[0].strip()
            value = int(parts[1].strip())
            result[key] += value
    # sort them by amount of token per category
    sorted_list = sorted(result.items(), key=lambda item: item[1], reverse=True)
    # MOVE: do this calculation somewhere else and proper
    total = sorted_list[0][1]
    print(f"{total=}")
    sum = 0
    for x in sorted_list[1:]:
        sum += x[1]
        print(x[0], "=", x[1])
    print(f"{sum=}")
    print()

    tokens = dict(sorted_list)
    # HACK: use (similar to) this for print usage
    for key, val in tokens.items():
        print(key, end=": ", style="yellow")
        print(val, style="bold cyan")


def calculate_single(usage_name: str):
    # REMOVE: deconcating txt file with usage,
    # - create new better structure!
    usage: defaultdict[str, int] = defaultdict(int)
    file = DataManager.usage_path / usage_name
    with open(file) as f:
        text = f.readlines()
    for line in text:
        parts = line.split(":")
        key = parts[0].strip()
        value = int(parts[1].strip())
        usage[key] += value
    print(usage)
    # TODO: de-concenate string, or new concept
    # - data manager file management
    # - create name and also backwards
    cut_string = usage_name.split("_")
    conversation = cut_string[0]
    model = "_".join(cut_string[1:-2])
    date, time = cut_string[-2], cut_string[-1]
