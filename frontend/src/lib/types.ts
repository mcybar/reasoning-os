export type LensId = "lambda" | "sigma" | "omega" | "phi" | "psi" | "delta";

export interface LensInfo {
  key: LensId;
  name: string;
  symbol: string;
  color: string;
  description: string;
}

export const LENSES: LensInfo[] = [
  { key: "lambda", name: "Formal Ontologist", symbol: "\u039B", color: "#8b5cf6", description: "Semantic precision & formal correctness" },
  { key: "sigma", name: "Systems Engineer", symbol: "\u03A3", color: "#3b82f6", description: "What ships, scales & works" },
  { key: "omega", name: "Evolutionary Strategist", symbol: "\u03A9", color: "#10b981", description: "What compounds over time" },
  { key: "phi", name: "Adversarial Critic", symbol: "\u03A6", color: "#ef4444", description: "What breaks & hidden assumptions" },
  { key: "psi", name: "Economic Structuralist", symbol: "\u03A8", color: "#f59e0b", description: "Total cost & incentive alignment" },
  { key: "delta", name: "Epistemological Skeptic", symbol: "\u0394", color: "#6b7280", description: "What you don't know you don't know" },
];

export type Phase = "idle" | "analysis" | "debate" | "synthesis" | "done";

export interface AgentState {
  key: string;
  content: string;
  streaming: boolean;
  complete: boolean;
}

export interface DebateEntry {
  round: number;
  from: string;
  to?: string;
  content: string;
  streaming: boolean;
  complete: boolean;
}

export interface ReasoningState {
  phase: Phase;
  debateRound: number;
  agents: Record<string, AgentState>;
  debates: DebateEntry[];
  synthesis: string;
  synthesisStreaming: boolean;
  synthesisAgreements: string[];
  synthesisTradeOffs: string[];
  sessionId: string | null;
}
