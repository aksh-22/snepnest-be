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

    def append_embeddings(
        self, category_name: str, embeddings: list[list[float]]
    ) -> tuple[str, int]:
        name = self._validate_category_name(category_name)
        if not embeddings:
            raise ValueError("At least one embedding is required")

        new_array = np.asarray(embeddings, dtype=np.float32)
        if new_array.ndim != 2 or new_array.shape[1] != EMBED_DIM:
            raise ValueError(f"Expected embeddings with shape (N, {EMBED_DIM})")

        path = self._category_path(name)
        self.references_dir.mkdir(parents=True, exist_ok=True)

        if path.exists():
            existing = np.load(path)
            if existing.ndim != 2 or existing.shape[1] != EMBED_DIM:
                raise ValueError(
                    f"Existing reference file has invalid shape {existing.shape}; "
                    f"expected (*, {EMBED_DIM})"
                )
            combined = np.vstack([existing, new_array])
        else:
            combined = new_array

        np.save(path, combined)
        return name, combined.shape[0]
