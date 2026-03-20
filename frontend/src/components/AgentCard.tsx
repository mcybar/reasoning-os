"use client";

import { LENSES, type AgentState } from "@/lib/types";

interface Props {
  agentKey: string;
  state: AgentState;
}

export function AgentCard({ agentKey, state }: Props) {
  const lens = LENSES.find((l) => l.key === agentKey);
  if (!lens) return null;

  const hasContent = state.content.length > 0;
  const isActive = state.streaming || state.complete;

  return (
    <div
      className="rounded-xl border transition-all duration-300"
      style={{
        borderColor: isActive ? lens.color + "40" : "rgba(255,255,255,0.06)",
        background: isActive ? lens.color + "08" : "rgba(255,255,255,0.02)",
      }}
    >
      {/* Header */}
      <div className="flex items-center gap-3 px-4 py-3 border-b" style={{ borderColor: "rgba(255,255,255,0.06)" }}>
        <span
          className="text-xl font-bold font-mono"
          style={{ color: lens.color }}
        >
          {lens.symbol}
        </span>
        <div className="flex-1 min-w-0">
          <div className="text-sm font-medium text-white/80">{lens.name}</div>
          <div className="text-xs text-white/30">{lens.description}</div>
        </div>
        {state.streaming && (
          <div className="flex gap-1">
            <span className="w-1.5 h-1.5 rounded-full animate-pulse" style={{ backgroundColor: lens.color }} />
            <span className="w-1.5 h-1.5 rounded-full animate-pulse [animation-delay:150ms]" style={{ backgroundColor: lens.color }} />
            <span className="w-1.5 h-1.5 rounded-full animate-pulse [animation-delay:300ms]" style={{ backgroundColor: lens.color }} />
          </div>
        )}
        {state.complete && (
          <span className="text-xs px-2 py-0.5 rounded-full" style={{ backgroundColor: lens.color + "20", color: lens.color }}>
            done
          </span>
        )}
      </div>

      {/* Content */}
      {hasContent && (
        <div className="px-4 py-3 max-h-[300px] overflow-y-auto">
          <pre className="text-sm text-white/70 whitespace-pre-wrap font-sans leading-relaxed">
            {state.content}
            {state.streaming && <span className="inline-block w-1.5 h-4 ml-0.5 animate-pulse" style={{ backgroundColor: lens.color }} />}
          </pre>
        </div>
      )}

      {!hasContent && !state.streaming && (
        <div className="px-4 py-6 text-center text-white/15 text-sm">
          Waiting...
        </div>
      )}
    </div>
  );
}
