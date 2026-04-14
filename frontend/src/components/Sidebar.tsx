"use client";

import React, { useState } from "react";
import { Conversation } from "@/types";

interface AuthUser { uid: string; email: string | null; displayName: string | null; photoURL: string | null; }
interface SidebarProps {
  conversations: Conversation[];
  activeConversationId: string | null;
  onSelectConversation: (id: string) => void;
  onNewChat: () => void;
  onDeleteConversation: (id: string) => void;
  user?: AuthUser | null;
  onSignOut?: () => void;
  isDevMode?: boolean;
  onOpenSettings: () => void;
}

export default function Sidebar({
  conversations, activeConversationId, onSelectConversation,
  onNewChat, onDeleteConversation, user, isDevMode, onOpenSettings,
}: SidebarProps) {
  const [search, setSearch] = useState("");

  const filtered = conversations.filter(c =>
    c.title.toLowerCase().includes(search.toLowerCase())
  );

  const relativeTime = (date: Date) => {
    const diff = Date.now() - new Date(date).getTime();
    const m = Math.floor(diff / 60000);
    const h = Math.floor(diff / 3600000);
    const d = Math.floor(diff / 86400000);
    if (m < 1) return "now";
    if (m < 60) return `${m}m`;
    if (h < 24) return `${h}h`;
    if (d < 7)  return `${d}d`;
    return new Date(date).toLocaleDateString();
  };

  const initials = () => {
    if (user?.displayName) return user.displayName.split(" ").map(n => n[0]).join("").toUpperCase().slice(0, 2);
    if (user?.email) return user.email[0].toUpperCase();
    return "KG";
  };

  const preview = (c: Conversation) => {
    if (!c.messages.length) return "No messages";
    const last = c.messages[c.messages.length - 1];
    const text = last.content.replace(/[📄✅⚠️🔍🧠📊🔗]/g, "").trim();
    return text.length > 45 ? text.slice(0, 45) + "…" : text;
  };

  return (
    <div className="flex flex-col h-full">
      {/* Logo */}
      <div className="flex items-center gap-2.5 px-4 pt-4 pb-3">
        <div className="w-8 h-8 rounded-xl flex items-center justify-center bg-[rgba(99,102,241,0.15)] border border-[rgba(99,102,241,0.2)]">
          <svg className="w-4 h-4 text-[var(--color-accent)]" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
            <circle cx="12" cy="5" r="2"/><circle cx="5" cy="19" r="2"/><circle cx="19" cy="19" r="2"/>
            <path d="M12 7v4M7.5 17.5L10.5 13M16.5 17.5L13.5 13"/>
          </svg>
        </div>
        <div>
          <p className="text-sm font-semibold text-[var(--color-text-primary)]">KG Assistant</p>
          <p className="text-[10px] text-[var(--color-text-muted)]">Gemini · Neo4j</p>
        </div>
      </div>

      {/* New chat */}
      <div className="px-3 pb-3">
        <button onClick={onNewChat} className="btn-primary w-full py-2.5">
          <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M12 4v16m8-8H4"/>
          </svg>
          New chat
        </button>
      </div>

      {/* Search */}
      <div className="px-3 pb-3">
        <div className="flex items-center gap-2 px-3 py-2 rounded-xl border border-[var(--color-border)] bg-[var(--color-bg-glass)]">
          <svg className="w-3.5 h-3.5 text-[var(--color-text-muted)] shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/>
          </svg>
          <input
            type="text" value={search} onChange={e => setSearch(e.target.value)}
            placeholder="Search chats…" className="input-field text-xs py-0"
          />
        </div>
      </div>

      {/* Conversations */}
      <div className="flex-1 overflow-y-auto px-2 min-h-0 space-y-0.5">
        {filtered.length === 0 ? (
          <p className="text-xs text-[var(--color-text-muted)] text-center py-8">
            {search ? "No results" : "No chats yet"}
          </p>
        ) : filtered.map(conv => {
          const active = conv.id === activeConversationId;
          return (
            <div
              key={conv.id} role="button" tabIndex={0}
              onClick={() => onSelectConversation(conv.id)}
              onKeyDown={e => (e.key === "Enter" || e.key === " ") && onSelectConversation(conv.id)}
              className={`group relative w-full cursor-pointer rounded-xl px-3 py-2.5 transition-all ${
                active
                  ? "bg-[rgba(99,102,241,0.12)] border border-[rgba(99,102,241,0.2)]"
                  : "border border-transparent hover:bg-[var(--color-bg-glass)] hover:border-[var(--color-border)]"
              }`}
            >
              <div className="flex items-start justify-between gap-2">
                <div className="min-w-0 flex-1">
                  <p className={`text-xs font-semibold truncate ${active ? "text-[var(--color-accent-hover)]" : "text-[var(--color-text-primary)]"}`}>
                    {conv.title}
                  </p>
                  <p className="text-[10px] text-[var(--color-text-muted)] truncate mt-0.5">
                    {preview(conv)}
                  </p>
                </div>
                <div className="flex items-center gap-1 shrink-0">
                  <span className="text-[9px] text-[var(--color-text-muted)]">
                    {relativeTime(conv.updatedAt)}
                  </span>
                  <button
                    onClick={e => { e.stopPropagation(); onDeleteConversation(conv.id); }}
                    className="opacity-0 group-hover:opacity-100 transition-opacity w-5 h-5 flex items-center justify-center rounded-md text-[var(--color-text-muted)] hover:text-[var(--color-error)]"
                    aria-label="Delete"
                  >
                    <svg className="w-3 h-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                      <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12"/>
                    </svg>
                  </button>
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {/* Footer — user + settings */}
      <div className="shrink-0 border-t border-[var(--color-border)] px-3 py-3 flex items-center gap-2">
        <div className="w-8 h-8 rounded-full flex items-center justify-center bg-[linear-gradient(135deg,#6366f1,#818cf8)] text-xs font-bold text-white shrink-0">
          {initials()}
        </div>
        <div className="flex-1 min-w-0">
          <p className="text-xs font-semibold text-[var(--color-text-primary)] truncate">
            {user?.displayName || user?.email || "KG User"}
          </p>
          <p className="text-[10px] text-[var(--color-text-muted)]">
            {isDevMode ? "Dev mode" : "Signed in"}
          </p>
        </div>
        <button
          onClick={onOpenSettings}
          className="btn-ghost p-1.5 shrink-0"
          aria-label="Settings"
        >
          <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z"/>
            <path strokeLinecap="round" strokeLinejoin="round" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"/>
          </svg>
        </button>
      </div>
    </div>
  );
}