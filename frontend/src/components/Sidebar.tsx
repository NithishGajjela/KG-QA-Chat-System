"use client";

import React, { useState } from "react";
import { Conversation } from "@/types";

interface SidebarProps {
  conversations: Conversation[];
  activeConversationId: string | null;
  onSelectConversation: (id: string) => void;
  onNewChat: () => void;
  onDeleteConversation: (id: string) => void;
}

export default function Sidebar({
  conversations,
  activeConversationId,
  onSelectConversation,
  onNewChat,
  onDeleteConversation,
}: SidebarProps) {
  const [searchQuery, setSearchQuery] = useState("");

  const filtered = conversations.filter((c) =>
    c.title.toLowerCase().includes(searchQuery.toLowerCase())
  );

  const formatTime = (date: Date) => {
    const now = new Date();
    const diff = now.getTime() - date.getTime();
    const minutes = Math.floor(diff / 60000);
    const hours = Math.floor(diff / 3600000);
    const days = Math.floor(diff / 86400000);

    if (minutes < 1) return "just now";
    if (minutes < 60) return `${minutes}m ago`;
    if (hours < 24) return `${hours}h ago`;
    if (days < 7) return `${days}d ago`;
    return date.toLocaleDateString();
  };

  const getPreview = (conv: Conversation) => {
    if (conv.messages.length === 0) return "No messages yet";
    const last = conv.messages[conv.messages.length - 1];
    const text = last.content.replace(/[📄✅⚠️🔍🧠📊🔗]/g, "").trim();
    return text.length > 50 ? text.slice(0, 50) + "…" : text;
  };

  return (
    <aside className="w-[280px] min-w-[280px] h-full flex flex-col glass-sidebar p-4 gap-4">
      {/* ── Header Section ──────────────────────────── */}
      <div className="shrink-0 mb-2">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-xl flex items-center justify-center shadow-sm"
            style={{
              background: "linear-gradient(135deg, rgba(45, 212, 191, 0.15), rgba(56, 189, 248, 0.1))",
              border: "1px solid rgba(45, 212, 191, 0.25)",
            }}
          >
            <svg className="w-4 h-4 text-[var(--color-sidebar-accent)]" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
              <circle cx="12" cy="5" r="2" />
              <circle cx="5" cy="19" r="2" />
              <circle cx="19" cy="19" r="2" />
              <path d="M12 7v4M7.5 17.5L10.5 13M16.5 17.5L13.5 13" />
            </svg>
          </div>
          <div className="flex flex-col gap-1">
            <h1 className="text-base font-bold gradient-text-static leading-tight">KG QA</h1>
            <p className="text-xs text-[var(--color-text-muted)]">Knowledge Graph Assistant</p>
          </div>
        </div>
      </div>

      {/* ── Search Bar Section ────────────────────────── */}
      <div className="shrink-0">
        <div className="flex items-center gap-2 bg-[var(--color-surface)] border border-[var(--color-border)] rounded-lg px-3 py-2 focus-within:border-[var(--color-sidebar-border)] transition-colors">
          <svg className="w-4 h-4 text-[var(--color-text-muted)] shrink-0"
            fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
          </svg>
          <input
            id="sidebar-search"
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search…"
            className="w-full bg-transparent text-sm text-[var(--color-text-primary)] placeholder:text-[var(--color-text-muted)] outline-none"
          />
        </div>
      </div>

      {/* ── Start New Chat Button ───────────────── */}
      <div className="shrink-0 mt-3">
        <button
          id="new-chat-btn"
          onClick={onNewChat}
          className="w-full flex items-center justify-center gap-2 px-4 py-2.5 rounded-xl
                     text-sm font-semibold transition-all duration-300 btn-gradient shadow-md"
        >
          <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M12 4v16m8-8H4" />
          </svg>
          Start New Chat
        </button>
      </div>

      {/* ── Conversation List ───────────────── */}
      <div className="flex-1 overflow-y-auto pr-1 pb-2 flex flex-col min-h-0 space-y-2">
        <p className="px-1 text-xs font-semibold uppercase tracking-wider text-[var(--color-text-muted)] mb-2 shrink-0">
          Recent
        </p>
        
        {filtered.length === 0 && (
          <p className="py-8 text-sm text-[var(--color-text-muted)] text-center shrink-0">
            {searchQuery ? "No matching chats" : "No conversations yet"}
          </p>
        )}
        
        {filtered.map((conv) => {
          const isActive = conv.id === activeConversationId;
          return (
            <div
              key={conv.id}
              role="button"
              tabIndex={0}
              onClick={() => onSelectConversation(conv.id)}
              onKeyDown={(e) => {
                if (e.key === "Enter" || e.key === " ") {
                  e.preventDefault();
                  onSelectConversation(conv.id);
                }
              }}
              className={`group w-full text-left px-3 py-2.5 rounded-lg transition-all duration-200 cursor-pointer
                ${isActive
                  ? "bg-[var(--color-sidebar-glow)] border border-[var(--color-sidebar-border)]"
                  : "border border-transparent hover:bg-[rgba(30,41,59,0.5)] hover:border-[var(--color-border)]"
                }`}
            >
              <div className="flex items-start justify-between gap-3">
                <div className="min-w-0 flex-1">
                  <p className={`text-sm font-semibold truncate ${
                    isActive ? "text-[var(--color-sidebar-accent)]" : "text-[var(--color-text-primary)]"
                  }`}>
                    {conv.title}
                  </p>
                  <p className="text-xs text-[var(--color-text-muted)] mt-1 truncate">
                    {getPreview(conv)}
                  </p>
                </div>
                <div className="flex items-center gap-1.5 shrink-0">
                  <span className="text-[10px] text-[var(--color-text-muted)]">
                    {formatTime(conv.updatedAt)}
                  </span>
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      onDeleteConversation(conv.id);
                    }}
                    className="p-1.5 rounded-md opacity-0 group-hover:opacity-100 transition-opacity
                               text-[var(--color-text-muted)] hover:text-[var(--color-error)]
                               hover:bg-[var(--color-error)]/10"
                    aria-label="Delete conversation"
                  >
                    <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                      <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
                    </svg>
                  </button>
                </div>
              </div>
              <p className="text-[10px] text-[var(--color-text-muted)] mt-1.5">
                {conv.messages.length} message{conv.messages.length !== 1 ? "s" : ""}
              </p>
            </div>
          );
        })}
      </div>

      {/* ── Footer ──────────────────────────── */}
      <div className="pt-4 border-t border-[var(--color-sidebar-border)] shrink-0">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-full flex items-center justify-center text-xs font-bold text-white shadow-lg shrink-0"
            style={{ background: "linear-gradient(135deg, #2dd4bf, #38bdf8)" }}>
            KG
          </div>
          <div className="min-w-0">
            <p className="text-sm font-semibold text-[var(--color-text-primary)] truncate">Knowledge Graph QA</p>
            <p className="text-xs text-[var(--color-text-muted)] mt-0.5">Neo4j · Gemini</p>
          </div>
        </div>
      </div>
    </aside>
  );
}
