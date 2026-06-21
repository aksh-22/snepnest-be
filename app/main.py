from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException

from app.clip_engine.instance import clip_engine
from app.clip_engine.model import EMBED_DIM
from app.dependencies import MAX_EMBED_IMAGES, image_uploads, require_clip_loaded
from app.schemas import EmbedResponse, HealthResponse


@asynccontextmanager
async def lifespan(app: FastAPI):
    clip_engine.load()
    yield


app = FastAPI(title="SnapNest", lifespan=lifespan)


@app.get("/health", response_model=HealthResponse)
def health(_: None = Depends(require_clip_loaded)) -> HealthResponse:
    return HealthResponse(status="ok")


@app.post("/embed", response_model=EmbedResponse)
async def embed_images(
    _: None = Depends(require_clip_loaded),
    images_bytes: list[bytes] = Depends(image_uploads(MAX_EMBED_IMAGES)),
) -> EmbedResponse:
    try:
        embeddings = clip_engine.embed_images(images_bytes)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Invalid image: {exc}") from exc

    return EmbedResponse(
        embeddings=embeddings,
        dim=EMBED_DIM,
        count=len(embeddings),
    )
