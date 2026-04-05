"use client";

import React, { useCallback, useEffect, useState } from "react";
import {
  ReactFlow,
  Background,
  Controls,
  Node,
  Edge,
  useNodesState,
  useEdgesState,
  BackgroundVariant,
  ConnectionMode,
} from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import { GraphNode, GraphEdge, GraphPreviewData } from "@/types";

const API_BASE = "http://localhost:8000";

interface GraphPanelProps {
  refreshKey: number;
  getAuthHeaders?: () => Promise<HeadersInit>;
}

/* ── Node & Edge Styling ─────────────────────────── */

const nodeStyle: React.CSSProperties = {
  background: "linear-gradient(135deg, rgba(196, 181, 253, 0.15) 0%, rgba(139, 92, 246, 0.2) 100%)",
  color: "#c4b5fd",
  border: "1px solid rgba(196, 181, 253, 0.3)",
  borderRadius: "14px",
  padding: "8px 16px",
  fontSize: "11px",
  fontWeight: 600,
  fontFamily: "'Inter', system-ui, sans-serif",
  boxShadow: "0 4px 16px rgba(139, 92, 246, 0.1)",
  minWidth: "80px",
  textAlign: "center" as const,
  backdropFilter: "blur(8px)",
};

const edgeStyle: React.CSSProperties = {
  stroke: "rgba(196, 181, 253, 0.5)",
  strokeWidth: 1.5,
};

/* ── Layout ───────────────────────────────────────── */

function layoutNodes(graphNodes: GraphNode[]): Node[] {
  const count = graphNodes.length;
  const centerX = 300;
  const centerY = 250;
  const radius = Math.max(180, count * 25);

  return graphNodes.map((gn, i) => {
    const angle = (2 * Math.PI * i) / count - Math.PI / 2;
    return {
      id: gn.id,
      data: { label: gn.label },
      position: {
        x: centerX + radius * Math.cos(angle),
        y: centerY + radius * Math.sin(angle),
      },
      style: nodeStyle,
      type: "default",
    };
  });
}

function buildEdges(graphEdges: GraphEdge[]): Edge[] {
  return graphEdges.map((ge, i) => ({
    id: `e-${i}`,
    source: ge.source,
    target: ge.target,
    label: ge.label,
    animated: true,
    style: edgeStyle,
    labelStyle: {
      fill: "#9898b8",
      fontSize: 9,
      fontWeight: 500,
      fontFamily: "'Inter', system-ui, sans-serif",
    },
    labelBgStyle: {
      fill: "#0b0b18",
      fillOpacity: 0.9,
    },
    labelBgPadding: [6, 3] as [number, number],
    labelBgBorderRadius: 8,
  }));
}

/* ── Component ────────────────────────────────────── */

export default function GraphPanel({ refreshKey, getAuthHeaders }: GraphPanelProps) {
  const [nodes, setNodes, onNodesChange] = useNodesState<Node>([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState<Edge>([]);
  const [status, setStatus] = useState<"idle" | "loading" | "loaded" | "error">("idle");
  const [errorMsg, setErrorMsg] = useState("");

  const fetchGraph = useCallback(async () => {
    setStatus("loading");
    try {
      const headers: HeadersInit = {};
      if (getAuthHeaders) {
        const authHeaders = await getAuthHeaders();
        Object.assign(headers, authHeaders);
      }

      const res = await fetch(`${API_BASE}/graph-preview`, { headers });
      if (!res.ok) throw new Error("Failed to fetch graph preview");

      const data: GraphPreviewData = await res.json();

      if (!data.nodes || data.nodes.length === 0) {
        setNodes([]);
        setEdges([]);
        setStatus("idle");
        return;
      }

      setNodes(layoutNodes(data.nodes));
      setEdges(buildEdges(data.edges));
      setStatus("loaded");
    } catch (err) {
      console.error("Graph preview error:", err);
      setErrorMsg("Graph preview unavailable");
      setStatus("error");
    }
  }, [setNodes, setEdges, getAuthHeaders]);

  useEffect(() => {
    fetchGraph();
  }, [fetchGraph, refreshKey]);

  /* ── Loading State ──────────────────────── */
  if (status === "loading") {
    return (
      <div className="h-full flex items-center justify-center">
        <div className="text-center">
          <div
            className="w-10 h-10 mx-auto mb-3 rounded-full border-2 border-t-transparent animate-spin"
            style={{ borderColor: "rgba(196, 181, 253, 0.4)", borderTopColor: "transparent" }}
          />
          <p className="text-[10px] text-[var(--color-text-muted)]">Loading graph…</p>
        </div>
      </div>
    );
  }

  /* ── Error State ────────────────────────── */
  if (status === "error") {
    return (
      <div className="h-full flex items-center justify-center">
        <div className="text-center px-4">
          <div
            className="w-12 h-12 mx-auto mb-3 rounded-xl flex items-center justify-center"
            style={{ background: "rgba(248, 113, 113, 0.1)", border: "1px solid rgba(248, 113, 113, 0.2)" }}
          >
            <svg className="w-6 h-6 text-[var(--color-error)]" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M12 9v2m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
          </div>
          <p className="text-xs text-[var(--color-text-secondary)]">{errorMsg}</p>
          <button
            onClick={fetchGraph}
            className="mt-3 text-[10px] font-semibold text-[var(--color-graph-accent)] hover:brightness-125 transition-all"
          >
            Retry
          </button>
        </div>
      </div>
    );
  }

  /* ── Empty State ────────────────────────── */
  if (status === "idle" || nodes.length === 0) {
    return (
      <div className="h-full flex items-center justify-center">
        <div className="text-center px-4">
          <div
            className="w-16 h-16 mx-auto mb-4 rounded-xl flex items-center justify-center"
            style={{
              background: "rgba(196, 181, 253, 0.06)",
              border: "1px solid rgba(196, 181, 253, 0.12)",
            }}
          >
            <svg className="w-8 h-8 text-[var(--color-graph-accent)]" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1}>
              <circle cx="12" cy="5" r="2" />
              <circle cx="5" cy="19" r="2" />
              <circle cx="19" cy="19" r="2" />
              <path d="M12 7v4M7.5 17.5L10.5 13M16.5 17.5L13.5 13" />
            </svg>
          </div>
          <p className="text-xs font-semibold text-[var(--color-text-secondary)] mb-1">
            No Graph Data
          </p>
          <p className="text-[10px] text-[var(--color-text-muted)] max-w-[180px] mx-auto">
            Upload a document to visualize the knowledge graph
          </p>
        </div>
      </div>
    );
  }

  /* ── Graph View ─────────────────────────── */
  return (
    <div className="h-full w-full" style={{ background: "#06060e" }}>
      <ReactFlow
        nodes={nodes}
        edges={edges}
        onNodesChange={onNodesChange}
        onEdgesChange={onEdgesChange}
        connectionMode={ConnectionMode.Loose}
        fitView
        fitViewOptions={{ padding: 0.3 }}
        proOptions={{ hideAttribution: true }}
        minZoom={0.3}
        maxZoom={2}
      >
        <Background
          variant={BackgroundVariant.Dots}
          gap={20}
          size={1}
          color="rgba(196, 181, 253, 0.06)"
        />
        <Controls
          showInteractive={false}
          style={{
            background: "#0b0b18",
            border: "1px solid rgba(196, 181, 253, 0.12)",
            borderRadius: "12px",
          }}
        />
      </ReactFlow>
    </div>
  );
}
