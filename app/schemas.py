from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str


class EmbedResponse(BaseModel):
    embeddings: list[list[float]]
    dim: int = 512
    count: int
