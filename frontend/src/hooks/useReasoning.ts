"use client";

import { useCallback, useRef, useState } from "react";
import { LENSES, type ReasoningState } from "@/lib/types";
import { API_URL } from "@/lib/utils";

const initialAgents = () =>
  Object.fromEntries(
    LENSES.map((l) => [l.key, { key: l.key, content: "", streaming: false, complete: false }])
  );

const initialState: ReasoningState = {
  phase: "idle",
  debateRound: 0,
  agents: initialAgents(),
  debates: [],
  synthesis: "",
  synthesisStreaming: false,
  synthesisAgreements: [],
  synthesisTradeOffs: [],
  sessionId: null,
};

export function useReasoning() {
  const [state, setState] = useState<ReasoningState>(initialState);
  const [loading, setLoading] = useState(false);
  const abortRef = useRef<AbortController | null>(null);

  const reset = useCallback(() => {
    setState({ ...initialState, agents: initialAgents() });
    setLoading(false);
  }, []);

  const abort = useCallback(() => {
    abortRef.current?.abort();
    setLoading(false);
  }, []);

  const analyze = useCallback(async (question: string, rounds: number = 2) => {
    reset();
    setLoading(true);

    const controller = new AbortController();
    abortRef.current = controller;

    try {
      const res = await fetch(`${API_URL}/api/analyze`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question, rounds }),
        signal: controller.signal,
      });

      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      if (!res.body) throw new Error("No response body");

      const reader = res.body.getReader();
      const decoder = new TextDecoder();
      let buffer = "";

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split("\n");
        buffer = lines.pop() || "";

        let eventType = "";

        for (const line of lines) {
          if (line.startsWith("event: ")) {
            eventType = line.slice(7).trim();
          } else if (line.startsWith("data: ")) {
            const eventData = line.slice(6).trim();
            if (eventType && eventData) {
              try {
                const data = JSON.parse(eventData);
                handleEvent(eventType, data, setState);
              } catch {
                // skip malformed
              }
              eventType = "";
            }
          }
        }
      }
    } catch (err: unknown) {
      if (err instanceof Error && err.name === "AbortError") return;
      console.error("Analysis error:", err);
    } finally {
      setLoading(false);
    }
  }, [reset]);

  return { state, loading, analyze, abort, reset };
}

function handleEvent(
  event: string,
  data: Record<string, unknown>,
  setState: React.Dispatch<React.SetStateAction<ReasoningState>>
) {
  switch (event) {
    case "lens_start":
      setState((s) => ({
        ...s,
        phase: "analysis",
        agents: {
          ...s.agents,
          [data.lens as string]: {
            ...s.agents[data.lens as string],
            streaming: true,
          },
        },
      }));
      break;

    case "lens_chunk":
      setState((s) => ({
        ...s,
        agents: {
          ...s.agents,
          [data.lens as string]: {
            ...s.agents[data.lens as string],
            content: s.agents[data.lens as string].content + (data.chunk as string),
          },
        },
      }));
      break;

    case "lens_complete":
      setState((s) => ({
        ...s,
        agents: {
          ...s.agents,
          [data.lens as string]: {
            key: data.lens as string,
            content: data.content as string,
            streaming: false,
            complete: true,
          },
        },
      }));
      break;

    case "debate_start":
      setState((s) => ({
        ...s,
        phase: "debate",
        debateRound: data.round as number,
        debates: [
          ...s.debates,
          {
            round: data.round as number,
            from: data.from as string,
            to: data.to as string,
            content: "",
            streaming: true,
            complete: false,
          },
        ],
      }));
      break;

    case "debate_chunk":
      setState((s) => {
        const debates = [...s.debates];
        const idx = debates.findLastIndex(
          (d) => d.round === (data.round as number) && d.from === (data.from as string) && d.to === (data.to as string)
        );
        if (idx >= 0) {
          debates[idx] = { ...debates[idx], content: debates[idx].content + (data.chunk as string) };
        }
        return { ...s, debates };
      });
      break;

    case "debate_complete":
      setState((s) => {
        const debates = [...s.debates];
        const idx = debates.findLastIndex(
          (d) => d.round === (data.round as number) && d.from === (data.from as string) && d.to === (data.to as string)
        );
        if (idx >= 0) {
          debates[idx] = {
            ...debates[idx],
            content: data.content as string,
            streaming: false,
            complete: true,
          };
        }
        return { ...s, debates };
      });
      break;

    case "synthesis_start":
      setState((s) => ({ ...s, phase: "synthesis", synthesisStreaming: true }));
      break;

    case "synthesis_chunk":
      setState((s) => ({ ...s, synthesis: s.synthesis + (data.chunk as string) }));
      break;

    case "synthesis_complete":
      setState((s) => ({
        ...s,
        synthesis: data.content as string,
        synthesisStreaming: false,
        synthesisAgreements: (data.agreements as string[]) || [],
        synthesisTradeOffs: (data.trade_offs as string[]) || [],
      }));
      break;

    case "done":
      setState((s) => ({
        ...s,
        phase: "done",
        sessionId: data.session_id as string,
      }));
      break;
  }
}
