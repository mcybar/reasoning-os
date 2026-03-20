"""Shared parsing utilities."""


def parse_synthesis_sections(
    text: str, max_items: int = 10
) -> tuple[list[str], list[str]]:
    """Extract agreements and trade-offs from synthesis text.

    Returns (agreements, trade_offs) — each capped at max_items.
    """
    agreements: list[str] = []
    trade_offs: list[str] = []
    section: str | None = None

    for line in text.split("\n"):
        s = line.strip()
        sl = s.lower()
        if "genuine agreement" in sl or "convergence" in sl:
            section = "a"
        elif "trade-off" in sl or "irreducible tension" in sl:
            section = "t"
        elif s.startswith("#"):
            section = None
        if s.startswith("- "):
            if section == "a":
                agreements.append(s[2:])
            elif section == "t":
                trade_offs.append(s[2:])

    return agreements[:max_items], trade_offs[:max_items]
