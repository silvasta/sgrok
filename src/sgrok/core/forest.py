from contextlib import contextmanager
from datetime import datetime

from pathlib import Path
from loguru import logger
from pydantic import BaseModel, Field

from ..core.models import Geminis, Groks, Models


class Tree(BaseModel):
    """Tree with id and file data for 1 nested folder"""

    id: str
    model: Models
    created_at: datetime = Field(default_factory=datetime.now)
    # TODO: status: (pending,processing,done,failed)

    prompt_path: Path
    answer_path: Path | None  # NOTE: = None?

    # family tree
    ancestor: str = ""  # id, default "" for top folder (multiple roots possible)
    descendant: list[str] = []


class Forest(BaseModel):
    """Top folder file with data of all trees and subtrees"""

    tree_file_path: Path  # the master tree file (stands and falls with the base)
    created_at: datetime = Field(default_factory=datetime.now)
    last_updated: datetime | None = None
    # the family tree of roots of trees in forest
    trees: dict[str, Tree] = Field(default_factory=dict)

    def save_state(self):
        """Save everything to json"""
        self.last_updated: datetime = datetime.now()
        self.tree_file_path.write_text(
            self.model_dump_json(indent=4, by_alias=True),
        )
        logger.info(f"Forest saved with {len(self.trees)} Trees")

    @classmethod
    def load_state(cls, tree_file_path: Path) -> "Forest":
        """Reconstruct the Trees and build the Forest"""
        logger.info("Load Forest from json")

        if not tree_file_path.exists():
            logger.error("No tree file at given path!")
            raise AttributeError(f"Invalid {tree_file_path=}")

        forest: "Forest" = cls.model_validate_json(tree_file_path.read_text())
        logger.info(f"Loaded {len(forest.trees)=} Trees to Forest")

        return forest


@contextmanager
def loaded_forest(path: Path):
    logger.debug("loading forest")
    try:
        forest: Forest = Forest.load_state(path)
        logger.debug("yielding forest")
        yield forest
    finally:
        forest.save_state()
        logger.debug("finally context ended")
