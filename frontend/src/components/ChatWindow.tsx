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
  uploadProgress?: { docId: string; status: string } | null;
}

export default function ChatWindow({
  messages, isLoading, conversationTitle,
  showGraphPanel, onToggleGraph, uploadProgress,
}: ChatWindowProps) {
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isLoading]);

  return (
    <div className="flex-1 flex flex-col min-h-0">
      {/* Header — compact single row */}
      <div className="panel-header">
        <div className="flex items-center gap-2 min-w-0">
          <p className="text-sm font-semibold text-[var(--color-text-primary)] truncate">
            {conversationTitle}
          </p>
          <span className="text-[10px] text-[var(--color-text-muted)] shrink-0">
            {messages.length} msg{messages.length !== 1 ? "s" : ""}
          </span>
        </div>
        <button
          onClick={onToggleGraph}
          className={`btn-ghost py-1.5 px-2.5 text-xs shrink-0 ${showGraphPanel ? "text-[var(--color-accent)]" : ""}`}
        >
          <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <circle cx="12" cy="5" r="2"/><circle cx="5" cy="19" r="2"/><circle cx="19" cy="19" r="2"/>
            <path d="M12 7v4M7.5 17.5L10.5 13M16.5 17.5L13.5 13"/>
          </svg>
          {showGraphPanel ? "Hide graph" : "Show graph"}
        </button>
      </div>

      {/* Upload progress banner */}
      {uploadProgress && (
        <div className="shrink-0 px-4 py-2 bg-[rgba(99,102,241,0.08)] border-b border-[rgba(99,102,241,0.15)] flex items-center gap-2">
          <div className="w-3 h-3 rounded-full border border-t-transparent border-[var(--color-accent)] animate-spin shrink-0"/>
          <span className="text-xs text-[var(--color-text-secondary)]">
            Building knowledge graph… this may take a minute.
          </span>
        </div>
      )}

      {/* Messages */}
      <div className="flex-1 overflow-y-auto px-4 py-4 space-y-3 min-h-0">
        {messages.length === 0 && !isLoading ? (
          <div className="flex h-full min-h-[300px] flex-col items-center justify-center text-center px-6">
            <div className="w-12 h-12 rounded-2xl flex items-center justify-center bg-[rgba(99,102,241,0.1)] border border-[rgba(99,102,241,0.15)] mb-4">
              <svg className="w-6 h-6 text-[var(--color-accent)]" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
                <circle cx="12" cy="5" r="2"/><circle cx="5" cy="19" r="2"/><circle cx="19" cy="19" r="2"/>
                <path d="M12 7v4M7.5 17.5L10.5 13M16.5 17.5L13.5 13"/>
              </svg>
            </div>
            <p className="text-sm font-semibold text-[var(--color-text-primary)] mb-1">
              Start by uploading a document
            </p>
            <p className="text-xs text-[var(--color-text-muted)] max-w-xs leading-5">
              Upload a PDF, TXT, or DOCX. The system will extract entities and build a knowledge graph you can query in natural language.
            </p>
          </div>
        ) : (
          messages.map(msg => <MessageBubble key={msg.id} message={msg} />)
        )}
        {isLoading && <TypingIndicator />}
        <div ref={bottomRef} />
      </div>
    </div>
  );
}