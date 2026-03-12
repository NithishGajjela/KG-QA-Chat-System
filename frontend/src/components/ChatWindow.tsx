"use client";

import React, { useRef, useEffect } from "react";
import { Message } from "@/types";
import MessageBubble from "./MessageBubble";
import TypingIndicator from "./TypingIndicator";

interface ChatWindowProps {
  messages: Message[];
  isLoading: boolean;
  conversationTitle: string;
  showGraphPanel: boolean;
  onToggleGraph: () => void;
}

export default function ChatWindow({ messages, isLoading, conversationTitle, showGraphPanel, onToggleGraph }: ChatWindowProps) {
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isLoading]);

  return (
    <div className="flex-1 flex flex-col min-h-0">
      {/* ── Chat Header ───────────────────── */}
      <div className="shrink-0 px-8 py-4 border-b border-[var(--color-border)] bg-[rgba(16,16,36,0.5)] backdrop-blur-md rounded-t-2xl z-20">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-4">
            <div className="w-10 h-10 rounded-xl flex items-center justify-center"
                 style={{
                   background: "linear-gradient(135deg, rgba(56, 189, 248, 0.1), rgba(167, 139, 250, 0.15))",
                   border: "1px solid rgba(56, 189, 248, 0.2)"
                 }}>
              <svg className="w-5 h-5 text-[var(--color-chat-accent)]" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                <path strokeLinecap="round" strokeLinejoin="round"
                  d="M9.813 15.904L9 18.75l-.813-2.846a4.5 4.5 0 00-3.09-3.09L2.25 12l2.846-.813a4.5 4.5 0 003.09-3.09L9 5.25l.813 2.846a4.5 4.5 0 003.09 3.09L15.75 12l-2.846.813a4.5 4.5 0 00-3.09 3.09z" />
              </svg>
            </div>
            <div>
              <h2 className="text-base font-bold text-[var(--color-text-primary)]">{conversationTitle}</h2>
              <p className="text-xs text-[var(--color-text-muted)] mt-0.5">
                {messages.length} message{messages.length !== 1 ? "s" : ""} · Powered by Gemini + Neo4j
              </p>
            </div>
          </div>
          
          <button
            onClick={onToggleGraph}
            className={`px-4 py-2 rounded-xl transition-all duration-300 flex items-center gap-2 text-sm font-semibold border ${showGraphPanel ? 'bg-[var(--color-graph-glow)] text-[var(--color-graph-accent)] border-[var(--color-graph-border)]' : 'bg-transparent text-[var(--color-text-muted)] border-transparent hover:text-[var(--color-graph-accent)] hover:bg-[var(--color-graph-glow)] hover:border-[var(--color-graph-border)]'}`}
            aria-label={showGraphPanel ? "Hide graph panel" : "Show graph panel"}
          >
            <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              {showGraphPanel ? (
                <path strokeLinecap="round" strokeLinejoin="round" d="M13 5l7 7-7 7M5 5l7 7-7 7" />
              ) : (
                <path strokeLinecap="round" strokeLinejoin="round" d="M4 6h16M4 12h16m-7 6h7" />
              )}
            </svg>
            <span className="hidden sm:block">{showGraphPanel ? "Hide Graph" : "Show Graph"}</span>
          </button>
        </div>
      </div>

      {/* ── Messages Area ─────────────────── */}
      <div className="flex-1 flex flex-col overflow-y-auto px-6 py-6 pb-24 space-y-4 min-w-0">
        {messages.length === 0 && !isLoading && (
          <div className="flex flex-col items-center justify-center h-full animate-slide-up">
            {/* Animated icon */}
            <div
              className="w-20 h-20 rounded-2xl flex items-center justify-center mb-6 animate-float"
              style={{
                background: "linear-gradient(135deg, rgba(45, 212, 191, 0.1), rgba(56, 189, 248, 0.08), rgba(139, 92, 246, 0.08))",
                border: "1px solid rgba(100, 100, 180, 0.15)",
                boxShadow: "0 8px 32px rgba(45, 212, 191, 0.08)",
              }}
            >
              <svg className="w-10 h-10" fill="none" viewBox="0 0 24 24" stroke="url(#icon-gradient)" strokeWidth={1.2}>
                <defs>
                  <linearGradient id="icon-gradient" x1="0%" y1="0%" x2="100%" y2="100%">
                    <stop offset="0%" stopColor="#2dd4bf" />
                    <stop offset="50%" stopColor="#38bdf8" />
                    <stop offset="100%" stopColor="#a78bfa" />
                  </linearGradient>
                </defs>
                <path strokeLinecap="round" strokeLinejoin="round"
                  d="M9.813 15.904L9 18.75l-.813-2.846a4.5 4.5 0 00-3.09-3.09L2.25 12l2.846-.813a4.5 4.5 0 003.09-3.09L9 5.25l.813 2.846a4.5 4.5 0 003.09 3.09L15.75 12l-2.846.813a4.5 4.5 0 00-3.09 3.09zM18.259 8.715L18 9.75l-.259-1.035a3.375 3.375 0 00-2.455-2.456L14.25 6l1.036-.259a3.375 3.375 0 002.455-2.456L18 2.25l.259 1.035a3.375 3.375 0 002.455 2.456L21.75 6l-1.036.259a3.375 3.375 0 00-2.455 2.456z" />
              </svg>
            </div>

            <h2 className="text-2xl font-bold gradient-text mb-3">
              Build your Knowledge Graph
            </h2>
            <p className="text-[var(--color-text-secondary)] text-sm text-center max-w-md mb-8 leading-relaxed">
              Upload a document to automatically extract entities and relationships. Ask questions powered by Graph Reasoning with full transparency.
            </p>

            <button
              onClick={() => document.getElementById("hidden-file-input")?.click()}
              className="flex items-center gap-2 px-6 py-3.5 rounded-xl text-sm font-bold transition-all duration-300 btn-gradient mb-10 shadow-lg"
            >
              <svg className="w-5 h-5 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M12 4v16m8-8H4" />
              </svg>
              Upload Document
            </button>

            {/* Suggestion chips */}
            <div className="flex flex-wrap justify-center gap-3 max-w-lg">
              {[
                { icon: "📄", text: "Process research papers" },
                { icon: "🔍", text: "What entities are in the graph?" },
                { icon: "🧠", text: "How are concepts connected?" },
                { icon: "⚡", text: "Summarize the knowledge graph" },
              ].map((suggestion) => (
                <div
                  key={suggestion.text}
                  className="px-4 py-2.5 rounded-xl text-xs font-medium
                             transition-all duration-200 cursor-default"
                  style={{
                    background: "rgba(16, 16, 36, 0.5)",
                    border: "1px solid rgba(100, 100, 180, 0.15)",
                    color: "var(--color-text-secondary)",
                  }}
                >
                  <span className="mr-2 text-sm">{suggestion.icon}</span>
                  {suggestion.text}
                </div>
              ))}
            </div>
          </div>
        )}

        {messages.map((msg) => (
          <div className="mb-4 w-full">
            <MessageBubble key={msg.id} message={msg} />
          </div>
        ))}

        {isLoading && <TypingIndicator />}

        <div ref={bottomRef} />
      </div>
    </div>
  );
}
