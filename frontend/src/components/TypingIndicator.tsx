"use client";

import React from "react";

export default function TypingIndicator() {
  return (
    <div className="flex justify-start animate-fade-in">
      <div className="flex items-start gap-3">
        <div className="w-10 h-10 rounded-3xl flex items-center justify-center bg-[rgba(59,130,246,0.12)] border border-[rgba(59,130,246,0.2)] text-[var(--color-graph-accent)]">
          <span className="text-sm font-semibold">KG</span>
        </div>

        <div className="rounded-[32px] bg-[var(--color-assistant-bubble)] border border-[var(--color-assistant-bubble-border)] px-5 py-4">
          <div className="flex items-center justify-between gap-3 mb-3">
            <span className="text-[11px] font-semibold uppercase tracking-[0.22em] text-[var(--color-assistant-accent)]">
              KG Assistant
            </span>
            <span className="text-[10px] text-[var(--color-text-muted)]">Thinking…</span>
          </div>

          <div className="flex items-center gap-3">
            <div className="flex items-center gap-2">
              <span className="h-2.5 w-2.5 rounded-full bg-[var(--color-assistant-accent)] animate-bounce-dot animation-delay-0" />
              <span className="h-2.5 w-2.5 rounded-full bg-[var(--color-assistant-accent)] animate-bounce-dot animation-delay-150" />
              <span className="h-2.5 w-2.5 rounded-full bg-[var(--color-assistant-accent)] animate-bounce-dot animation-delay-300" />
            </div>
            <span className="text-sm text-[var(--color-text-secondary)]">AI is reasoning over your graph.</span>
          </div>
        </div>
      </div>
    </div>
  );
}
