"use client";

import { useReasoning } from "@/hooks/useReasoning";
import { LENSES } from "@/lib/types";
import { AgentCard } from "./AgentCard";
import { DebateRound } from "./DebateRound";
import { QueryInput } from "./QueryInput";
import { Synthesis } from "./Synthesis";

export function ReasoningCanvas() {
  const { state, loading, analyze, abort, reset } = useReasoning();
  const isIdle = state.phase === "idle";

  // Group debates by round
  const debateRounds = new Map<number, typeof state.debates>();
  for (const d of state.debates) {
    if (!debateRounds.has(d.round)) debateRounds.set(d.round, []);
    debateRounds.get(d.round)!.push(d);
  }

  return (
    <div className="min-h-screen bg-[#0a0a0f] text-white">
      {/* Header */}
      <header className="border-b border-white/5 px-6 py-4">
        <div className="max-w-6xl mx-auto flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-violet-500 via-blue-500 to-emerald-500 flex items-center justify-center text-sm font-bold">
              ◈
            </div>
            <div>
              <h1 className="text-base font-semibold tracking-tight">Reasoning OS</h1>
              <p className="text-xs text-white/30">Multi-Critic Epistemological Analysis</p>
            </div>
          </div>

          {!isIdle && (
            <div className="flex items-center gap-3">
              <PhaseIndicator phase={state.phase} round={state.debateRound} />
              <button
                onClick={reset}
                className="text-xs text-white/30 hover:text-white/60 transition-colors"
              >
                Reset
              </button>
            </div>
          )}
        </div>
      </header>

      <main className="max-w-6xl mx-auto px-6 py-8 space-y-8">
        {/* Query Input */}
        <section className="max-w-3xl mx-auto">
          <QueryInput onSubmit={analyze} loading={loading} onAbort={abort} />
        </section>

        {/* Agent Cards Grid */}
        {!isIdle && (
          <section>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {LENSES.map((lens) => (
                <AgentCard
                  key={lens.key}
                  agentKey={lens.key}
                  state={state.agents[lens.key]}
                />
              ))}
            </div>
          </section>
        )}

        {/* Debate Rounds */}
        {state.debates.length > 0 && (
          <section className="space-y-6">
            {Array.from(debateRounds.entries()).map(([round, entries]) => (
              <DebateRound key={round} round={round} entries={entries} />
            ))}
          </section>
        )}

        {/* Synthesis */}
        {(state.synthesis || state.synthesisStreaming) && (
          <section>
            <Synthesis
              content={state.synthesis}
              streaming={state.synthesisStreaming}
              agreements={state.synthesisAgreements}
              tradeOffs={state.synthesisTradeOffs}
              sessionId={state.sessionId}
            />
          </section>
        )}

        {/* Empty state */}
        {isIdle && (
          <section className="text-center py-16 space-y-6">
            <div className="flex justify-center gap-3">
              {LENSES.map((l) => (
                <span
                  key={l.key}
                  className="text-2xl font-mono font-bold opacity-20"
                  style={{ color: l.color }}
                >
                  {l.symbol}
                </span>
              ))}
            </div>
            <p className="text-white/20 text-sm max-w-md mx-auto">
              Six epistemological agents will analyze your problem from fundamentally different
              perspectives, critique each other, and synthesize a recommendation.
            </p>
          </section>
        )}
      </main>
    </div>
  );
}

function PhaseIndicator({ phase, round }: { phase: string; round: number }) {
  const label = {
    analysis: "Analyzing...",
    debate: `Debate Round ${round}`,
    synthesis: "Synthesizing...",
    done: "Complete",
  }[phase] || "";

  const color = {
    analysis: "#8b5cf6",
    debate: "#ef4444",
    synthesis: "#10b981",
    done: "#6b7280",
  }[phase] || "#fff";

  return (
    <div className="flex items-center gap-2">
      {phase !== "done" && (
        <span className="w-2 h-2 rounded-full animate-pulse" style={{ backgroundColor: color }} />
      )}
      <span className="text-xs font-medium" style={{ color }}>
        {label}
      </span>
    </div>
  );
}
