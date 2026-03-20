# Build Task: Reasoning OS

Build a full-stack "Reasoning OS" application. This is a multi-agent reasoning system where parallel AI agents reason through different "Epistemological Lenses" and critique each other to reach deep insights on complex problems.

## CONCEPT

The system uses a "Multi-Critic Parallel Mixture of Experts" approach:
1. User submits a problem/question
2. 6 parallel agents each analyze from a different epistemological lens
3. Agents critique each other in debate rounds (at least 2 rounds)
4. A Synthesizer agent produces a final recommendation
5. Results stream in real-time so the user sees agents "thinking"

## THE 6 EPISTEMOLOGICAL LENSES

1. **Formal Ontologist (Lambda)** - Validity = semantic precision, formal correctness, standards compliance
2. **Systems Engineer (Sigma)** - Validity = what ships, scales, works in production
3. **Evolutionary Strategist (Omega)** - Validity = what compounds over time, survives paradigm shifts
4. **Adversarial Critic (Phi)** - Validity = what breaks, attack surfaces, hidden assumptions
5. **Economic Structuralist (Psi)** - Validity = total cost, incentive alignment, organizational economics
6. **Epistemological Skeptic (Delta)** - Validity = what you don't know you don't know, foundational questions

## TECH STACK

### Backend (Python)
- **LangGraph** for multi-agent orchestration (agents are nodes, debate rounds are cycles)
- **FastAPI** for the API layer
- **Server-Sent Events (SSE)** for streaming agent outputs in real-time
- **Anthropic Claude claude-sonnet-4-6** as the LLM (use ANTHROPIC_API_KEY from env)
- Dependencies: langgraph, langchain-anthropic, fastapi, uvicorn, pydantic, python-dotenv, httpx, sse-starlette

### Frontend (Next.js)
- **Next.js 14** with App Router
- **shadcn/ui** + Tailwind CSS
- Real-time SSE streaming to display agents as they think
- Beautiful dark-themed UI showing:
  - Input panel for the question
  - 6 Agent cards (one per lens) showing streaming analysis
  - Debate round section showing inter-agent critiques  
  - Final synthesis panel
  - Each agent has a distinct color and symbol

## PROJECT STRUCTURE

```
reasoning-os/
├── backend/
│   ├── main.py                 # FastAPI app entry point
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── lenses.py           # The 6 lens agent definitions
│   │   ├── synthesizer.py
│   │   └── prompts.py          # All system prompts
│   ├── graph/
│   │   ├── __init__.py
│   │   ├── state.py            # LangGraph state definition
│   │   └── reasoning_graph.py  # Main LangGraph graph
│   ├── api/
│   │   ├── __init__.py
│   │   ├── routes.py           # FastAPI routes
│   │   └── models.py           # Pydantic models
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── page.tsx
│   │   │   ├── layout.tsx
│   │   │   └── globals.css
│   │   ├── components/
│   │   │   ├── QueryInput.tsx
│   │   │   ├── AgentCard.tsx
│   │   │   ├── DebateRound.tsx
│   │   │   ├── Synthesis.tsx
│   │   │   └── ReasoningCanvas.tsx
│   │   ├── hooks/
│   │   │   └── useReasoning.ts
│   │   └── lib/
│   │       ├── types.ts
│   │       └── utils.ts
│   ├── package.json
│   ├── tailwind.config.ts
│   └── next.config.ts
├── README.md
└── docker-compose.yml
```

## API DESIGN

### POST /api/analyze (SSE stream)
Request body:
```json
{
  "question": "What graph database should I use?",
  "rounds": 2
}
```

SSE event types:
- `lens_start` - data: {lens, name, phase}
- `lens_chunk` - data: {lens, chunk}
- `lens_complete` - data: {lens, content}
- `debate_start` - data: {round, from, to}
- `debate_chunk` - data: {round, from, to, chunk}
- `debate_complete` - data: {round, from, to, content}
- `synthesis_start` - data: {}
- `synthesis_chunk` - data: {chunk}
- `synthesis_complete` - data: {content, agreements, trade_offs}
- `done` - data: {session_id}

### POST /api/openclaw/analyze (sync, for OpenClaw tool use)
Returns complete JSON when done. Response:
```json
{
  "question": "...",
  "analyses": {},
  "debates": [],
  "synthesis": "...",
  "key_agreements": [],
  "key_trade_offs": []
}
```

### GET /api/health
Returns: {"status": "ok", "version": "0.1.0"}

### GET /api/sessions/{session_id}
Returns full session results.

## LANGGRAPH ARCHITECTURE

Graph flow:
START -> Parallel Analysis Phase -> Debate Round 1 -> Debate Round 2 -> Synthesis -> END

In the parallel analysis phase, ALL 6 lens agents run CONCURRENTLY using Send() for fan-out.

In debate rounds, each agent gets ALL other agents' analyses and generates targeted critiques.

LangGraph state:
```python
class ReasoningState(TypedDict):
    question: str
    rounds: int
    current_round: int
    analyses: dict  # lens_name -> analysis text
    debates: list   # list of {round, from, to, critique}
    synthesis: str
```

## FRONTEND UI DESIGN

Dark-themed "cognitive OS" aesthetic:
- Background: #0a0a0f
- Agent accent colors:
  - Lambda (Formal Ontologist): Purple #8b5cf6
  - Sigma (Systems Engineer): Blue #3b82f6
  - Omega (Evolutionary Strategist): Green #10b981
  - Phi (Adversarial Critic): Red #ef4444
  - Psi (Economic Structuralist): Yellow #f59e0b
  - Delta (Epistemological Skeptic): Gray #6b7280
- Cards show streaming text as it arrives (terminal-like)
- Debate section shows who critiqued who with directional indicators
- Synthesis section is prominent at the bottom
- Smooth animations as content arrives
- Mobile responsive

## KEY IMPLEMENTATION NOTES

1. Use LangGraph Send() for true parallel fan-out of all 6 agents simultaneously
2. Each agent gets the full problem + its own epistemological lens system prompt
3. Debate rounds: each agent receives ALL other agents' analyses and should specifically call out disagreements and push to higher-order thinking (3rd, 4th, 5th order effects)
4. Synthesizer should NOT seek consensus - find what agents AGREE on (rare, important), document genuine trade-offs, make a recommendation accounting for 5th-order effects
5. SSE streaming: each LLM token should stream immediately to frontend using asyncio properly
6. CORS enabled for frontend (localhost:3000)
7. The model to use is "claude-sonnet-4-6" with Anthropic

## README

Write a comprehensive README with:
- What it is
- The 6 epistemological lenses explained
- Quick start (backend + frontend setup)
- API documentation
- OpenClaw integration guide

Build everything now. Make it production-quality code.

When completely finished, run:
openclaw system event --text "Done: Reasoning OS built - LangGraph+FastAPI backend + Next.js frontend with SSE streaming" --mode now
