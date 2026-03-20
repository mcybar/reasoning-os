"""LangGraph state definition for the reasoning system."""

from typing import TypedDict


class ReasoningState(TypedDict):
    """State that flows through the reasoning graph."""

    question: str
    rounds: int
    current_round: int
    analyses: dict  # lens_key -> analysis text
    debates: list  # list of {round, from, to, critique}
    synthesis: str
