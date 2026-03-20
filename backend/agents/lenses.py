"""The 6 epistemological lens agent definitions."""

from .base import LensAgent, LensConfig
from .prompts import LENS_PROMPTS

LENS_CONFIGS: dict[str, LensConfig] = {
    "lambda": LensConfig(
        key="lambda",
        name="Formal Ontologist",
        symbol="Λ",
        color="#8b5cf6",
        description="Validity = semantic precision, formal correctness, standards compliance",
        system_prompt=LENS_PROMPTS["lambda"],
    ),
    "sigma": LensConfig(
        key="sigma",
        name="Systems Engineer",
        symbol="Σ",
        color="#3b82f6",
        description="Validity = what ships, scales, works in production",
        system_prompt=LENS_PROMPTS["sigma"],
    ),
    "omega": LensConfig(
        key="omega",
        name="Evolutionary Strategist",
        symbol="Ω",
        color="#10b981",
        description="Validity = what compounds over time, survives paradigm shifts",
        system_prompt=LENS_PROMPTS["omega"],
    ),
    "phi": LensConfig(
        key="phi",
        name="Adversarial Critic",
        symbol="Φ",
        color="#ef4444",
        description="Validity = what breaks, attack surfaces, hidden assumptions",
        system_prompt=LENS_PROMPTS["phi"],
    ),
    "psi": LensConfig(
        key="psi",
        name="Economic Structuralist",
        symbol="Ψ",
        color="#f59e0b",
        description="Validity = total cost, incentive alignment, organizational economics",
        system_prompt=LENS_PROMPTS["psi"],
    ),
    "delta": LensConfig(
        key="delta",
        name="Epistemological Skeptic",
        symbol="Δ",
        color="#6b7280",
        description="Validity = what you don't know you don't know, foundational questions",
        system_prompt=LENS_PROMPTS["delta"],
    ),
}

LENSES = list(LENS_CONFIGS.keys())


def get_lens_agent(key: str) -> LensAgent:
    """Get an agent instance for a specific lens."""
    return LensAgent(LENS_CONFIGS[key])


def get_all_agents() -> dict[str, LensAgent]:
    """Get all lens agents."""
    return {key: LensAgent(config) for key, config in LENS_CONFIGS.items()}
