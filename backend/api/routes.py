"""FastAPI routes for the Reasoning OS API."""

import asyncio
import json
import uuid
from typing import AsyncGenerator

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from agents.lenses import LENS_CONFIGS, get_all_agents
from agents.synthesizer import Synthesizer
from graph.reasoning_graph import create_reasoning_graph, run_reasoning_stream

from .models import (
    AnalyzeRequest,
    HealthResponse,
    LensInfo,
    SessionResponse,
    SyncAnalyzeResponse,
)

router = APIRouter()

# In-memory session store (swap for Redis/DB in production)
_sessions: dict[str, SessionResponse] = {}


@router.get("/health", response_model=HealthResponse)
async def health():
    return HealthResponse(status="ok", version="0.1.0")


@router.get("/lenses", response_model=list[LensInfo])
async def list_lenses():
    return [
        LensInfo(
            key=c.key, name=c.name, symbol=c.symbol,
            color=c.color, description=c.description,
        )
        for c in LENS_CONFIGS.values()
    ]


def _sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"


async def _stream_analysis(req: AnalyzeRequest) -> AsyncGenerator[str, None]:
    """Stream the full reasoning pipeline as SSE events.

    Delegates to run_reasoning_stream() which handles all orchestration.
    Events are emitted via the shared event_queue as they happen.
    """
    session_id = str(uuid.uuid4())[:8]
    event_queue: asyncio.Queue[dict | None] = asyncio.Queue()

    # Run full pipeline in background, events arrive via queue
    pipeline_task = asyncio.create_task(
        run_reasoning_stream(req.question, req.rounds, event_queue)
    )

    # Drain events as they arrive; None sentinel signals completion
    while True:
        event = await event_queue.get()
        if event is None:
            break
        yield _sse(event["event"], event["data"])

    # Propagate any pipeline errors
    if not pipeline_task.cancelled() and pipeline_task.exception():
        raise pipeline_task.exception()

    result = pipeline_task.result()

    # Store session
    _sessions[session_id] = SessionResponse(
        session_id=session_id,
        question=req.question,
        analyses=result["analyses"],
        debates=result["debates"],
        synthesis=result["synthesis"],
    )
    yield _sse("done", {"session_id": session_id})


@router.post("/analyze")
async def analyze_stream(req: AnalyzeRequest):
    return StreamingResponse(
        _stream_analysis(req),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@router.post("/openclaw/analyze", response_model=SyncAnalyzeResponse)
async def analyze_sync(req: AnalyzeRequest):
    """Synchronous analysis for OpenClaw tool use. Returns complete JSON."""
    graph = create_reasoning_graph()
    result = await graph.ainvoke({
        "question": req.question,
        "rounds": req.rounds,
        "current_round": 0,
        "analyses": {},
        "debates": [],
        "synthesis": "",
    })
    synthesis = result.get("synthesis", "")
    agreements, trade_offs = [], []
    section = None
    for line in synthesis.split("\n"):
        s = line.strip()
        sl = s.lower()
        if "genuine agreement" in sl or "convergence" in sl:
            section = "a"
        elif "trade-off" in sl or "irreducible tension" in sl:
            section = "t"
        elif s.startswith("#"):
            section = None
        if s.startswith("- ") and section == "a":
            agreements.append(s[2:])
        if s.startswith("- ") and section == "t":
            trade_offs.append(s[2:])
    return SyncAnalyzeResponse(
        question=req.question,
        analyses=result.get("analyses", {}),
        debates=result.get("debates", []),
        synthesis=synthesis,
        key_agreements=agreements[:10],
        key_trade_offs=trade_offs[:10],
    )


@router.get("/sessions/{session_id}", response_model=SessionResponse)
async def get_session(session_id: str):
    if session_id not in _sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    return _sessions[session_id]
