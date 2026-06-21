import sys

import torch
from PIL import Image

from app.clip_engine.model import EMBED_DIM, load_clip


def test_clip_embedding(image_path: str) -> None:
    model, preprocess, device = load_clip()

    image = preprocess(Image.open(image_path).convert("RGB")).unsqueeze(0).to(device)
    with torch.no_grad():
        embedding = model.encode_image(image)
        embedding = embedding / embedding.norm(dim=-1, keepdim=True)

    vec = embedding.squeeze(0).cpu().numpy()
    assert vec.shape == (EMBED_DIM,)
    assert abs(vec.dot(vec) - 1.0) < 1e-5
    print(vec)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(f"Usage: python {sys.argv[0]} <image_path>")
        sys.exit(1)
    test_clip_embedding(sys.argv[1])
