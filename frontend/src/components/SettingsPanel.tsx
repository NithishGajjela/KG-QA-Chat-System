"use client";

import React from "react";

interface Props {
  user?: { uid: string; email: string | null; displayName: string | null } | null;
  isDevMode?: boolean;
  onClose: () => void;
  onSignOut?: () => void;
}

export default function SettingsPanel({ user, isDevMode, onClose, onSignOut }: Props) {
  return (
    /* Overlay */
    <div
      className="fixed inset-0 z-50 flex items-center justify-center"
      style={{ background: "rgba(0,0,0,0.55)", backdropFilter: "blur(4px)" }}
      onClick={onClose}
    >
      {/* Panel */}
      <div
        className="relative w-full max-w-md rounded-3xl border border-[var(--color-border)] bg-[var(--color-surface)] p-6 shadow-2xl animate-slide-up"
        onClick={e => e.stopPropagation()}
      >
        {/* Header */}
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-base font-semibold text-[var(--color-text-primary)]">Settings</h2>
          <button onClick={onClose} className="btn-ghost p-1.5">
            <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12"/>
            </svg>
          </button>
        </div>

        {/* Account section */}
        <div className="space-y-4">
          <p className="text-[10px] font-semibold uppercase tracking-widest text-[var(--color-text-muted)]">Account</p>
          <div className="rounded-xl border border-[var(--color-border)] bg-[var(--color-bg-glass)] p-4 space-y-2">
            <Row label="Email"    value={user?.email || "—"} />
            <Row label="Name"     value={user?.displayName || "—"} />
            <Row label="Mode"     value={isDevMode ? "Development" : "Production"} />
            <Row label="User ID"  value={user?.uid?.slice(0, 16) + "…" || "—"} mono />
          </div>

          {/* System section */}
          <p className="text-[10px] font-semibold uppercase tracking-widest text-[var(--color-text-muted)] mt-4">System</p>
          <div className="rounded-xl border border-[var(--color-border)] bg-[var(--color-bg-glass)] p-4 space-y-2">
            <Row label="LLM"      value="Google Gemini" />
            <Row label="Graph DB" value="Neo4j Aura" />
            <Row label="Vector"   value="FAISS" />
            <Row label="Auth"     value="Firebase" />
          </div>

          {/* Data isolation note */}
          <div className="rounded-xl border border-[rgba(52,211,153,0.2)] bg-[rgba(52,211,153,0.06)] p-3">
            <p className="text-[11px] text-[#6ee7b7] leading-5">
              Your documents and chat history are private. All graph data is scoped to your user ID and never shared with other accounts.
            </p>
          </div>

          {/* Sign out */}
          {user && onSignOut && !isDevMode && (
            <button
              onClick={() => { onSignOut(); onClose(); }}
              className="w-full rounded-xl border border-[rgba(248,113,113,0.25)] bg-[rgba(248,113,113,0.08)] py-2.5 text-sm font-semibold text-[var(--color-error)] transition hover:bg-[rgba(248,113,113,0.14)]"
            >
              Sign out
            </button>
          )}
        </div>
      </div>
    </div>
  );
}

function Row({ label, value, mono = false }: { label: string; value: string; mono?: boolean }) {
  return (
    <div className="flex items-center justify-between gap-4">
      <span className="text-xs text-[var(--color-text-muted)] shrink-0">{label}</span>
      <span className={`text-xs text-[var(--color-text-secondary)] truncate text-right ${mono ? "font-mono" : ""}`}>
        {value}
      </span>
    </div>
  );
}