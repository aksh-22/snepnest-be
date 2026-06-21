import io

import torch
from PIL import Image

from app.clip_engine.model import EMBED_DIM, load_clip


class ClipEngine:
    def __init__(self) -> None:
        self.model = None
        self.preprocess = None
        self.device = None

    def load(self) -> None:
        self.model, self.preprocess, self.device = load_clip()

    @property
    def is_loaded(self) -> bool:
        return self.model is not None

    def embed_images(self, images_bytes: list[bytes]) -> list[list[float]]:
        if not self.is_loaded:
            raise RuntimeError("CLIP model is not loaded")
        if not images_bytes:
            raise ValueError("At least one image is required")

        tensors = []
        for image_bytes in images_bytes:
            image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
            tensors.append(self.preprocess(image))

        batch = torch.stack(tensors).to(self.device)

        with torch.no_grad():
            embeddings = self.model.encode_image(batch)
            embeddings = embeddings / embeddings.norm(dim=-1, keepdim=True)

        result = []
        for vec in embeddings.cpu().numpy():
            if vec.shape != (EMBED_DIM,):
                raise RuntimeError(f"Expected embedding dim {EMBED_DIM}, got {vec.shape}")
            result.append(vec.tolist())
        return result

    def embed_image(self, image_bytes: bytes) -> list[float]:
        return self.embed_images([image_bytes])[0]
