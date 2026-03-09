"use client";

import React from "react";

export default function TypingIndicator() {
    return (
        <div className="flex justify-start animate-fade-in">
            <div className="glass rounded-2xl rounded-bl-md px-5 py-4">
                <div className="flex items-center gap-2 mb-1.5">
                    <div className="w-5 h-5 rounded-full flex items-center justify-center text-[10px] font-bold bg-[var(--color-accent)]/20 text-[var(--color-accent)]">
                        AI
                    </div>
                    <span className="text-[11px] font-medium text-[var(--color-text-muted)]">
                        KG Assistant is thinking…
                    </span>
                </div>
                <div className="flex items-center gap-1.5 py-1">
                    <span
                        className="w-2 h-2 rounded-full bg-[var(--color-accent)]"
                        style={{ animation: "bounce-dot 1.4s infinite ease-in-out both", animationDelay: "0s" }}
                    />
                    <span
                        className="w-2 h-2 rounded-full bg-[var(--color-accent)]"
                        style={{ animation: "bounce-dot 1.4s infinite ease-in-out both", animationDelay: "0.16s" }}
                    />
                    <span
                        className="w-2 h-2 rounded-full bg-[var(--color-accent)]"
                        style={{ animation: "bounce-dot 1.4s infinite ease-in-out both", animationDelay: "0.32s" }}
                    />
                </div>
            </div>
        </div>
    );
}
