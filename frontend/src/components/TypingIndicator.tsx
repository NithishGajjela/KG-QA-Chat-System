"use client";

import React from "react";

export default function TypingIndicator() {
  return (
    <div className="flex justify-start animate-fade-in">
      <div className="flex items-start gap-3">
        {/* Avatar */}
        <div
          className="w-8 h-8 rounded-xl shrink-0 flex items-center justify-center"
          style={{
            background: "linear-gradient(135deg, rgba(139, 92, 246, 0.2), rgba(196, 181, 253, 0.15))",
            border: "1px solid rgba(139, 92, 246, 0.3)",
          }}
        >
          <svg className="w-4 h-4 text-[var(--color-assistant-accent)]" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
            <path strokeLinecap="round" strokeLinejoin="round"
              d="M9.813 15.904L9 18.75l-.813-2.846a4.5 4.5 0 00-3.09-3.09L2.25 12l2.846-.813a4.5 4.5 0 003.09-3.09L9 5.25l.813 2.846a4.5 4.5 0 003.09 3.09L15.75 12l-2.846.813a4.5 4.5 0 00-3.09 3.09z" />
          </svg>
        </div>

        {/* Typing bubble */}
        <div
          className="rounded-2xl rounded-bl-md px-5 py-4"
          style={{
            background: "var(--color-assistant-bubble)",
            border: "1px solid var(--color-assistant-bubble-border)",
          }}
        >
          <p className="text-[10px] font-semibold uppercase tracking-wide text-[var(--color-assistant-accent)] mb-2">
            KG Assistant
          </p>
          <div className="flex items-center gap-2">
            <div className="flex items-center gap-1.5">
              <span
                className="w-2 h-2 rounded-full bg-[var(--color-assistant-accent)]"
                style={{ animation: "bounce-dot 1.4s infinite ease-in-out both", animationDelay: "0s" }}
              />
              <span
                className="w-2 h-2 rounded-full bg-[var(--color-assistant-accent)]"
                style={{ animation: "bounce-dot 1.4s infinite ease-in-out both", animationDelay: "0.16s" }}
              />
              <span
                className="w-2 h-2 rounded-full bg-[var(--color-assistant-accent)]"
                style={{ animation: "bounce-dot 1.4s infinite ease-in-out both", animationDelay: "0.32s" }}
              />
            </div>
            <span className="text-[10px] text-[var(--color-text-muted)] ml-1">
              Querying knowledge graph…
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}
