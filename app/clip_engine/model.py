import clip
import torch

MODEL_NAME = "ViT-B/32"
EMBED_DIM = 512


def load_clip(device: str | None = None):
    if device is None:
        device = "cuda" if torch.cuda.is_available() else "cpu"
    model, preprocess = clip.load(MODEL_NAME, device=device)
    model.eval()
    return model, preprocess, device
