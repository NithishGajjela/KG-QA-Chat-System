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
      <div className="shrink-0 border-b border-[var(--color-border)] bg-[var(--color-surface-light)] px-6 py-5">
        <div className="flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
          <div>
            <p className="text-xs uppercase tracking-[0.3em] text-[var(--color-text-muted)] mb-2">
              Active chat
            </p>
            <h2 className="text-xl font-semibold text-[var(--color-text-primary)]">
              {conversationTitle}
            </h2>
            <p className="text-sm text-[var(--color-text-secondary)] mt-1">
              {messages.length} message{messages.length !== 1 ? "s" : ""} · Gemini + Neo4j
            </p>
          </div>

          <button
            onClick={onToggleGraph}
            className={`inline-flex items-center gap-2 rounded-2xl border px-4 py-2 text-sm font-semibold transition ${showGraphPanel ? "border-[var(--color-accent-border)] bg-[var(--color-accent)]/10 text-[var(--color-accent)]" : "border-transparent bg-white/5 text-[var(--color-text-muted)] hover:border-[var(--color-border)] hover:text-[var(--color-accent)]"}`}
          >
            <span>{showGraphPanel ? "Hide Graph" : "Show Graph"}</span>
          </button>
        </div>
      </div>

      <div className="flex-1 overflow-y-auto px-6 py-6 space-y-5 min-w-0">
        {messages.length === 0 && !isLoading ? (
          <div className="flex h-full min-h-[360px] flex-col items-center justify-center rounded-[32px] border border-[var(--color-border)] bg-[var(--color-surface)] p-8 text-center shadow-inner">
            <p className="text-sm font-semibold text-[var(--color-text-primary)] mb-3">Get started with your first question</p>
            <p className="max-w-sm text-sm leading-6 text-[var(--color-text-secondary)]">
              Upload a document or ask anything about your graph. The system will build a knowledge graph and answer with transparent, graph-powered reasoning.
            </p>
          </div>
        ) : (
          messages.map((msg) => (
            <div key={msg.id} className="w-full">
              <MessageBubble message={msg} />
            </div>
          ))
        )}

        {isLoading && <TypingIndicator />}

        <div ref={bottomRef} />
      </div>
    </div>
  );
}
