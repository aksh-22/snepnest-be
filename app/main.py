from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Form, HTTPException

from app.clip_engine.instance import clip_engine
from app.clip_engine.model import EMBED_DIM
from app.dependencies import (
    MAX_EMBED_IMAGES,
    MAX_SCAN_IMAGES,
    ScanUpload,
    image_uploads,
    require_clip_loaded,
    scan_uploads,
)
from app.reference_manager.instance import reference_manager
from app.scanner.instance import scanner
from app.schemas import EmbedResponse, HealthResponse, ScanResponse, ScanResult


@asynccontextmanager
async def lifespan(app: FastAPI):
    clip_engine.load()
    scanner.load_references()
    yield


app = FastAPI(title="SnapNest", lifespan=lifespan)


@app.get("/health", response_model=HealthResponse)
def health(_: None = Depends(require_clip_loaded)) -> HealthResponse:
    return HealthResponse(status="ok")


@app.post("/embed", response_model=EmbedResponse)
async def embed_images(
    _: None = Depends(require_clip_loaded),
    images_bytes: list[bytes] = Depends(image_uploads(MAX_EMBED_IMAGES)),
    category_name: str | None = Form(None),
) -> EmbedResponse:
    try:
        embeddings = clip_engine.embed_images(images_bytes)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Invalid image: {exc}") from exc

    saved_category: str | None = None
    reference_count: int | None = None
    if category_name is not None:
        try:
            saved_category, reference_count, combined = reference_manager.append_embeddings(
                category_name, embeddings
            )
            scanner.update_category(saved_category, combined)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        except OSError as exc:
            raise HTTPException(status_code=500, detail=f"Failed to save reference: {exc}") from exc

    return EmbedResponse(
        embeddings=embeddings,
        dim=EMBED_DIM,
        count=len(embeddings),
        saved_category=saved_category,
        reference_count=reference_count,
    )


@app.post("/scan", response_model=ScanResponse)
async def scan_images(
    _: None = Depends(require_clip_loaded),
    upload: ScanUpload = Depends(scan_uploads(MAX_SCAN_IMAGES)),
) -> ScanResponse:
    try:
        scores = scanner.scan_images(upload.images_bytes)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Invalid image: {exc}") from exc

    results = [
        ScanResult(path=path, score=score)
        for path, score in zip(upload.paths, scores, strict=True)
    ]
    return ScanResponse(results=results, count=len(results))
