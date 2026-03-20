"""FastAPI routes for the Reasoning OS API."""

import asyncio
import json
import uuid
from typing import AsyncGenerator

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from agents.lenses import LENS_CONFIGS, get_all_agents
from agents.prompts import DEBATE_PROMPT
from agents.synthesizer import Synthesizer
from graph.reasoning_graph import create_reasoning_graph
from graph.state import ReasoningState

from .models import (
    AnalyzeRequest,
    HealthResponse,
    LensInfo,
    SessionResponse,
    SyncAnalyzeResponse,
)

router = APIRouter()

# In-memory session store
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
    """Stream the full reasoning pipeline as SSE events."""
    session_id = str(uuid.uuid4())[:8]
    agents = get_all_agents()
    analyses: dict[str, str] = {}
    debates: list[dict] = []
    event_queue: asyncio.Queue[str | None] = asyncio.Queue()

    # --- Phase 1: Parallel Analysis ---
    yield _sse("phase", {"phase": "analysis"})

    async def _analyze_worker(key, agent):
        await event_queue.put(_sse("lens_start", {
            "lens": key, "name": agent.config.name,
            "symbol": agent.config.symbol, "color": agent.config.color,
        }))
        chunks = []
        async for chunk in agent.analyze(req.question):
            chunks.append(chunk)
            await event_queue.put(_sse("lens_chunk", {"lens": key, "chunk": chunk}))
        full = "".join(chunks)
        analyses[key] = full
        await event_queue.put(_sse("lens_complete", {"lens": key, "content": full}))

    # Fan out all 6 agents, drain queue as they produce
    tasks = [asyncio.create_task(_analyze_worker(k, a)) for k, a in agents.items()]

    # Drain events while tasks run
    while True:
        all_done = all(t.done() for t in tasks)
        try:
            ev = event_queue.get_nowait()
            if ev:
                yield ev
        except asyncio.QueueEmpty:
            if all_done:
                break
            await asyncio.sleep(0.05)

    # Propagate any exceptions
    for t in tasks:
        if t.exception():
            raise t.exception()

    # --- Phase 2: Debate Rounds ---
    for round_num in range(1, req.rounds + 1):
        yield _sse("phase", {"phase": "debate", "round": round_num})

        context = "\n\n".join(
            f"### {LENS_CONFIGS[k].symbol} {LENS_CONFIGS[k].name}\n{v}"
            for k, v in analyses.items()
        )
        if debates:
            prior = "\n\n".join(
                f"**Round {d['round']} — {d['from']}:**\n{d['critique']}"
                for d in debates
            )
            context += f"\n\n## Prior Debates\n{prior}"

        round_debates: list[dict] = []
        debate_queue: asyncio.Queue[str | None] = asyncio.Queue()

        async def _debate_worker(key, agent, ctx=context, rn=round_num):
            await debate_queue.put(_sse("debate_start", {
                "round": rn, "from": key,
                "symbol": agent.config.symbol, "name": agent.config.name,
                "color": agent.config.color,
            }))
            prompt = DEBATE_PROMPT.format(
                name=f"{agent.config.symbol} {agent.config.name}",
                lens_name=key, question=req.question, all_analyses=ctx,
            )
            chunks = []
            async for chunk in agent.debate(req.question, ctx, prompt):
                chunks.append(chunk)
                await debate_queue.put(_sse("debate_chunk", {
                    "round": rn, "from": key, "chunk": chunk,
                }))
            full = "".join(chunks)
            entry = {"round": rn, "from": key, "to": "all", "critique": full}
            round_debates.append(entry)
            await debate_queue.put(_sse("debate_complete", {
                "round": rn, "from": key, "content": full,
            }))

        dtasks = [asyncio.create_task(_debate_worker(k, a)) for k, a in agents.items()]
        while True:
            all_done = all(t.done() for t in dtasks)
            try:
                ev = debate_queue.get_nowait()
                if ev:
                    yield ev
            except asyncio.QueueEmpty:
                if all_done:
                    break
                await asyncio.sleep(0.05)
        for t in dtasks:
            if t.exception():
                raise t.exception()
        debates.extend(round_debates)

    # --- Phase 3: Synthesis ---
    yield _sse("phase", {"phase": "synthesis"})
    yield _sse("synthesis_start", {})

    synth = Synthesizer()
    synth_chunks = []
    async for chunk in synth.synthesize(req.question, analyses, debates):
        synth_chunks.append(chunk)
        yield _sse("synthesis_chunk", {"chunk": chunk})

    synthesis_text = "".join(synth_chunks)
    yield _sse("synthesis_complete", {"content": synthesis_text})

    # Store session
    _sessions[session_id] = SessionResponse(
        session_id=session_id, question=req.question,
        analyses=analyses, debates=debates, synthesis=synthesis_text,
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
    """Synchronous analysis for OpenClaw tool use."""
    graph = create_reasoning_graph()
    result = await graph.ainvoke({
        "question": req.question, "rounds": req.rounds,
        "current_round": 0, "analyses": {}, "debates": [], "synthesis": "",
    })
    synthesis = result.get("synthesis", "")
    agreements, trade_offs = [], []
    section = None
    for line in synthesis.split("\n"):
        s = line.strip()
        sl = s.lower()
        if "agreement" in sl or "converge" in sl:
            section = "a"
        elif "trade-off" in sl or "tension" in sl or "trade_off" in sl:
            section = "t"
        elif s.startswith("#"):
            section = None
        if s.startswith("- "):
            if section == "a":
                agreements.append(s[2:])
            elif section == "t":
                trade_offs.append(s[2:])
    return SyncAnalyzeResponse(
        question=req.question, analyses=result.get("analyses", {}),
        debates=result.get("debates", []), synthesis=synthesis,
        key_agreements=agreements[:10], key_trade_offs=trade_offs[:10],
    )


@router.get("/sessions/{session_id}", response_model=SessionResponse)
async def get_session(session_id: str):
    if session_id not in _sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    return _sessions[session_id]
