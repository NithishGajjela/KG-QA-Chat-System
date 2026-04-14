"use client";

import React, { useState } from "react";
import { Message } from "@/types";

export default function MessageBubble({ message }: { message: Message }) {
  const [showCypher,    setShowCypher]    = useState(false);
  const [showGraphData, setShowGraphData] = useState(false);
  const isUser = message.role === "user";

  return (
    <div className={`flex ${isUser ? "justify-end" : "justify-start"} animate-fade-in`}>
      <div className={`flex gap-2.5 items-end ${isUser ? "flex-row-reverse" : "flex-row"} max-w-[82%]`}>

        {/* Avatar — assistant only */}
        {!isUser && (
          <div className="w-7 h-7 rounded-lg shrink-0 flex items-center justify-center bg-[rgba(99,102,241,0.12)] border border-[rgba(99,102,241,0.2)] text-[var(--color-accent)]">
            <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <circle cx="12" cy="5" r="2"/><circle cx="5" cy="19" r="2"/><circle cx="19" cy="19" r="2"/>
              <path d="M12 7v4M7.5 17.5L10.5 13M16.5 17.5L13.5 13"/>
            </svg>
          </div>
        )}

        {/* Bubble */}
        <div className={`rounded-2xl px-4 py-3 min-w-0 ${
          isUser
            ? "bg-[rgba(99,102,241,0.18)] border border-[rgba(99,102,241,0.28)] text-[var(--color-text-primary)]"
            : "bg-[var(--color-surface-light)] border border-[var(--color-border)] text-[var(--color-text-primary)]"
        }`}>
          {/* Role + time */}
          <div className="flex items-center gap-2 mb-2">
            <span className={`text-[10px] font-semibold uppercase tracking-wider ${isUser ? "text-[var(--color-user-accent)]" : "text-[var(--color-text-muted)]"}`}>
              {isUser ? "You" : "KG Assistant"}
            </span>
            <span className="text-[10px] text-[var(--color-text-muted)] ml-auto">
              {new Date(message.timestamp).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}
            </span>
          </div>

          {/* Content */}
          <p className="text-sm leading-6 whitespace-pre-wrap break-words">
            {message.content}
          </p>

          {/* Source badges — assistant only */}
          {!isUser && (message.source || message.result_count !== undefined || message.used_fallback) && (
            <div className="flex flex-wrap gap-1.5 mt-2.5">
              {message.source && (
                <Badge
                  label={message.source === "graph" ? "Graph" : "Vector"}
                  color={message.source === "graph" ? "indigo" : "sky"}
                />
              )}
              {message.result_count !== undefined && (
                <Badge
                  label={message.result_count >= 5 ? "High confidence" : message.result_count >= 2 ? "Medium" : "Low"}
                  color={message.result_count >= 5 ? "green" : message.result_count >= 2 ? "amber" : "red"}
                />
              )}
              {message.used_fallback && <Badge label="Fallback" color="sky" />}
            </div>
          )}

          {/* Cypher toggle */}
          {message.cypher && (
            <div className="mt-3">
              <button
                onClick={() => setShowCypher(v => !v)}
                className="text-[11px] font-medium text-[var(--color-accent)] hover:text-[var(--color-accent-hover)] transition-colors"
              >
                {showCypher ? "Hide" : "Show"} Cypher query
              </button>
              {showCypher && (
                <pre className="mt-2 overflow-x-auto rounded-lg border border-[var(--color-border)] bg-[var(--color-bg-primary)] p-3 text-[10px] leading-5 text-[var(--color-text-secondary)] font-mono whitespace-pre-wrap break-all">
                  {message.cypher}
                </pre>
              )}
            </div>
          )}

          {/* Graph data toggle */}
          {message.graphData && message.graphData.length > 0 && (
            <div className="mt-2">
              <button
                onClick={() => setShowGraphData(v => !v)}
                className="text-[11px] font-medium text-[var(--color-accent)] hover:text-[var(--color-accent-hover)] transition-colors"
              >
                {showGraphData ? "Hide" : "Show"} graph data ({message.graphData.length})
              </button>
              {showGraphData && (
                <pre className="mt-2 max-h-40 overflow-y-auto rounded-lg border border-[var(--color-border)] bg-[var(--color-bg-primary)] p-3 text-[10px] leading-5 text-[var(--color-text-secondary)] font-mono whitespace-pre-wrap break-all">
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

function Badge({ label, color }: { label: string; color: string }) {
  const styles: Record<string, string> = {
    indigo: "bg-[rgba(99,102,241,0.1)] border-[rgba(99,102,241,0.25)] text-[#a5b4fc]",
    sky:    "bg-[rgba(56,189,248,0.1)]  border-[rgba(56,189,248,0.25)]  text-[#7dd3fc]",
    green:  "bg-[rgba(52,211,153,0.1)]  border-[rgba(52,211,153,0.25)]  text-[#6ee7b7]",
    amber:  "bg-[rgba(251,191,36,0.1)]  border-[rgba(251,191,36,0.25)]  text-[#fcd34d]",
    red:    "bg-[rgba(248,113,113,0.1)] border-[rgba(248,113,113,0.25)] text-[#fca5a5]",
  };
  return (
    <span className={`inline-flex items-center rounded-full border px-2 py-0.5 text-[9px] font-semibold uppercase tracking-wider ${styles[color] ?? styles.indigo}`}>
      {label}
    </span>
  );
}