from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Literal

from loguru import logger
from pydantic import BaseModel, Field

from ..core.models import Models


class Tree(BaseModel):
    """Tree with id and file data for 1 nested folder"""

    id: str
    model: Models
    created_at: datetime = Field(default_factory=datetime.now)
    # TODO: status: (pending,processing,done,failed)

    tree_stem: str
    parent_path: Path
    full_response_path: Path | None  # backup path with all files

    usage: dict[str, str] = Field(default_factory=dict)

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

    def find_local_tree(
        self, local_path: Path, mode: Literal["father", "youngest"] = "father"
    ) -> Tree:
        candidates: list[Tree] = []
        for tree in self.trees.values():
            if tree.parent_path == local_path.parent:
                logger.debug("found tree in cwd:", tree)
                candidates.append(tree)

        final_tree: Tree

        match len(candidates):
            case 0:
                logger.error("No local tree in Forest!")
                raise FileNotFoundError("No match found of tree_stem with local_path")
            case 1:
                final_tree: Tree = candidates[0]
                logger.debug("found 1 root")
            case _:
                logger.info(f"using method: {mode=}")

        logger.debug(f"processing {len(candidates)} trees")
        match mode:  # 2 or more trees in sub folder
            case "father":
                for tree in candidates:
                    if tree.parent_path == tree.tree_stem:
                        final_tree: Tree = tree
                        logger.debug("found root")
            case "youngest":
                final_tree: Tree = max(
                    next(tree.created_at for tree in candidates)
                )  # TEST: does this work?
            case _:
                raise AttributeError(f"No matching {mode=}!")

        return final_tree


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
