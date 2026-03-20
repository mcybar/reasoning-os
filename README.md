# Reasoning OS

A multi-agent reasoning system that analyzes complex problems through six divergent epistemological lenses. Agents debate each other, push to higher-order thinking, and synthesize actionable recommendations — not consensus.

Inspired by [The Reasoning OS](https://thereasoningos.com/) multi-critic parallel mixture of experts approach.

## How It Works

```
Question → [6 Parallel Agents] → [Debate Rounds] → [Synthesis] → Recommendation
```

1. **Parallel Analysis** — 6 agents independently analyze your problem, each through a radically different lens
2. **Adversarial Debate** — agents critique each other's blind spots, push to 3rd–5th order effects
3. **Synthesis** — a meta-agent synthesizes agreements, trade-offs, and a final recommendation

## The 6 Epistemological Lenses

| Symbol | Agent | What Counts as Valid |
|--------|-------|---------------------|
| **Λ** | Formal Ontologist | Semantic precision, formal correctness, standards compliance |
| **Σ** | Systems Engineer | What ships, scales, and works in production |
| **Ω** | Evolutionary Strategist | What compounds over time, survives paradigm shifts |
| **Φ** | Adversarial Critic | What breaks, attack surfaces, hidden assumptions |
| **Ψ** | Economic Structuralist | Total cost, incentive alignment, organizational economics |
| **Δ** | Epistemological Skeptic | What you don't know you don't know |

## Quick Start

### Backend

```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # Add your ANTHROPIC_API_KEY
python main.py
```

Backend runs at `http://localhost:8000`

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at `http://localhost:3000`

## API

### `POST /api/analyze` — Streaming SSE

Stream real-time analysis with Server-Sent Events.

```bash
curl -X POST http://localhost:8000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"question": "Should we build or buy our data platform?", "rounds": 2}'
```

SSE events: `phase`, `lens_start`, `lens_chunk`, `lens_complete`, `debate_start`, `debate_chunk`, `debate_complete`, `synthesis_start`, `synthesis_chunk`, `synthesis_complete`, `done`

### `POST /api/openclaw/analyze` — Sync JSON

For programmatic/OpenClaw use. Returns complete analysis as JSON.

```bash
curl -X POST http://localhost:8000/api/openclaw/analyze \
  -H "Content-Type: application/json" \
  -d '{"question": "What database should we use?", "rounds": 2}'
```

Response:
```json
{
  "question": "...",
  "analyses": {"lambda": "...", "sigma": "...", ...},
  "debates": [...],
  "synthesis": "...",
  "key_agreements": ["..."],
  "key_trade_offs": ["..."]
}
```

### `GET /api/lenses` — List available lenses
### `GET /api/sessions/{id}` — Retrieve completed session
### `GET /api/health` — Health check

## OpenClaw Integration

Add to your OpenClaw MCP config or call directly:

```bash
# From OpenClaw, use the sync endpoint
curl -s http://localhost:8000/api/openclaw/analyze \
  -H "Content-Type: application/json" \
  -d '{"question": "Your complex question here"}'
```

## Tech Stack

- **Backend:** FastAPI + LangGraph + langchain-anthropic
- **Frontend:** Next.js 14 + Tailwind CSS
- **LLM:** Claude Sonnet 4.6 (Anthropic)
- **Orchestration:** LangGraph (stateful graph with parallel fan-out + debate cycles)

## Architecture

```
┌──────────────────────────────────────────────────────┐
│                    LangGraph                          │
│                                                       │
│  ┌─────┐   ┌─────┐   ┌─────┐                        │
│  │  Λ  │   │  Σ  │   │  Ω  │  ← Parallel Analysis  │
│  └──┬──┘   └──┬──┘   └──┬──┘                        │
│  ┌──┴──┐   ┌──┴──┐   ┌──┴──┐                        │
│  │  Φ  │   │  Ψ  │   │  Δ  │                        │
│  └──┬──┘   └──┬──┘   └──┬──┘                        │
│     └─────────┼─────────┘                            │
│               ▼                                       │
│        ┌─────────────┐                               │
│        │ Debate Round │ ← Adversarial cross-critique │
│        └──────┬──────┘                               │
│               │ (repeat N rounds)                    │
│               ▼                                       │
│        ┌─────────────┐                               │
│        │  Synthesizer │ ← Final recommendation       │
│        └─────────────┘                               │
└──────────────────────────────────────────────────────┘
```

## License

MIT
