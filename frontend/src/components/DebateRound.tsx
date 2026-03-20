"use client";

import { LENSES, type DebateEntry } from "@/lib/types";

interface Props {
  round: number;
  entries: DebateEntry[];
}

export function DebateRound({ round, entries }: Props) {
  if (entries.length === 0) return null;

  return (
    <div className="space-y-3">
      <div className="flex items-center gap-3">
        <div className="h-px flex-1 bg-white/10" />
        <span className="text-xs font-medium text-white/30 uppercase tracking-wider">
          Debate Round {round}
        </span>
        <div className="h-px flex-1 bg-white/10" />
      </div>

      <div className="grid gap-3">
        {entries.map((entry, i) => {
          const fromLens = LENSES.find((l) => l.key === entry.from);
          const toLens = entry.to ? LENSES.find((l) => l.key === entry.to) : null;
          if (!fromLens) return null;

          return (
            <div
              key={`${entry.round}-${entry.from}-${entry.to}-${i}`}
              className="rounded-lg border p-4"
              style={{
                borderColor: fromLens.color + "25",
                background: fromLens.color + "06",
              }}
            >
              <div className="flex items-center gap-2 mb-2">
                <span className="font-mono font-bold" style={{ color: fromLens.color }}>
                  {fromLens.symbol}
                </span>
                <span className="text-sm text-white/60 font-medium">{fromLens.name}</span>
                {toLens && (
                  <>
                    <span className="text-white/20">{"\u2192"}</span>
                    <span className="font-mono font-bold" style={{ color: toLens.color }}>
                      {toLens.symbol}
                    </span>
                    <span className="text-sm text-white/50">{toLens.name}</span>
                  </>
                )}
                {!toLens && (
                  <span className="text-sm text-white/50">critiques {"\u2192"}</span>
                )}
                {entry.streaming && (
                  <div className="flex gap-1 ml-auto">
                    <span className="w-1 h-1 rounded-full animate-pulse" style={{ backgroundColor: fromLens.color }} />
                    <span className="w-1 h-1 rounded-full animate-pulse [animation-delay:150ms]" style={{ backgroundColor: fromLens.color }} />
                  </div>
                )}
                {entry.complete && (
                  <span className="ml-auto text-[10px] px-1.5 py-0.5 rounded-full" style={{ backgroundColor: fromLens.color + "20", color: fromLens.color }}>
                    done
                  </span>
                )}
              </div>
              <pre className="text-sm text-white/60 whitespace-pre-wrap font-sans leading-relaxed">
                {entry.content}
                {entry.streaming && (
                  <span className="inline-block w-1.5 h-3.5 ml-0.5 animate-pulse" style={{ backgroundColor: fromLens.color }} />
                )}
              </pre>
            </div>
          );
        })}
      </div>
    </div>
  );
}
