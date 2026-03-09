"use client";

import React from "react";

interface SidebarProps {
    isOpen: boolean;
    onClose: () => void;
    onClearChat: () => void;
}

export default function Sidebar({ isOpen, onClose, onClearChat }: SidebarProps) {
    return (
        <>
            {/* Backdrop for mobile */}
            {isOpen && (
                <div
                    className="fixed inset-0 bg-black/40 z-30 lg:hidden"
                    onClick={onClose}
                />
            )}

            {/* Sidebar panel */}
            <aside
                className={`fixed top-0 left-0 h-full w-72 z-40 flex flex-col
                     bg-[var(--color-bg-secondary)] border-r border-[var(--color-border)]
                     transition-transform duration-300 ease-in-out
                     ${isOpen ? "translate-x-0" : "-translate-x-full"}`}
            >
                {/* Header */}
                <div className="flex items-center justify-between px-4 py-4 border-b border-[var(--color-border)]">
                    <h2 className="text-sm font-bold text-[var(--color-text-primary)]">
                        Chat History
                    </h2>
                    <button
                        onClick={onClose}
                        className="p-1.5 rounded-lg hover:bg-[var(--color-surface)] transition-colors
                       text-[var(--color-text-muted)]"
                    >
                        <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                            <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
                        </svg>
                    </button>
                </div>

                {/* Chat sessions list */}
                <div className="flex-1 overflow-y-auto px-3 py-3 space-y-1">
                    <div className="flex items-center gap-3 px-3 py-2.5 rounded-xl
                          bg-[var(--color-surface)] border border-[var(--color-border)]">
                        <svg
                            className="w-4 h-4 text-[var(--color-accent)] shrink-0"
                            fill="none"
                            viewBox="0 0 24 24"
                            stroke="currentColor"
                            strokeWidth={2}
                        >
                            <path
                                strokeLinecap="round"
                                strokeLinejoin="round"
                                d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z"
                            />
                        </svg>
                        <span className="text-sm text-[var(--color-text-primary)] truncate">
                            Current Session
                        </span>
                    </div>

                    <p className="px-3 py-6 text-xs text-[var(--color-text-muted)] text-center">
                        Previous sessions will appear here
                    </p>
                </div>

                {/* Bottom actions */}
                <div className="p-3 border-t border-[var(--color-border)]">
                    <button
                        id="clear-chat-btn"
                        onClick={() => {
                            onClearChat();
                            onClose();
                        }}
                        className="w-full flex items-center justify-center gap-2 px-4 py-2.5 rounded-xl
                       text-sm font-medium text-[var(--color-error)]
                       hover:bg-[var(--color-error)]/10 transition-colors"
                    >
                        <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                            <path
                                strokeLinecap="round"
                                strokeLinejoin="round"
                                d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"
                            />
                        </svg>
                        Clear Chat
                    </button>
                </div>
            </aside>
        </>
    );
}
