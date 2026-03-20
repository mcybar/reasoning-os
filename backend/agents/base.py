"""Base agent definitions for the reasoning system."""

from dataclasses import dataclass

import os

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage

MODEL_NAME = os.environ.get("REASONING_MODEL", "claude-sonnet-4-6")


@dataclass
class LensConfig:
    """Configuration for an epistemological lens agent."""

    key: str
    name: str
    symbol: str
    color: str
    description: str
    system_prompt: str


class LensAgent:
    """An agent that analyzes problems through a specific epistemological lens."""

    def __init__(self, config: LensConfig):
        self.config = config
        self.llm = ChatAnthropic(
            model=MODEL_NAME,
            max_tokens=4096,
            temperature=0.7,
        )

    async def analyze(self, question: str):
        """Stream analysis of a question through this lens."""
        messages = [
            SystemMessage(content=self.config.system_prompt),
            HumanMessage(content=f"Analyze the following question/problem through your epistemological lens:\n\n{question}"),
        ]
        async for chunk in self.llm.astream(messages):
            if chunk.content:
                yield chunk.content

    async def debate(self, question: str, all_analyses: str, debate_prompt: str):
        """Stream debate critique based on all agents' analyses."""
        messages = [
            SystemMessage(content=self.config.system_prompt),
            HumanMessage(content=debate_prompt),
        ]
        async for chunk in self.llm.astream(messages):
            if chunk.content:
                yield chunk.content
