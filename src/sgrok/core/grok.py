import json
import os
from enum import Enum
from pathlib import Path

from dotenv import load_dotenv
from google.protobuf import json_format
from loguru import logger
from xai_sdk import Client
from xai_sdk.chat import Response, image, system, user
from xai_sdk.sync.chat import Chat

from ..utils.config_manager import ConfigManager
from ..utils.data_manager import DataManager
from ..utils.print import printer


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
            # NOTE: image tokens missing so far
            "promptTextTokens": "input",
            "cachedPromptTextTokens": "cached",
            "completionTokens": "output",
            "reasoningTokens": "output",
        }
        return assignment[token_name]

    def calculate_single_usage(self, token_usage: dict[str, int]) -> tuple[float, int]:
        """takes usage list from response, calculates price in dollar"""
        # TODO: print / log somehow from config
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
    model_name = DataManager.get_model_name_from_usage_file_path(usage_path)
    model = Groks(model_name)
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


class sGrok:
    DM: DataManager
    model: Groks
    client: Client
    chat: Chat
    role: str
    response: Response

    def __init__(self, model: Groks, timeout: int = 3600, role=None):
        self.DM = DataManager()
        self.model = model
        self.load_client(timeout)
        self.load_chat()
        self.attach_role(role)

    def load_client(self, timeout):
        load_dotenv()
        self.client = Client(api_key=os.getenv(key="XAI_API_KEY"), timeout=timeout)
        logger.debug(f"client loaded with api key, timeout set to: {timeout}")

    def load_chat(self):
        api_model: str = self.model.get_api_name()
        #  HACK: response.id
        # chat = client.chat.create(model="grok-4", store_messages=True)
        # chat = client.chat.create( model="grok-4", previous_response_id=response.id, store_messages=True,)
        self.chat = self.client.chat.create(model=api_model)
        print(api_model, style="cyan")
        print("...succesfully created chat!", style="green")

    def attach_role(self, role):
        # HACK: dont attach when?
        role_description = self.DM.load_system_role(role)
        self.chat.append(system(role_description))

    def load_prompt(self):
        prompt: str = self.DM.load_prompt()
        self.chat.append(user(prompt))

    def add_image_to_prompt(self, image_path: Path):
        base64_image = DataManager.encode_image(image_path)
        self.chat.append(
            user(image(image_url=f"data:image/jpeg;base64,{base64_image}"))
        )

    def last_check(self):
        """show prompt, ok or reload until fine or exit"""
        ready = False
        while not ready:
            self.load_prompt()
            print(f"model is: {self.model}")
            print("last check before deployment", style="red")
            command: str = input("type 'ok' to launch, 'r' to reload: ")
            if command == "ok":
                ready = True
            elif command == "r":
                continue
            else:
                print("see you when prompt and command chain is ready!", style="cyan")
                return

    def fire(self, ready=False):
        """prepare and execute text prompt"""
        if not ready:
            self.last_check()
        self.DM.rotate_prompt()
        print("send API request now!", style="green")
        self.response = self.chat.sample()
        self.process_response()

    def send_image(self, image_paths: list[Path], ready=False):
        """prepare and execute prompt with image sending"""
        for image_path in image_paths:
            if not image_path.is_file():
                logger.error(f"Invalid image path argument! {image_path}")
                # TODO: raise error?
                return
            self.add_image_to_prompt(image_path)
            print("Image added to chat:", end=" ", style="blue")
            print(image_path, style="green")
        print()
        # OPTIMIZE: same as fire(), somehow combine and refractor only neccessary
        if not ready:
            self.last_check()
        self.DM.rotate_prompt()
        print("send API request now!", style="green")
        self.response = self.chat.sample()
        self.process_response()
        logger.debug("succesfully sent images!")

    def process_response(self):
        content = self.response.content
        print("   response content:   ", style="bold cyan on white")
        print(content)
        # transform protocol buffer to dict
        usage: str = json_format.MessageToJson(self.response.usage)
        try:
            # TEST: so far just empty dict... {}
            # Assuming self.response has serializable attributes
            full_dict = {
                k: v
                for k, v in vars(self.response).items()
                # TEST: if not k.startswith("_")
            }
            print(full_dict)
            full_response = json.dumps(
                full_dict, default=str, indent=2
            )  # 'default=str' handles non-JSON types
            print(full_response)
            with open("full-response_dict.json", "w") as f:
                f.write(full_response)
        except Exception as e:
            logger.error(f"Failed to serialize response as dict: {e}")
        # REMOVE: old full_response (after new works!)
        full_response: str = str(self.response)
        with open("full-response_str.json", "w") as f:
            f.write(full_response)
        # save results
        print("results written to:", style="cyan")
        for path, data in zip(
            [
                self.DM.get_content_file_path(absolute=False),
                self.DM.get_local_usage_file_path(self.model),
                self.DM.get_global_usage_file_path(self.model),
                self.DM.get_full_response_file_path(),
            ],
            [
                content,
                usage,
                usage,
                full_response,
            ],
        ):
            # NOTE: use polar to process and store? maybe parquet
            with open(path, "w") as f:
                f.write(data)
            print(path, style="green")
        # calculate usage for display
        usage_dict: dict = json_format.MessageToDict(self.response.usage)
        self.model.calculate_single_usage(usage_dict)

    # FIX: image creation
    # - image/text combinatins
    # def create_image(self):
    #     self.response = self.client.image.sample(  # ty:ignore
    #         image_format="base64",
    #         model=Groks.G2_I.api_name(),
    #         prompt=DataManager.read_prompt(),
    #     )
    #   DataManager.decode_image(response.image)

    # REMOVE: after fixed image
    # def create_image(self):
    #     response = self.client.image.sample(
    #         image_format="base64",
    #         model=Groks.G2_I.api_name(),
    #         prompt=DataManager.read_prompt(),
    #     )
    #     output_path: Path = self.conversation / f"{self.timestamp}_response.png"
    #     DataManager.decode_image(response.image, output_path)
