import numpy as np

from app.clip_engine.service import ClipEngine
from app.reference_manager.service import ReferenceManager


class Scanner:
    def __init__(
        self,
        reference_manager: ReferenceManager,
        clip_engine: ClipEngine,
    ) -> None:
        self._reference_manager = reference_manager
        self._clip_engine = clip_engine
        self._references: dict[str, np.ndarray] = {}
        self._all_refs: np.ndarray | None = None

    @property
    def has_references(self) -> bool:
        return self._all_refs is not None

    def _rebuild_all_refs(self) -> None:
        if not self._references:
            self._all_refs = None
            return
        self._all_refs = np.vstack(list(self._references.values()))

    def load_references(self) -> None:
        self._references = self._reference_manager.load_all_embeddings()
        self._rebuild_all_refs()

    def update_category(self, category_name: str, embeddings: np.ndarray) -> None:
        if embeddings.size == 0:
            self._references.pop(category_name, None)
        else:
            self._references[category_name] = np.asarray(embeddings, dtype=np.float32)
        self._rebuild_all_refs()

    def scan_images(self, images_bytes: list[bytes]) -> list[float]:
        if self._all_refs is None:
            raise RuntimeError("No reference embeddings loaded")

        embeddings = self._clip_engine.embed_images(images_bytes)
        query = np.asarray(embeddings, dtype=np.float32)
        similarities = query @ self._all_refs.T
        return similarities.max(axis=1).tolist()
