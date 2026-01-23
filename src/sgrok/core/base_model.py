from abc import ABC
from typing import Any

from .data import DataManager
# from .models import Models


class Model(ABC):
    # data: DataManager
    # model: Models
    # client: Any
    # response

    def load_client(self, *args, **kwargs):
        # NOTE: maybe not (always) neccessary
        pass

    def fire(self):
        pass

    # # REMOVE: after fixed image
    #
    # def create_image(self):
    #     response = self.client.image.sample(
    #         image_format="base64",
    #         model=Groks.G2_I.api_name(),
    #          prompt=DataManager.read_prompt(),
    #     )
