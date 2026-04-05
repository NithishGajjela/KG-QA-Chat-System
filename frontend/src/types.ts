// ── Message Types ────────────────────────────────

export interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  cypher?: string;
  graphData?: Record<string, unknown>[];
  // new fields added by backend during upgrades
  result_count?: number;
  used_fallback?: boolean;
  source?: "graph" | "vector";
  timestamp: Date;
}

// ── Conversation Types ──────────────────────────

export interface Conversation {
  id: string;
  title: string;
  messages: Message[];
  createdAt: Date;
  updatedAt: Date;
}

// ── Serialized versions for localStorage ────────

export interface SerializedMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  cypher?: string;
  graphData?: Record<string, unknown>[];
  timestamp: string;
}

export interface SerializedConversation {
  id: string;
  title: string;
  messages: SerializedMessage[];
  createdAt: string;
  updatedAt: string;
}

// ── Graph Types ─────────────────────────────────

export interface GraphNode {
  id: string;
  label: string;
}

export interface GraphEdge {
  source: string;
  target: string;
  label: string;
}

export interface GraphPreviewData {
  nodes: GraphNode[];
  edges: GraphEdge[];
}
