"""Pydantic models for the API."""

from pydantic import BaseModel, Field


class AnalyzeRequest(BaseModel):
    """Request to analyze a question."""

    question: str = Field(..., min_length=1, max_length=5000)
    rounds: int = Field(default=2, ge=1, le=5)


class HealthResponse(BaseModel):
    """Health check response."""

    status: str
    version: str


class LensInfo(BaseModel):
    """Information about an epistemological lens."""

    key: str
    name: str
    symbol: str
    color: str
    description: str


class SessionResponse(BaseModel):
    """Full session results."""

    session_id: str
    question: str
    analyses: dict[str, str]
    debates: list[dict]
    synthesis: str


class SyncAnalyzeResponse(BaseModel):
    """Synchronous analysis response for OpenClaw."""

    question: str
    analyses: dict[str, str]
    debates: list[dict]
    synthesis: str
    key_agreements: list[str]
    key_trade_offs: list[str]
