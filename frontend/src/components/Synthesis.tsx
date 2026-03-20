"use client";

interface Props {
  content: string;
  streaming: boolean;
  agreements: string[];
  tradeOffs: string[];
  sessionId: string | null;
}

export function Synthesis({ content, streaming, agreements, tradeOffs, sessionId }: Props) {
  if (!content && !streaming) return null;

  return (
    <div className="space-y-3">
      <div className="flex items-center gap-3">
        <div className="h-px flex-1 bg-gradient-to-r from-transparent via-purple-500/30 to-transparent" />
        <span className="text-xs font-medium text-white/40 uppercase tracking-wider flex items-center gap-2">
          <span className="text-base text-purple-400">{"\u2211"}</span>
          Final Synthesis
        </span>
        <div className="h-px flex-1 bg-gradient-to-r from-transparent via-purple-500/30 to-transparent" />
      </div>

      <div className="rounded-xl border border-purple-500/20 bg-purple-500/[0.03] p-5">
        <pre className="text-sm text-white/80 whitespace-pre-wrap font-sans leading-relaxed">
          {content}
          {streaming && (
            <span className="inline-block w-2 h-4 ml-0.5 bg-purple-400/60 animate-pulse" />
          )}
        </pre>
      </div>

      {agreements.length > 0 && (
        <div className="rounded-xl border border-green-500/15 bg-green-500/[0.03] p-4 space-y-2">
          <h4 className="text-xs font-semibold uppercase tracking-wider text-green-400/70 flex items-center gap-2">
            <span className="w-1.5 h-1.5 rounded-full bg-green-400" />
            Key Agreements
          </h4>
          <div className="space-y-1.5">
            {agreements.map((item, i) => (
              <div key={i} className="text-sm text-green-300/70 pl-4 border-l-2 border-green-500/20">
                {item}
              </div>
            ))}
          </div>
        </div>
      )}

      {tradeOffs.length > 0 && (
        <div className="rounded-xl border border-amber-500/15 bg-amber-500/[0.03] p-4 space-y-2">
          <h4 className="text-xs font-semibold uppercase tracking-wider text-amber-400/70 flex items-center gap-2">
            <span className="w-1.5 h-1.5 rounded-full bg-amber-400" />
            Key Trade-offs
          </h4>
          <div className="space-y-1.5">
            {tradeOffs.map((item, i) => (
              <div key={i} className="text-sm text-amber-300/70 pl-4 border-l-2 border-amber-500/20">
                {item}
              </div>
            ))}
          </div>
        </div>
      )}

      {sessionId && (
        <div className="text-center">
          <span className="text-xs text-white/20">
            Session: {sessionId}
          </span>
        </div>
      )}
    </div>
  );
}
