"use client";

import React from "react";

export default function TypingIndicator() {
  return (
    <div className="flex justify-start animate-fade-in">
      <div className="flex gap-2.5 items-end">
        <div className="w-7 h-7 rounded-lg shrink-0 flex items-center justify-center bg-[rgba(99,102,241,0.12)] border border-[rgba(99,102,241,0.2)]">
          <svg className="w-3.5 h-3.5 text-[var(--color-accent)]" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <circle cx="12" cy="5" r="2"/><circle cx="5" cy="19" r="2"/><circle cx="19" cy="19" r="2"/>
            <path d="M12 7v4M7.5 17.5L10.5 13M16.5 17.5L13.5 13"/>
          </svg>
        </div>
        <div className="rounded-2xl bg-[var(--color-surface-light)] border border-[var(--color-border)] px-4 py-3">
          <div className="flex items-center gap-2 mb-1.5">
            <span className="text-[10px] font-semibold uppercase tracking-wider text-[var(--color-text-muted)]">
              KG Assistant
            </span>
            <span className="text-[10px] text-[var(--color-text-muted)]">Thinking…</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="w-2 h-2 rounded-full bg-[var(--color-accent)] animate-bounce-dot animation-delay-0"/>
            <span className="w-2 h-2 rounded-full bg-[var(--color-accent)] animate-bounce-dot animation-delay-150"/>
            <span className="w-2 h-2 rounded-full bg-[var(--color-accent)] animate-bounce-dot animation-delay-300"/>
          </div>
        </div>
      </div>
    </div>
  );
}