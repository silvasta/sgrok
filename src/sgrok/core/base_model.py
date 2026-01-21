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
