from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Literal

from loguru import logger
from pydantic import BaseModel, Field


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


class File(BaseModel):
    name: str
    category: str
    topic: str

    local_path: Path

    x_id: str | None = None
    # NOTE: upload date? google delets after 48 hours
    g_uri: str | None = None
    g_mime_type: str | None = None

    @property
    def short_description(self):
        return f"[blue]{self.category}[/]-[green]{self.topic}[/]-[white]{self.local_path.name}[/]"


class Forest(BaseModel):
    """Top folder file with data of all trees and subtrees"""

    tree_file_path: Path  # the master tree file (stands and falls with the base)
    created_at: datetime = Field(default_factory=datetime.now)
    last_updated: datetime | None = None
    # the family tree of roots of sprouts from trees in forest
    trees: dict[str, Tree] = Field(default_factory=dict)

    # supporting documents
    files: list[File] = Field(default_factory=list)

    def save_state(self):
        """Save everything to json"""
        self.last_updated: datetime = datetime.now()
        self.tree_file_path.write_text(
            self.model_dump_json(indent=4, by_alias=True),
        )
        # TODO: inform about (active) files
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

    def update_files(self, file_dir, sort_method: str, from_empty_status=False):
        """Update base file registry with new files placed in folder, or empty current list first"""
        if from_empty_status:
            self.files: list[File] = []

        already_added: set[Path] = set(file.local_path for file in self.files)

        logger.info("Start adding files")

        match sort_method:
            case "folder_cat":  # INFO: rodyn, (gtc?)
                logger.info("using 'folder_cat'")
                for file_path in file_dir.rglob("*"):
                    if not file_path.is_file():
                        logger.info(f"Ignoring {file_path=}")
                        continue

                    local_path: Path = file_path.relative_to(file_dir)
                    if local_path in already_added:
                        # TODO: check if file not changed
                        continue

                    # NOTE: optimized for structure of rodyn
                    # idea is anyway to use TUI for handle stuff like this comfortable

                    splitted = local_path.name.split("-")

                    self.files.append(
                        File(
                            name=local_path.name,
                            category=local_path.parent.name,
                            topic="-".join(splitted[1:])
                            if len(splitted) > 1
                            else "General",
                            local_path=local_path,
                        )
                    )
                    logger.info(f"Added new file: {local_path}")

            case "section":
                logger.info("using 'section'")
                print(file_dir)
                for file_path in file_dir.iterdir():
                    local_path: Path = file_path.relative_to(file_dir)
                    if local_path in already_added:
                        # TODO: check if file not changed
                        continue

                    # NOTE: optimized for structure of rodyn
                    # idea is anyway to use TUI for handle stuff like this comfortable

                    splitted = local_path.name.split("_")
                    name = "-".join(splitted[1:]).strip(".pdf")

                    category = "General"
                    if "exercise" in name or "solution" in name:
                        category = "Exercise"

                    self.files.append(
                        File(
                            name=name,
                            category=category,
                            topic=splitted[0],
                            local_path=local_path,
                        )
                    )
                    logger.info(f"Added new file: {local_path}")

    def push_files(self, xai=False, google=False):
        pass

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
                # ERROR: fails if executed in .camp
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
