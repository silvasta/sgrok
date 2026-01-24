from abc import ABC, abstractmethod
from typing import Any

from .data import DataManager
from .models import Models


class Model(ABC):
    # - - - __init__ - - - #
    model: Models
    data: DataManager
    # - - - load_client - - - #
    client: Any
    chat: Any
    # response

    @abstractmethod
    def load_client(self, *args, **kwargs):
        """Complete authentification and create Client object"""
        pass

    @abstractmethod
    def prepare_chat(self, *args, **kwargs):
        pass

    @abstractmethod
    def fire(self):
        pass

    @abstractmethod
    def process_response(self):
        pass
