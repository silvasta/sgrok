import os
from enum import Enum
from pathlib import Path

from dotenv import load_dotenv
from loguru import logger
from xai_sdk import Client
from xai_sdk.chat import Response, image, system, user
from xai_sdk.sync.chat import Chat

from .data_manager import DataManager
from .utils import print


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
            "total_tokens",
            "prompt_tokens",
            "prompt_text_tokens",
            "cached_prompt_text_tokens",
            "completion_tokens",
        ]
        if self not in {Groks.G41FNR, Groks.G4FNR}:
            # ignore for non-reasoning
            token += ["reasoning_tokens"]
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
            # "total_tokens": None,
            # "prompt_tokens": None,
            # NOTE: image tokens missing so far
            "prompt_text_tokens": "input",
            "cached_prompt_text_tokens": "cached",
            "completion_tokens": "output",
            "reasoning_tokens": "output",
        }
        return assignment[token_name]

    def calculate_single_usage(self, token_usage: dict[str, int]) -> float:
        """takes usage list from response, calculates price in dollar"""
        price_list: dict[str, float] = self.get_token_price()
        total_cost = 0
        total_token = 0
        for token_name in self.get_token_names():
            if token_name == "total_tokens":
                print(f"total token from list: {token_usage[token_name]}")
            elif token_name == "prompt_tokens":
                print(f"promp token from list: {token_usage[token_name]}")
            else:
                price_category: str = Groks.match_name_to_price_category(token_name)
                token_price: float = price_list[price_category]
                token: int = token_usage[token_name]
                if token_name == "prompt_text_tokens":
                    token -= token_usage["cached_prompt_text_tokens"]
                cost: float = token_price * token / 1_000_000
                total_cost += cost
                total_token += token
        print(f"{total_token=}")
        print(f"{total_cost=}")
        return total_cost


class sGrok:
    DM: DataManager
    client: Client
    chat: Chat
    response: Response
    model: Groks
    role: str

    def __init__(self, model: Groks, timeout: int = 3600, role=None):
        self.DM = DataManager()
        self.load_client(timeout)
        self.model = model
        self.load_chat()
        self.attach_role(role)
        self.load_prompt()

    def load_client(self, timeout):
        load_dotenv()
        self.client = Client(api_key=os.getenv(key="XAI_API_KEY"), timeout=timeout)
        logger.debug(f"client loaded with api key, timeout set to: {timeout}")

    def load_chat(self):
        api_model: str = self.model.get_api_name()
        self.chat = self.client.chat.create(model=api_model)
        print(api_model, style="cyan")
        print("...succesfully created chat!", style="green")

    def attach_role(self, role):
        # TODO: role selection
        # - pick from {global|local folder}, cli arg?
        # - leave empty
        # - how to add as argument? total paths??
        # - file type handling
        if role is None:
            role = self.DM.pick_from_folder(self.DM.config.role_path)
            role = f"{role}.txt"
        role_description = self.DM.read_system_role(role)
        logger.info("role:", role, style="blue")
        self.chat.append(system(role_description))

    def load_prompt(self):
        prompt: str = self.DM.read_prompt()
        print("prompt:", style="blue")
        print(prompt)
        self.chat.append(user(prompt))

    def add_image_to_prompt(self, image_path: Path):
        base64_image = DataManager.encode_image(image_path)
        self.chat.append(
            user(image(image_url=f"data:image/jpeg;base64,{base64_image}"))
        )

    def fire(self):
        print("send API request now!", style="green")
        self.response = self.chat.sample()

        #  HACK: response.id
        # chat = client.chat.create(model="grok-4", store_messages=True)
        # chat = client.chat.create( model="grok-4", previous_response_id=response.id, store_messages=True,)
        print(self.response.content)
        print(self.response.usage)

    def create_image(self):
        # TODO: image/text combinatins
        self.response = self.client.image.sample(  # ty:ignore
            image_format="base64",
            model=Groks.G2_I.api_name(),
            prompt=DataManager.read_prompt(),
        )
        # FIX: image creation
        # DataManager.decode_image(response.image)

    def process_response(self):
        print("results written to:", style="cyan")
        # MOVE: I/O to datamanger?
        # - only call functions from here

        # content
        content_file_path: Path = DataManager.get_content_file_path(self.role.name)
        with open(content_file_path, "a") as f:
            f.write(self.response.content)
        print(content_file_path)
        # usage
        usage_file_path: Path = DataManager.get_usage_file_path(self.model.name)
        with open(usage_file_path, "a") as f:
            f.write(str(self.response.usage))
        print(usage_file_path)

        full_respones_path = DataManager.full_respones_path
        with open(full_respones_path, "a") as f:
            # WARN: needs some conversion
            f.write(str(self.response))
        print(full_respones_path)

    def rotate_prompt(self):
        prompt = DataManager.promp_file_name
        move_path = DataManager.rotated_prompt
        prompt.rename(move_path)
        prompt.touch()

    # REMOVE: after fixed image
    # def create_image(self):
    #     response = self.client.image.sample(
    #         image_format="base64",
    #         model=Groks.G2_I.api_name(),
    #         prompt=DataManager.read_prompt(),
    #     )
    #     output_path: Path = self.conversation / f"{self.timestamp}_response.png"
    #     DataManager.decode_image(response.image, output_path)
