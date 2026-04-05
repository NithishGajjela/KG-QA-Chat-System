"use client";

import React, { useState } from "react";
import { Conversation } from "@/types";

interface AuthUser {
  uid: string;
  email: string | null;
  displayName: string | null;
  photoURL: string | null;
}

interface SidebarProps {
  conversations: Conversation[];
  activeConversationId: string | null;
  onSelectConversation: (id: string) => void;
  onNewChat: () => void;
  onDeleteConversation: (id: string) => void;
  user?: AuthUser | null;
  onSignOut?: () => void;
  isDevMode?: boolean;
}

export default function Sidebar({
  conversations,
  activeConversationId,
  onSelectConversation,
  onNewChat,
  onDeleteConversation,
  user,
  onSignOut,
  isDevMode,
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

  const getUserInitials = () => {
    if (user?.displayName) {
      return user.displayName
        .split(" ")
        .map((n) => n[0])
        .join("")
        .toUpperCase()
        .slice(0, 2);
    }
    if (user?.email) {
      return user.email[0].toUpperCase();
    }
    return "KG";
  };

  return (
    <aside className="hidden lg:flex flex-col h-full min-h-0 min-w-[280px] rounded-[32px] border border-[var(--color-border)] bg-[var(--color-surface)] p-5 shadow-[0_30px_90px_-45px_rgba(15,23,42,0.8)] gap-5">
      <div className="space-y-3">
        <div className="flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-3xl bg-[rgba(59,130,246,0.12)] border border-[rgba(59,130,246,0.2)] text-[var(--color-accent)]">
            <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
              <circle cx="12" cy="5" r="2" />
              <circle cx="5" cy="19" r="2" />
              <circle cx="19" cy="19" r="2" />
              <path d="M12 7v4M7.5 17.5L10.5 13M16.5 17.5L13.5 13" />
            </svg>
          </div>
          <div>
            <h1 className="text-base font-semibold text-[var(--color-text-primary)]">KG QA</h1>
            <p className="text-xs text-[var(--color-text-muted)]">Knowledge Graph Assistant</p>
          </div>
        </div>

        <div className="rounded-3xl border border-[var(--color-border)] bg-[var(--color-bg-glass)] p-3">
          <label htmlFor="sidebar-search" className="sr-only">Search conversations</label>
          <div className="flex items-center gap-2">
            <svg className="w-4 h-4 text-[var(--color-text-muted)]" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
            </svg>
            <input
              id="sidebar-search"
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search…"
              className="input-field bg-transparent text-sm text-[var(--color-text-primary)] placeholder:text-[var(--color-text-muted)] outline-none"
            />
          </div>
        </div>
      </div>

      <button
        id="new-chat-btn"
        onClick={onNewChat}
        className="btn-primary w-full rounded-3xl px-4 py-3 text-sm font-semibold text-white"
      >
        Start New Chat
      </button>

      <div className="flex-1 overflow-y-auto pr-1 pb-2 flex flex-col min-h-0 space-y-3">
        <p className="text-[10px] font-semibold uppercase tracking-[0.25em] text-[var(--color-text-muted)]">
          Recent
        </p>

        {filtered.length === 0 ? (
          <p className="py-8 text-sm text-[var(--color-text-muted)] text-center">
            {searchQuery ? "No matching chats" : "No conversations yet"}
          </p>
        ) : (
          filtered.map((conv) => {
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
                className={`group w-full cursor-pointer rounded-3xl border px-4 py-3 transition ${isActive ? "border-[var(--color-accent-border)] bg-[rgba(59,130,246,0.08)]" : "border-transparent hover:border-[var(--color-border)] hover:bg-[var(--color-bg-glass)]"}`}
              >
                <div className="flex items-center justify-between gap-3">
                  <div className="min-w-0">
                    <p className={`text-sm font-semibold truncate ${isActive ? "text-[var(--color-accent)]" : "text-[var(--color-text-primary)]"}`}>
                      {conv.title}
                    </p>
                    <p className="mt-1 text-xs text-[var(--color-text-muted)] truncate">
                      {getPreview(conv)}
                    </p>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="text-[10px] text-[var(--color-text-muted)]">
                      {formatTime(conv.updatedAt)}
                    </span>
                    <button
                      type="button"
                      onClick={(e) => {
                        e.stopPropagation();
                        onDeleteConversation(conv.id);
                      }}
                      className="flex h-9 w-9 items-center justify-center rounded-2xl border border-transparent text-[var(--color-text-muted)] transition hover:border-[var(--color-border)] hover:text-[var(--color-error)] hover:bg-[rgba(239,68,68,0.12)]"
                      title="Delete chat"
                      aria-label="Delete chat"
                    >
                      <svg className="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2} strokeLinecap="round" strokeLinejoin="round">
                        <path d="M18 6L6 18M6 6l12 12" />
                      </svg>
                    </button>
                  </div>
                </div>
              </div>
            );
          }))}
      </div>

      <div className="pt-4 border-t border-[var(--color-border)]">
        <div className="flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-full bg-[linear-gradient(135deg,#3b82f6,#60a5fa)] text-sm font-bold text-white shadow-lg">
            {getUserInitials()}
          </div>
          <div className="min-w-0">
            <p className="text-sm font-semibold text-[var(--color-text-primary)] truncate">
              {user?.displayName || user?.email || "Knowledge Graph QA"}
            </p>
            <p className="text-xs text-[var(--color-text-muted)] mt-0.5">
              {isDevMode ? "Dev Mode" : user?.email || "Neo4j · Gemini"}
            </p>
          </div>
          {user && onSignOut && !isDevMode && (
            <button
              id="sign-out-btn"
              onClick={onSignOut}
              className="rounded-2xl p-2 text-[var(--color-text-muted)] transition hover:text-[var(--color-error)] hover:bg-[rgba(239,68,68,0.12)]"
              aria-label="Sign out"
              title="Sign out"
            >
              <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1" />
              </svg>
            </button>
          )}
        </div>
      </div>
    </aside>
  );
}
