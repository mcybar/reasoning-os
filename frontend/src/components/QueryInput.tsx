"use client";

import { useState } from "react";

interface Props {
  onSubmit: (question: string, rounds: number) => void;
  loading: boolean;
  onAbort: () => void;
}

export function QueryInput({ onSubmit, loading, onAbort }: Props) {
  const [question, setQuestion] = useState("");
  const [rounds, setRounds] = useState(2);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!question.trim() || loading) return;
    onSubmit(question.trim(), rounds);
  };

  return (
    <form onSubmit={handleSubmit} className="w-full space-y-4">
      <div className="relative">
        <textarea
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Describe a complex problem or decision to analyze..."
          className="w-full min-h-[120px] bg-[#111118] border border-white/10 rounded-xl px-4 py-3 text-white/90 placeholder:text-white/30 focus:outline-none focus:border-white/25 resize-none text-[15px] leading-relaxed"
          disabled={loading}
        />
      </div>

      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <label className="text-white/40 text-sm">Debate rounds:</label>
          <div className="flex gap-1">
            {[1, 2, 3].map((n) => (
              <button
                key={n}
                type="button"
                onClick={() => setRounds(n)}
                className={`w-8 h-8 rounded-lg text-sm font-medium transition-all ${
                  rounds === n
                    ? "bg-white/15 text-white border border-white/20"
                    : "bg-white/5 text-white/40 border border-transparent hover:bg-white/10"
                }`}
              >
                {n}
              </button>
            ))}
          </div>
        </div>

        <div className="flex gap-2">
          {loading && (
            <button
              type="button"
              onClick={onAbort}
              className="px-4 py-2 rounded-lg bg-red-500/20 text-red-400 text-sm font-medium hover:bg-red-500/30 transition-colors"
            >
              Stop
            </button>
          )}
          <button
            type="submit"
            disabled={!question.trim() || loading}
            className="px-6 py-2 rounded-lg bg-white/10 text-white text-sm font-medium hover:bg-white/15 transition-colors disabled:opacity-30 disabled:cursor-not-allowed"
          >
            {loading ? (
              <span className="flex items-center gap-2">
                <span className="w-3 h-3 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                Reasoning...
              </span>
            ) : (
              "Analyze"
            )}
          </button>
        </div>
      </div>
    </form>
  );
}
