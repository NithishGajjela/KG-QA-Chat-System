"use client";

import React from "react";

interface HeaderProps {
    onToggleKG: () => void;
    onToggleSidebar: () => void;
}

export default function Header({ onToggleKG, onToggleSidebar }: HeaderProps) {
    return (
        <header className="glass flex items-center justify-between px-6 py-3 z-50 shrink-0">
            {/* Left: Sidebar toggle + Title */}
            <div className="flex items-center gap-3">
                <button
                    id="sidebar-toggle"
                    onClick={onToggleSidebar}
                    className="p-2 rounded-lg hover:bg-[var(--color-surface)] transition-colors"
                    aria-label="Toggle sidebar"
                >
                    <svg
                        className="w-5 h-5 text-[var(--color-text-secondary)]"
                        fill="none"
                        viewBox="0 0 24 24"
                        stroke="currentColor"
                        strokeWidth={2}
                    >
                        <path
                            strokeLinecap="round"
                            strokeLinejoin="round"
                            d="M4 6h16M4 12h16M4 18h16"
                        />
                    </svg>
                </button>
                <div>
                    <h1 className="text-lg font-bold gradient-text leading-tight">
                        Knowledge Graph QA
                    </h1>
                    <p className="text-xs text-[var(--color-text-muted)]">
                        AI-Powered Question Answering
                    </p>
                </div>
            </div>

            {/* Right: KG Viewer button */}
            <button
                id="kg-viewer-toggle"
                onClick={onToggleKG}
                className="flex items-center gap-2 px-4 py-2 rounded-xl text-sm font-medium
                   bg-[var(--color-surface)] hover:bg-[var(--color-surface-light)]
                   border border-[var(--color-border)] hover:border-[var(--color-border-accent)]
                   transition-all duration-200"
            >
                <svg
                    className="w-4 h-4 text-[var(--color-accent)]"
                    fill="none"
                    viewBox="0 0 24 24"
                    stroke="currentColor"
                    strokeWidth={2}
                >
                    <circle cx="12" cy="5" r="2" />
                    <circle cx="5" cy="19" r="2" />
                    <circle cx="19" cy="19" r="2" />
                    <path d="M12 7v4M7.5 17.5L10.5 13M16.5 17.5L13.5 13" />
                </svg>
                <span className="text-[var(--color-text-secondary)]">
                    View Knowledge Graph
                </span>
            </button>
        </header>
    );
}
