"use client";

import React, { useCallback, useEffect, useMemo } from "react";
import {
  ReactFlow, Background, Controls,
  Node, Edge, useNodesState, useEdgesState,
  BackgroundVariant, ConnectionMode, MarkerType,
} from "@xyflow/react";
// @ts-ignore - CSS module has no type declarations
import "@xyflow/react/dist/style.css";
import { GraphNode, GraphEdge, GraphPreviewData } from "@/types";

const API_BASE = "http://localhost:8000";

interface Props { refreshKey: number; getAuthHeaders?: () => Promise<HeadersInit>; }

/* ── Force-directed layout (replaces circle) ──────
   Runs a few iterations of a simple repulsion + spring
   simulation so nodes spread out naturally instead of
   forming an unreadable ring. */
function forceLayout(nodes: GraphNode[], edges: GraphEdge[]): Node[] {
  const W = 600, H = 500;
  const pos: Record<string, { x: number; y: number }> = {};

  // Initialise in a loose grid to avoid singularities
  nodes.forEach((n, i) => {
    const cols = Math.ceil(Math.sqrt(nodes.length));
    pos[n.id] = {
      x: (i % cols) * 120 + 60 + Math.random() * 20,
      y: Math.floor(i / cols) * 100 + 60 + Math.random() * 20,
    };
  });

  const edgeSet = new Set(edges.map(e => `${e.source}|${e.target}`));

  // 60 iterations of force simulation
  for (let iter = 0; iter < 60; iter++) {
    const force: Record<string, { fx: number; fy: number }> = {};
    nodes.forEach(n => { force[n.id] = { fx: 0, fy: 0 }; });

    // Repulsion between all pairs
    for (let i = 0; i < nodes.length; i++) {
      for (let j = i + 1; j < nodes.length; j++) {
        const a = nodes[i].id, b = nodes[j].id;
        const dx = pos[a].x - pos[b].x;
        const dy = pos[a].y - pos[b].y;
        const dist = Math.max(Math.sqrt(dx * dx + dy * dy), 1);
        const repulsion = 4000 / (dist * dist);
        force[a].fx += (dx / dist) * repulsion;
        force[a].fy += (dy / dist) * repulsion;
        force[b].fx -= (dx / dist) * repulsion;
        force[b].fy -= (dy / dist) * repulsion;
      }
    }

    // Spring attraction along edges
    edges.forEach(e => {
      if (!pos[e.source] || !pos[e.target]) return;
      const dx = pos[e.target].x - pos[e.source].x;
      const dy = pos[e.target].y - pos[e.source].y;
      const dist = Math.max(Math.sqrt(dx * dx + dy * dy), 1);
      const spring = (dist - 140) * 0.06;
      force[e.source].fx += (dx / dist) * spring;
      force[e.source].fy += (dy / dist) * spring;
      force[e.target].fx -= (dx / dist) * spring;
      force[e.target].fy -= (dy / dist) * spring;
    });

    // Apply forces with damping
    nodes.forEach(n => {
      pos[n.id].x = Math.max(40, Math.min(W - 40, pos[n.id].x + force[n.id].fx * 0.1));
      pos[n.id].y = Math.max(40, Math.min(H - 40, pos[n.id].y + force[n.id].fy * 0.1));
    });
  }

  return nodes.map(n => ({
    id: n.id,
    data: { label: n.label },
    position: pos[n.id],
    style: {
      background: "rgba(99,102,241,0.12)",
      color: "#a5b4fc",
      border: "1px solid rgba(99,102,241,0.3)",
      borderRadius: "10px",
      padding: "5px 10px",
      fontSize: "10px",
      fontWeight: 600,
      fontFamily: "Inter, system-ui, sans-serif",
      maxWidth: "120px",
      textAlign: "center" as const,
      wordBreak: "break-word" as const,
    },
    type: "default",
  }));
}

function buildEdges(graphEdges: GraphEdge[]): Edge[] {
  return graphEdges.map((e, i) => ({
    id: `e-${i}`,
    source: e.source,
    target: e.target,
    label: e.label,
    animated: false,                           // animated edges hurt perf with 30 nodes
    style: { stroke: "rgba(99,102,241,0.35)", strokeWidth: 1 },
    markerEnd: { type: MarkerType.ArrowClosed, color: "rgba(99,102,241,0.5)", width: 12, height: 12 },
    labelStyle: { fill: "#64748b", fontSize: 8, fontFamily: "Inter, system-ui, sans-serif" },
    labelBgStyle: { fill: "#0a0a14", fillOpacity: 0.9 },
    labelBgPadding: [4, 2] as [number, number],
    labelBgBorderRadius: 4,
  }));
}

export default function GraphPanel({ refreshKey, getAuthHeaders }: Props) {
  const [nodes, setNodes, onNodesChange] = useNodesState<Node>([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState<Edge>([]);
  const [status, setStatus] = React.useState<"idle" | "loading" | "loaded" | "error">("idle");
  const [errorMsg, setErrorMsg] = React.useState("");

  const fetchGraph = useCallback(async () => {
    setStatus("loading");
    try {
      const headers: HeadersInit = getAuthHeaders ? await getAuthHeaders() : {};
      const res = await fetch(`${API_BASE}/graph-preview`, { headers });
      if (!res.ok) throw new Error("Fetch failed");
      const data: GraphPreviewData = await res.json();
      if (!data.nodes?.length) { setNodes([]); setEdges([]); setStatus("idle"); return; }
      setNodes(forceLayout(data.nodes, data.edges));
      setEdges(buildEdges(data.edges));
      setStatus("loaded");
    } catch {
      setErrorMsg("Graph preview unavailable");
      setStatus("error");
    }
  }, [setNodes, setEdges, getAuthHeaders]);

  useEffect(() => { fetchGraph(); }, [fetchGraph, refreshKey]);

  if (status === "loading") return (
    <div className="h-full flex items-center justify-center">
      <div className="text-center">
        <div className="w-8 h-8 mx-auto mb-2 rounded-full border border-t-transparent border-[var(--color-accent)] animate-spin"/>
        <p className="text-[10px] text-[var(--color-text-muted)]">Loading…</p>
      </div>
    </div>
  );

  if (status === "error") return (
    <div className="h-full flex items-center justify-center px-4 text-center">
      <div>
        <p className="text-xs text-[var(--color-text-muted)] mb-2">{errorMsg}</p>
        <button onClick={fetchGraph} className="btn-ghost text-xs">Retry</button>
      </div>
    </div>
  );

  if (!nodes.length) return (
    <div className="h-full flex items-center justify-center px-4 text-center">
      <div>
        <div className="w-10 h-10 rounded-xl flex items-center justify-center bg-[rgba(99,102,241,0.08)] border border-[rgba(99,102,241,0.12)] mx-auto mb-3">
          <svg className="w-5 h-5 text-[var(--color-accent)]" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
            <circle cx="12" cy="5" r="2"/><circle cx="5" cy="19" r="2"/><circle cx="19" cy="19" r="2"/>
            <path d="M12 7v4M7.5 17.5L10.5 13M16.5 17.5L13.5 13"/>
          </svg>
        </div>
        <p className="text-xs font-medium text-[var(--color-text-secondary)] mb-1">No graph yet</p>
        <p className="text-[10px] text-[var(--color-text-muted)]">Upload a document to visualize</p>
      </div>
    </div>
  );

  return (
    <div className="h-full w-full" style={{ background: "var(--color-bg-primary)" }}>
      <ReactFlow
        nodes={nodes} edges={edges}
        onNodesChange={onNodesChange} onEdgesChange={onEdgesChange}
        connectionMode={ConnectionMode.Loose}
        fitView fitViewOptions={{ padding: 0.2 }}
        proOptions={{ hideAttribution: true }}
        minZoom={0.2} maxZoom={2.5}
        nodesDraggable panOnScroll zoomOnScroll
      >
        <Background variant={BackgroundVariant.Dots} gap={24} size={0.8} color="rgba(99,102,241,0.06)"/>
        <Controls
          showInteractive={false}
          style={{ background: "var(--color-surface)", border: "1px solid var(--color-border)", borderRadius: "10px" }}
        />
      </ReactFlow>
    </div>
  );
}