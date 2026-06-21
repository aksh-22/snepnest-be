import re
from pathlib import Path

import numpy as np

from app.clip_engine.model import EMBED_DIM

CATEGORY_NAME_PATTERN = re.compile(r"^[a-zA-Z0-9_-]+$")
REFERENCES_DIR = Path("references")


class ReferenceManager:
    def __init__(self, references_dir: Path = REFERENCES_DIR) -> None:
        self.references_dir = references_dir

    def _validate_category_name(self, category_name: str) -> str:
        name = category_name.strip()
        if not name:
            raise ValueError("category_name cannot be empty")
        if not CATEGORY_NAME_PATTERN.match(name):
            raise ValueError(
                "category_name must contain only letters, numbers, underscores, and hyphens"
            )
        return name

    def _category_path(self, category_name: str) -> Path:
        return self.references_dir / f"{category_name}.npy"

    def _validate_embedding_array(self, array: np.ndarray, source: str) -> np.ndarray:
        if array.ndim != 2 or array.shape[1] != EMBED_DIM:
            raise ValueError(
                f"{source} has invalid shape {array.shape}; expected (*, {EMBED_DIM})"
            )
        return np.asarray(array, dtype=np.float32)

    def load_category_embeddings(self, category_name: str) -> np.ndarray | None:
        path = self._category_path(category_name)
        if not path.exists():
            return None
        return self._validate_embedding_array(np.load(path), f"Reference file {path.name}")

    def load_all_embeddings(self) -> dict[str, np.ndarray]:
        if not self.references_dir.exists():
            return {}

        references: dict[str, np.ndarray] = {}
        for path in sorted(self.references_dir.glob("*.npy")):
            category_name = path.stem
            references[category_name] = self._validate_embedding_array(
                np.load(path), f"Reference file {path.name}"
            )
        return references

    def append_embeddings(
        self, category_name: str, embeddings: list[list[float]]
    ) -> tuple[str, int, np.ndarray]:
        name = self._validate_category_name(category_name)
        if not embeddings:
            raise ValueError("At least one embedding is required")

        new_array = np.asarray(embeddings, dtype=np.float32)
        if new_array.ndim != 2 or new_array.shape[1] != EMBED_DIM:
            raise ValueError(f"Expected embeddings with shape (N, {EMBED_DIM})")

        path = self._category_path(name)
        self.references_dir.mkdir(parents=True, exist_ok=True)

        if path.exists():
            existing = self._validate_embedding_array(
                np.load(path), f"Existing reference file {path.name}"
            )
            combined = np.vstack([existing, new_array])
        else:
            combined = new_array

        np.save(path, combined)
        return name, combined.shape[0], combined
