import json
from enum import Enum
from pathlib import Path

from loguru import logger

from ..utils.config import ConfigManager


class Groks(Enum):
    G41FR = "G41FR"
    G41FNR = "G41FNR"
    GCF1 = "GCF1"
    G4FR = "G4FR"
    G4FNR = "G4FNR"
    G4 = "G4"

    def get_api_name(self):
        """full name used for api response"""
        return {
            Groks.G41FR: "grok-4-1-fast-reasoning",
            Groks.G41FNR: "grok-4-1-fast-non-reasoning",
            Groks.GCF1: "grok-code-fast-1",
            Groks.G4FR: "grok-4-fast-reasoning",
            Groks.G4FNR: "grok-4-fast-non-reasoning",
            Groks.G4: "grok-4-0709",
        }[self]

    def get_token_names(self):
        """returns list with token describing names expected from response"""
        # TODO: check
        token: list[str] = [
            "totalTokens",
            "promptTokens",
            "promptTextTokens",
            "cachedPromptTextTokens",
            "completionTokens",
        ]
        if self not in {Groks.G41FNR, Groks.G4FNR}:
            # ignore for non-reasoning
            token += ["reasoningTokens"]
        return token

    def get_token_price(self) -> dict[str, float]:
        """loads price list depending on model"""
        # prices from 20.11.25, price for 1 million token
        fast: dict[str, float] = {"input": 0.2, "cached": 0.05, "output": 0.5}
        code: dict[str, float] = {"input": 0.2, "cached": 0.02, "output": 1.5}
        main: dict[str, float] = {"input": 3.0, "cached": 0.75, "output": 15}
        match self:
            case Groks.G41FR | Groks.G41FNR | Groks.G4FR | Groks.G4FNR:
                return fast
            case Groks.GCF1:
                return code
            case Groks.G4:
                return main

    def match_name_to_price_category(token_name: str) -> str:
        """matches name from response to price list name"""
        assignment: dict[str, str] = {
            # "totalTokens" =None,
            # "promptTokens"=None,
            # TODO: image token
            "promptTextTokens": "input",
            "cachedPromptTextTokens": "cached",
            "completionTokens": "output",
            "reasoningTokens": "output",
        }
        return assignment[token_name]

    def calculate_single_usage(self, token_usage: dict[str, int]) -> tuple[float, int]:
        """takes usage list from response, calculates price in dollar"""
        price_list: dict[str, float] = self.get_token_price()
        total_cost = 0
        total_token = 0
        for token_name in self.get_token_names():
            # FIX: better solution for (missing) token
            if token_name == "totalTokens":
                print(f"total token from list: {token_usage[token_name]}")
            elif token_name == "promptTokens":
                print(f"prompt token from list: {token_usage[token_name]}")
            else:
                price_category: str = Groks.match_name_to_price_category(token_name)
                token_price: float = price_list[price_category]
                token: int = token_usage.get(token_name, 0)
                if token_name == "promptTextTokens":
                    cached_text_token: int = token_usage.get(
                        "cachedPromptTextTokens", 0
                    )
                    print(f"prompt text token from list: {token}")
                    print(f"cached text token from list: {cached_text_token}")
                    token -= cached_text_token
                cost: float = token_price * token / 1_000_000
                total_cost += cost
                total_token += token
        print(f"{total_token=}")
        print(f"{total_cost=}")
        return total_cost, total_token


def load_and_calculate_single_usage(usage_path: Path) -> tuple[float, int]:
    """loads usage json from path and throws in calculator"""
    model = Groks()
    logger.debug(f"load {model} for {usage_path.name}")
    with open(usage_path, "r") as f:
        file = json.load(f)
    cost, token = model.calculate_single_usage(file)
    return cost, token


def calculate_folder_usage(folder_path: Path = Path.cwd()) -> tuple[float, int]:
    """grab all json in folder and calculate single usage"""
    total_cost: float = 0
    total_token: int = 0
    usage_count = 0
    for file_path in folder_path.glob("*.json"):
        cost, token = load_and_calculate_single_usage(file_path)
        total_cost += cost
        total_token += token
        usage_count += 1
    print()
    print("usage per folder")  # , style="bold white on cyan")
    print(f"{total_token=}")  # , style="bold cyan on white")
    print(f"{total_cost=:.3f}")
    print(f"{usage_count=}")
    return total_cost, total_token


def calculate_local_usage(folder_path: Path = Path.cwd()) -> tuple[float, int]:
    # TODO: usage
    # - find base root
    # - find usage from base root
    if len(list(folder_path.glob("*.json"))) == 0:
        print("no usage files in current folder")  # , style="yellow")
    if (folder_path / "usage").is_dir():
        print("found usage folder")  # , style="green")
        folder_path = folder_path / "usage"
    return calculate_folder_usage(folder_path)


def calculate_global_usage() -> tuple[float, int]:
    """grab global usage path and run local folder usage calculation"""
    global_usage_path = ConfigManager(only_paths=True).usage_path
    return calculate_folder_usage(global_usage_path)
