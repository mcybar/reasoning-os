"""Main LangGraph graph for multi-agent reasoning with SSE streaming support."""

import asyncio
import json
import logging
from typing import Any

from langgraph.graph import END, StateGraph

from agents.base import LensAgent
from agents.lenses import LENS_CONFIGS, get_all_agents
from agents.prompts import DEBATE_PROMPT
from agents.synthesizer import Synthesizer

from .state import ReasoningState

logger = logging.getLogger(__name__)


async def _run_single_analysis(
    agent: LensAgent,
    question: str,
    event_queue: asyncio.Queue[dict[str, Any]] | None = None,
) -> str:
    """Run a single agent's analysis, optionally streaming events to a queue."""
    chunks: list[str] = []
    lens_key = agent.config.key

    if event_queue:
        await event_queue.put({
            "event": "lens_start",
            "data": {"lens": lens_key, "name": agent.config.name, "phase": "analysis"},
        })

    async for chunk in agent.analyze(question):
        chunks.append(chunk)
        if event_queue:
            await event_queue.put({
                "event": "lens_chunk",
                "data": {"lens": lens_key, "chunk": chunk},
            })

    full_text = "".join(chunks)

    if event_queue:
        await event_queue.put({
            "event": "lens_complete",
            "data": {"lens": lens_key, "content": full_text},
        })

    return full_text


async def parallel_analysis(
    state: ReasoningState,
    event_queue: asyncio.Queue[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Run all 6 lens agents in parallel."""
    agents = get_all_agents()
    tasks = {
        key: _run_single_analysis(agent, state["question"], event_queue)
        for key, agent in agents.items()
    }
    keys = list(tasks.keys())
    results = await asyncio.gather(*tasks.values())
    analyses = dict(zip(keys, results))
    return {"analyses": analyses}


async def _run_single_debate(
    agent: LensAgent,
    question: str,
    all_analyses_text: str,
    current_round: int,
    event_queue: asyncio.Queue[dict[str, Any]] | None = None,
) -> str:
    """Run a single agent's debate critique, optionally streaming events."""
    lens_key = agent.config.key
    prompt = DEBATE_PROMPT.format(
        name=f"{agent.config.symbol} {agent.config.name}",
        lens_name=agent.config.key,
        question=question,
        all_analyses=all_analyses_text,
    )

    if event_queue:
        await event_queue.put({
            "event": "debate_start",
            "data": {"round": current_round, "from": lens_key, "to": "all"},
        })

    chunks: list[str] = []
    async for chunk in agent.debate(question, all_analyses_text, prompt):
        chunks.append(chunk)
        if event_queue:
            await event_queue.put({
                "event": "debate_chunk",
                "data": {
                    "round": current_round,
                    "from": lens_key,
                    "to": "all",
                    "chunk": chunk,
                },
            })

    full_text = "".join(chunks)

    if event_queue:
        await event_queue.put({
            "event": "debate_complete",
            "data": {
                "round": current_round,
                "from": lens_key,
                "to": "all",
                "content": full_text,
            },
        })

    return full_text


async def debate_round(
    state: ReasoningState,
    event_queue: asyncio.Queue[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Run a debate round where each agent critiques all others."""
    agents = get_all_agents()
    current_round = state["current_round"] + 1

    # Build the analyses text for context
    analyses_text = "\n\n".join(
        f"### {LENS_CONFIGS[k].symbol} {LENS_CONFIGS[k].name} ({k})\n{v}"
        for k, v in state["analyses"].items()
    )

    # If there are prior debates, include them
    if state["debates"]:
        prior = "\n\n".join(
            f"**Round {d['round']} - {d['from']} -> all:**\n{d['critique']}"
            for d in state["debates"]
        )
        analyses_text += f"\n\n## Prior Debate Rounds\n{prior}"

    tasks = {
        key: _run_single_debate(
            agent, state["question"], analyses_text, current_round, event_queue
        )
        for key, agent in agents.items()
    }
    keys = list(tasks.keys())
    results = await asyncio.gather(*tasks.values())

    new_debates = [
        {
            "round": current_round,
            "from": key,
            "to": "all",
            "critique": result,
        }
        for key, result in zip(keys, results)
    ]

    return {
        "current_round": current_round,
        "debates": state["debates"] + new_debates,
    }


def should_continue_debate(state: ReasoningState) -> str:
    """Decide whether to do another debate round or move to synthesis."""
    if state["current_round"] < state["rounds"]:
        return "debate"
    return "synthesize"


async def run_synthesis(
    state: ReasoningState,
    event_queue: asyncio.Queue[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Run the synthesizer agent."""
    synth = Synthesizer()

    if event_queue:
        await event_queue.put({
            "event": "synthesis_start",
            "data": {},
        })

    chunks: list[str] = []
    async for chunk in synth.synthesize(
        state["question"], state["analyses"], state["debates"]
    ):
        chunks.append(chunk)
        if event_queue:
            await event_queue.put({
                "event": "synthesis_chunk",
                "data": {"chunk": chunk},
            })

    full_text = "".join(chunks)

    if event_queue:
        # Extract agreements and trade-offs from synthesis text
        agreements, trade_offs = [], []
        section = None
        for line in full_text.split("\n"):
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

        await event_queue.put({
            "event": "synthesis_complete",
            "data": {
                "content": full_text,
                "agreements": agreements[:10],
                "trade_offs": trade_offs[:10],
            },
        })

    return {"synthesis": full_text}


def create_reasoning_graph() -> StateGraph:
    """Create the compiled LangGraph reasoning graph.

    Note: This graph is used for the sync (OpenClaw) endpoint.
    For SSE streaming, use run_reasoning_stream() instead.
    """
    graph = StateGraph(ReasoningState)

    graph.add_node("analyze", parallel_analysis)
    graph.add_node("debate", debate_round)
    graph.add_node("synthesize", run_synthesis)

    graph.set_entry_point("analyze")
    graph.add_edge("analyze", "debate")
    graph.add_conditional_edges("debate", should_continue_debate, {
        "debate": "debate",
        "synthesize": "synthesize",
    })
    graph.add_edge("synthesize", END)

    return graph.compile()


async def run_reasoning_stream(
    question: str,
    rounds: int = 2,
    event_queue: asyncio.Queue[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Run the full reasoning pipeline with SSE event streaming.

    This manually orchestrates the graph steps to inject event streaming.
    Returns the final state as a dict.
    """
    state: ReasoningState = {
        "question": question,
        "rounds": rounds,
        "current_round": 0,
        "analyses": {},
        "debates": [],
        "synthesis": "",
    }

    # Step 1: Parallel analysis
    logger.info("Starting parallel analysis for: %s", question[:80])
    result = await parallel_analysis(state, event_queue)
    state["analyses"] = result["analyses"]

    # Step 2: Debate rounds
    for round_num in range(rounds):
        logger.info("Starting debate round %d", round_num + 1)
        result = await debate_round(state, event_queue)
        state["current_round"] = result["current_round"]
        state["debates"] = result["debates"]

    # Step 3: Synthesis
    logger.info("Starting synthesis")
    result = await run_synthesis(state, event_queue)
    state["synthesis"] = result["synthesis"]

    # Signal completion to the event consumer
    if event_queue:
        await event_queue.put(None)

    return {
        "question": state["question"],
        "analyses": state["analyses"],
        "debates": state["debates"],
        "synthesis": state["synthesis"],
    }
