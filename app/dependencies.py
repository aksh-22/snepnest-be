from collections.abc import Callable, Coroutine
from dataclasses import dataclass
from typing import Any

from fastapi import File, Form, HTTPException, UploadFile

from app.clip_engine.instance import clip_engine

MAX_EMBED_IMAGES = 20
MAX_SCAN_IMAGES = 20


def require_clip_loaded() -> None:
    if not clip_engine.is_loaded:
        raise HTTPException(status_code=503, detail="CLIP model not loaded")


def image_uploads(
    max_count: int,
) -> Callable[..., Coroutine[Any, Any, list[bytes]]]:
    async def parse_files(files: list[UploadFile] = File(...)) -> list[bytes]:
        if not files:
            raise HTTPException(status_code=400, detail="At least one image is required")
        if len(files) > max_count:
            raise HTTPException(
                status_code=400,
                detail=f"Maximum {max_count} images allowed",
            )

        images_bytes = [await file.read() for file in files]
        if any(not image_bytes for image_bytes in images_bytes):
            raise HTTPException(status_code=400, detail="One or more image files are empty")

        return images_bytes

    return parse_files


@dataclass(frozen=True)
class ScanUpload:
    paths: list[str]
    images_bytes: list[bytes]


def scan_uploads(
    max_count: int,
) -> Callable[..., Coroutine[Any, Any, ScanUpload]]:
    async def parse_scan_upload(
        files: list[UploadFile] = File(...),
        paths: list[str] = Form(...),
    ) -> ScanUpload:
        if not files:
            raise HTTPException(status_code=400, detail="At least one image is required")
        if len(files) > max_count:
            raise HTTPException(
                status_code=400,
                detail=f"Maximum {max_count} images allowed",
            )
        if len(paths) != len(files):
            raise HTTPException(
                status_code=400,
                detail="Number of paths must match number of files",
            )
        if any(not path.strip() for path in paths):
            raise HTTPException(status_code=400, detail="One or more paths are empty")

        images_bytes = [await file.read() for file in files]
        if any(not image_bytes for image_bytes in images_bytes):
            raise HTTPException(status_code=400, detail="One or more image files are empty")

        return ScanUpload(paths=paths, images_bytes=images_bytes)

    return parse_scan_upload
