"use client";

import React, { useState } from "react";
import { Message } from "@/types";

interface MessageBubbleProps {
  message: Message;
}

export default function MessageBubble({ message }: MessageBubbleProps) {
  const [showCypher, setShowCypher] = useState(false);
  const [showGraphData, setShowGraphData] = useState(false);
  const isUser = message.role === "user";

  return (
    <div className={`flex ${isUser ? "justify-end" : "justify-start"} animate-fade-in`}>
      <div className={`flex ${isUser ? "flex-row-reverse" : "flex-row"} gap-3 items-end max-w-[95%]`}> 
        {!isUser && (
          <div className="w-11 h-11 rounded-3xl bg-[rgba(59,130,246,0.12)] border border-[rgba(59,130,246,0.2)] flex items-center justify-center text-[var(--color-graph-accent)]">
            <span className="text-base font-semibold">KG</span>
          </div>
        )}

        <div className={`rounded-[32px] border p-5 max-w-full break-words ${isUser ? "bg-[var(--color-user-bubble)] border-[var(--color-user-bubble-border)] text-white" : "bg-[var(--color-assistant-bubble)] border-[var(--color-assistant-bubble-border)] text-[var(--color-text-primary)]"}`}>
          <div className="flex flex-wrap items-center justify-between gap-3 mb-3">
            <div>
              <p className={`text-[11px] font-semibold uppercase tracking-[0.22em] ${isUser ? "text-[var(--color-user-accent)]" : "text-[var(--color-assistant-accent)]"}`}>
                {isUser ? "You" : "KG Assistant"}
              </p>
            </div>
            <span className="text-[10px] text-[var(--color-text-muted)]">
              {message.timestamp.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}
            </span>
          </div>

          <p className="text-base leading-7 whitespace-pre-wrap break-words">{message.content}</p>

          {!isUser && (
            <div className="mt-4 flex flex-wrap gap-2">
              {message.source && (
                <span className="inline-flex items-center gap-1 rounded-full border px-2.5 py-1 text-[10px] font-semibold uppercase tracking-[0.18em]" style={{ borderColor: message.source === "graph" ? "rgba(59,130,246,0.25)" : "rgba(56,189,248,0.25)", background: message.source === "graph" ? "rgba(59,130,246,0.08)" : "rgba(56,189,248,0.08)", color: message.source === "graph" ? "#93c5fd" : "#7dd3fc" }}>
                  {message.source === "graph" ? "Graph" : "Vector"}
                </span>
              )}
              {message.result_count !== undefined && (
                <span className="inline-flex items-center rounded-full border px-2.5 py-1 text-[10px] font-semibold uppercase tracking-[0.18em]" style={{ borderColor: message.result_count >= 5 ? "rgba(52,211,153,0.25)" : message.result_count >= 2 ? "rgba(251,191,36,0.25)" : "rgba(239,68,68,0.25)", background: message.result_count >= 5 ? "rgba(52,211,153,0.08)" : message.result_count >= 2 ? "rgba(251,191,36,0.08)" : "rgba(239,68,68,0.08)", color: message.result_count >= 5 ? "#34d399" : message.result_count >= 2 ? "#fbbf24" : "#ef4444" }}>
                  {message.result_count >= 5 ? "High" : message.result_count >= 2 ? "Medium" : "Low"} confidence
                </span>
              )}
              {message.used_fallback && (
                <span className="inline-flex items-center rounded-full border border-[rgba(56,189,248,0.25)] bg-[rgba(56,189,248,0.08)] px-2.5 py-1 text-[10px] font-semibold uppercase tracking-[0.18em] text-[#7dd3fc]">
                  Fallback
                </span>
              )}
            </div>
          )}

          {message.cypher && (
            <div className="mt-4">
              <button
                onClick={() => setShowCypher(!showCypher)}
                className="inline-flex items-center gap-2 text-[11px] font-semibold text-[var(--color-accent)] hover:text-[var(--color-accent-hover)] transition-colors"
              >
                <span>{showCypher ? "Hide" : "View"} Cypher</span>
              </button>

              {showCypher && (
                <pre className="mt-3 overflow-x-auto rounded-3xl border border-[var(--color-border)] bg-[rgba(15,23,42,0.9)] p-4 text-[11px] leading-6 text-[var(--color-text-secondary)] break-words">
                  {message.cypher}
                </pre>
              )}
            </div>
          )}

          {message.graphData && message.graphData.length > 0 && (
            <div className="mt-4">
              <button
                onClick={() => setShowGraphData(!showGraphData)}
                className="inline-flex items-center gap-2 text-[11px] font-semibold text-[var(--color-accent)] hover:text-[var(--color-accent-hover)] transition-colors"
              >
                <span>{showGraphData ? "Hide" : "View"} Graph Data</span>
              </button>

              {showGraphData && (
                <pre className="mt-3 max-h-48 overflow-y-auto rounded-3xl border border-[var(--color-border)] bg-[rgba(15,23,42,0.9)] p-4 text-[11px] leading-6 text-[var(--color-text-secondary)] break-words">
                  {JSON.stringify(message.graphData, null, 2)}
                </pre>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
