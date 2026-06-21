from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str


class EmbedResponse(BaseModel):
    embeddings: list[list[float]]
    dim: int = 512
    count: int
    saved_category: str | None = None
    reference_count: int | None = None


class ScanResult(BaseModel):
    path: str
    score: float


class ScanResponse(BaseModel):
    results: list[ScanResult]
    count: int
