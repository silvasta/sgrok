from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any

from loguru import logger

from ..utils.config import ConfigManager
from ..utils.print import printer
from .forest import File


class FileUploader(ABC):
    client: Any

    @abstractmethod
    def upload_local_file(self, file: File, base_path: Path):
        pass

    @abstractmethod
    def show_all_files(self):
        pass

    @abstractmethod
    def delete_all_uploaded_files(self):
        pass


class GoogleUploader(FileUploader):
    def __init__(self):
        from google.genai import Client

        self.client = Client(api_key=ConfigManager.from_env(key="GEMINI_API_KEY"))

    def upload_local_file(self, file: File, base_path: Path):
        path = str(base_path / file.local_path)
        online_file: Any = self.client.files.upload(file=path)

        file.g_uri = online_file.uri
        file.g_mime_type = online_file.mime_type
        logger.success(f"File uploaded: {online_file.name}")

    def show_all_files(self):
        files: Any = self.client.files.list()
        printer.print(files)
        try:
            printer.success(f"Total: {len(files)}")
        except Exception as e:
            logger.error(f"Not possible to get length: {e}")

    def delete_all_uploaded_files():
        # NOTE: Google: delete uploaded, altough... automatic in 48 hours
        pass


class XaiUploader(FileUploader):
    def __init__(self):
        from xai_sdk import Client

        self.client = Client(api_key=ConfigManager.from_env(key="XAI_API_KEY"))

    def upload_local_file(self, file: File, base_path: Path):
        path = str(base_path / file.local_path)
        online_file: Any = self.client.files.upload(path)

        file.x_id: str = online_file.id
        logger.success(f"File uploaded: {online_file.name}")

    def show_all_files(self):
        files: Any = self.client.files.list()
        printer.print(files)
        try:
            printer.success(f"Total: {len(files.data)}")
            for file in files.data:
                printer.md(f"{file.filename}\n{file.id}\n")
        except Exception as e:
            logger.error(f"Not possible to get length: {e}")

    def delete_all_uploaded_files(self):
        files: Any = self.client.files.list()
        logger.info("Start deleting files")
        try:
            n_deleted = 0
            for file in files.data:
                delete_response: Any = self.client.files.delete(file.id)
                printer.print(f"Deleting File: {file.filename}")
                if delete_response.deleted:
                    logger.info(f"Deleted: {delete_response.id}")
                    n_deleted += 1
                else:
                    logger.error(f"Problem deleting: {delete_response.id}")
            printer.success(f"Deleted {n_deleted} of {len(files.data)}")
        except Exception as e:
            logger.error(f"Not possible to delete files:\n{e}")
