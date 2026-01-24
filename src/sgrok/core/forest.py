from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Literal

from loguru import logger
from pydantic import BaseModel, Field

from ..core.models import Models


class Tree(BaseModel):
    """Tree with id and file data for 1 prompt/answer pair
    evolves to nested folder root when selected to sprout"""

    id: str  # from response, most important value
    model: str  # NOTE: check Enum -> pydantic -> Enum
    created_at: datetime = Field(default_factory=datetime.now)

    # NOTE: status: (pending,processing,done,failed) ?

    # - - - From Prompt - - - #
    tree_stem: str

    # - - - From Response - - - #
    # token usage
    usage: dict[str, int] = Field(default_factory=dict)
    # backup path with all files
    full_response_path: Path | None  # absolute path that should not change

    # - so far OPTIONAL
    content: str | None = None  # for big loops without file system tree or forest
    # HACK:  content: Path | str ? probably never used both simultaniously
    content_path: Path | None = None  # for local work when file system matters most

    # - - - Family Tree, from file system or Forest - - - #
    ancestor: str = ""  # id, default "" for top folder (multiple roots possible)


class Forest(BaseModel):
    """Top folder file with data of all trees and subtrees"""

    tree_file_path: Path  # the master tree file (stands and falls with the base)
    created_at: datetime = Field(default_factory=datetime.now)
    last_updated: datetime | None = None
    # the family tree of roots of sprouts from trees in forest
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
        logger.info(f"Forest loaded with {len(forest.trees)} Trees")

        return forest

    def find_tree_by_path(self, sprout_path: Path) -> Tree | None:
        # WARNING: so far only with relative path in local folder (=file.stem)
        sprout_stem: str = sprout_path.stem
        for tree in self.trees.values():
            if tree.tree_stem == sprout_stem:
                return tree
        return None

    def find_local_root_tree(
        self,
        local_path: Path | None = None,
        mode: Literal["father", "youngest"] = "father",
    ) -> Tree | None:
        """Find root Tree of the current location in subfolders,
        top folder has no root Tree -> None"""

        local_path: Path = local_path or Path.cwd()
        logger.debug(f"{local_path=}")

        if local_path == self.tree_file_path.parent:
            logger.debug("Located in root directory, returning None")
            return None

        candidates: list[Tree] = []
        lookup_stem: str = str(local_path).split("/")[-1]
        logger.debug(f"{lookup_stem=}")

        for tree in self.trees.values():
            if tree.tree_stem == lookup_stem:
                logger.debug("found tree in cwd:", tree)
                candidates.append(tree)

        final_tree: Tree

        match len(candidates):
            case 0:
                logger.error("No local tree in Forest!")
                raise FileNotFoundError("No match found of tree_stem with local_path")
            case 1:
                logger.debug("found 1 root")
                final_tree: Tree = candidates[0]
                return final_tree
            case _:
                logger.info(f"using method: {mode=}")
                logger.debug(f"processing {len(candidates)} trees")
                raise FileNotFoundError(
                    "To much matches found of tree_stem with local_path"
                )

        # NOTE: later on multiple selections should be possible,
        # - f.e. last tree in flat/folder structure

        # match mode:  # 2 or more trees in sub folder
        #     case "father":
        #         for tree in candidates:
        #             if tree.parent_path == tree.tree_stem:
        #                 final_tree: Tree = tree
        #                 logger.debug("found root")
        #     case "youngest":
        #         final_tree: Tree = max(
        #             next(tree.created_at for tree in candidates)
        #         )
        #     case _:
        #         raise AttributeError(f"No matching {mode=}!")
        #
        # return final_tree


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
