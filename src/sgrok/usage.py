from .data_manager import DataManager, sRole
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

    return dict(sorted_list)


def total_token():
    # NOTE: model needs to be there! and price per token per model
    tokens = load_all_usage()
    for key, val in tokens.items():
        print(key, end=": ", style="yellow")
        print(val, style="bold cyan")


def calculate_single(usage_name: str):
    # NOTE: combine with load_all_usage and splitt!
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

    possible_tags = [
        # TODO: token name process
        # - missing?
        # - assert prompt (text + image) token
        "total_tokens",
        "prompt_text_tokens",
        "prompt_tokens",
        "completion_tokens",
        "reasoning_tokens",
        "cached_prompt_text_tokens",
    ]
    total_token: int = usage["total_tokens"]

    match model:
        # HACK: model classes, implement this there
        case "G4":
            tags: dict = {
                "cached_prompt_text_tokens": 0.75 - 3,
                "prompt_text_tokens": 3,
                # "prompt_tokens",
                "completion_tokens": 15,
                "reasoning_tokens": 15,
            }
            cost, tokens = calculate_model_token(tags, usage)
            print(f"total token - sum should be zero: {total_token - tokens}")
        case "G4_FR":
            tags: dict = {
                "cached_prompt_text_tokens": 0.05 - 0.2,
                "prompt_text_tokens": 0.2,
                # "prompt_tokens",
                "completion_tokens": 0.5,
                "reasoning_tokens": 0.5,
            }
            cost, tokens = calculate_model_token(tags, usage)
        case "G4_FNR":
            tags: dict = {
                "cached_prompt_text_tokens": 0.05 - 0.2,
                "prompt_text_tokens": 0.2,
                # "prompt_tokens",
                "completion_tokens": 0.5,
                "reasoning_tokens": 0.5,
            }
            cost, tokens = calculate_model_token(tags, usage)
        case "G3":
            tags: dict = {
                "cached_prompt_text_tokens": 0.75 - 3,
                "prompt_text_tokens": 3,
                # "prompt_tokens",
                "completion_tokens": 15,
                "reasoning_tokens": 15,
            }
            cost, tokens = calculate_model_token(tags, usage)
        case "G2_I":
            print("not implemented G2_I")
            cost, tokens = 0, 0
        case "G1_CF":
            tags: dict = {
                "cached_prompt_text_tokens": 0.02 - 0.2,
                "prompt_text_tokens": 0.2,
                # "prompt_tokens",
                "completion_tokens": 1.5,
                "reasoning_tokens": 1.5,
            }
            cost, tokens = calculate_model_token(tags, usage)
        case _:
            print(f"Model mismatch! {model}")
            cost, tokens = 0, 0

    print(f"{cost=}")
    print(f"{tokens=}")
    # NOTE: return something?


def calculate_model_token(tags: dict[str, float], usage: dict[str, int]):
    cost: float = 0
    tokens: int = 0
    for tag, price in tags.items():
        token: int = usage[tag]
        cost += token * price / 1_000_000
        tokens += token
    return cost, tokens
