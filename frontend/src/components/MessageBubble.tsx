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
      <div className="flex items-start gap-4 max-w-[85%]">
        {/* Avatar */}
        {!isUser && (
          <div
            className="w-10 h-10 rounded-xl shrink-0 flex items-center justify-center mt-1"
            style={{
              background: "linear-gradient(135deg, rgba(139, 92, 246, 0.2), rgba(196, 181, 253, 0.15))",
              border: "1px solid rgba(139, 92, 246, 0.3)",
            }}
          >
            <svg className="w-5 h-5 text-[var(--color-assistant-accent)]" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
              <path strokeLinecap="round" strokeLinejoin="round"
                d="M9.813 15.904L9 18.75l-.813-2.846a4.5 4.5 0 00-3.09-3.09L2.25 12l2.846-.813a4.5 4.5 0 003.09-3.09L9 5.25l.813 2.846a4.5 4.5 0 003.09 3.09L15.75 12l-2.846.813a4.5 4.5 0 00-3.09 3.09zM18.259 8.715L18 9.75l-.259-1.035a3.375 3.375 0 00-2.455-2.456L14.25 6l1.036-.259a3.375 3.375 0 002.455-2.456L18 2.25l.259 1.035a3.375 3.375 0 002.455 2.456L21.75 6l-1.036.259a3.375 3.375 0 00-2.455 2.456z" />
            </svg>
          </div>
        )}

        {/* Content bubble */}
        <div
          className={`rounded-2xl px-5 py-4 shadow-sm ${
            isUser
              ? "rounded-br-md"
              : "rounded-bl-md"
          }`}
          style={
            isUser
              ? {
                  background: "var(--color-user-bubble)",
                  border: "1px solid var(--color-user-bubble-border)",
                }
              : {
                  background: "var(--color-assistant-bubble)",
                  border: "1px solid var(--color-assistant-bubble-border)",
                }
          }
        >
          {/* Role label + timestamp */}
          <div className="flex items-center gap-2 mb-2">
            <span
              className={`text-xs font-semibold uppercase tracking-wider ${
                isUser ? "text-[var(--color-user-accent)]" : "text-[var(--color-assistant-accent)]"
              }`}
            >
              {isUser ? "You" : "KG Assistant"}
            </span>
            <span className="text-[10px] text-[var(--color-text-muted)]">
              {message.timestamp.toLocaleTimeString([], {
                hour: "2-digit",
                minute: "2-digit",
              })}
            </span>
          </div>

          {/* Message text */}
          <p className="text-base leading-relaxed whitespace-pre-wrap text-[var(--color-text-primary)]">
            {message.content}
          </p>

          {/* ── Result badges ───────────────── */}
          {!isUser && (
            <div>
              {message.result_count === 0 && !message.used_fallback && (
                <p className="text-yellow-600 text-xs mt-1">
                  ⚠️ No results found in knowledge graph
                </p>
              )}
              {message.used_fallback && (
                <p className="text-blue-500 text-xs mt-1">
                  🔍 Answer from document text (graph had no results)
                </p>
              )}
            </div>
          )}

          {/* ── Expandable: Cypher Query ──── */}
          {message.cypher && (
            <div className="mt-3 w-full max-w-full overflow-hidden">
              <button
                onClick={() => setShowCypher(!showCypher)}
                className="flex items-center gap-1.5 text-[10px] font-semibold
                           text-[var(--color-sidebar-accent)] hover:text-[var(--color-sidebar-accent-hover)]
                           transition-colors"
              >
                <svg
                  className={`w-3 h-3 transition-transform duration-200 ${showCypher ? "rotate-90" : ""}`}
                  fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}
                >
                  <path strokeLinecap="round" strokeLinejoin="round" d="M9 5l7 7-7 7" />
                </svg>
                Cypher Query
              </button>
              {showCypher && (
                <pre className="mt-2 p-3 rounded-xl text-[11px] font-mono overflow-x-auto
                                animate-fade-in max-w-full w-full whitespace-pre-wrap break-words"
                  style={{
                    background: "rgba(6, 6, 14, 0.6)",
                    border: "1px solid rgba(45, 212, 191, 0.15)",
                    color: "var(--color-success)",
                  }}
                >
                  {message.cypher}
                </pre>
              )}
            </div>
          )}

          {/* ── Expandable: Graph Data ───── */}
          {message.graphData && message.graphData.length > 0 && (
            <div className="mt-2 w-full max-w-full overflow-hidden">
              <button
                onClick={() => setShowGraphData(!showGraphData)}
                className="flex items-center gap-1.5 text-[10px] font-semibold
                           text-[var(--color-graph-accent)] hover:brightness-125
                           transition-all"
              >
                <svg
                  className={`w-3 h-3 transition-transform duration-200 ${showGraphData ? "rotate-90" : ""}`}
                  fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}
                >
                  <path strokeLinecap="round" strokeLinejoin="round" d="M9 5l7 7-7 7" />
                </svg>
                Graph Data ({message.graphData.length} results)
              </button>
              {showGraphData && (
                <pre className="mt-2 p-3 rounded-xl text-[11px] font-mono overflow-x-auto
                                max-h-48 overflow-y-auto animate-fade-in max-w-full w-full whitespace-pre-wrap break-words"
                  style={{
                    background: "rgba(6, 6, 14, 0.6)",
                    border: "1px solid rgba(196, 181, 253, 0.15)",
                    color: "var(--color-text-secondary)",
                  }}
                >
                  {JSON.stringify(message.graphData, null, 2)}
                </pre>
              )}
            </div>
          )}
        </div>

        {/* User avatar */}
        {isUser && (
          <div
            className="w-10 h-10 rounded-xl shrink-0 flex items-center justify-center mt-1 text-xs font-bold text-white shadow-sm"
            style={{
              background: "linear-gradient(135deg, #388ef8, #60a5fa)",
              border: "1px solid rgba(56, 142, 248, 0.4)",
            }}
          >
            U
          </div>
        )}
      </div>
    </div>
  );
}
