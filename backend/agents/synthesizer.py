"""Synthesizer agent that produces final recommendations."""

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage

from .base import MODEL_NAME
from .prompts import SYNTHESIS_PROMPT


class Synthesizer:
    """Synthesizes multi-agent debate into actionable recommendations."""

    def __init__(self):
        self.llm = ChatAnthropic(
            model=MODEL_NAME,
            max_tokens=4096,
            temperature=0.5,
        )

    async def synthesize(
        self,
        question: str,
        analyses: dict[str, str],
        debates: list[dict],
    ):
        """Stream synthesis of all analyses and debates."""
        analyses_text = "\n\n".join(
            f"### {lens.upper()}\n{text}" for lens, text in analyses.items()
        )
        debates_text = "\n\n".join(
            f"**Round {d['round']} — {d['from']} → {d['to']}:**\n{d['critique']}"
            for d in debates
        )

        prompt = SYNTHESIS_PROMPT.format(
            question=question,
            all_analyses=analyses_text,
            all_debates=debates_text,
        )

        messages = [
            SystemMessage(content="You are the Synthesizer — an impartial meta-analyst who produces actionable recommendations from multi-perspective debates."),
            HumanMessage(content=prompt),
        ]

        async for chunk in self.llm.astream(messages):
            if chunk.content:
                yield chunk.content
